"""The agent loop with a real model, through the chat's own API as the signed-in user.

Run by scripts/release/signin_check.py (AFTER_SIGNIN=this file), which provides `client` and `origin`.
MODEL: the model id in the chat. CALL_LOG: the test connector's calls.jsonl. ONLY=chain,stop: a subset.
One turn at a time, about 12 short turns. A case fails only on what the app did or lost; what the model
chose to do (fewer calls, other words) is reported as MODEL and can be run again."""
import json,os,re,sys,time,uuid
B=origin+"/chat"; H={"origin":origin}; MODEL=os.environ["MODEL"]; LOG=os.environ["CALL_LOG"]
sys.path.insert(0,os.path.dirname(os.environ["AFTER_SIGNIN"])); import rm_mcp
client.timeout=httpx.Timeout(30,read=300)
def un(r):
    assert r.status_code<300,(r.request.method,r.request.url.path,r.status_code,r.text[:400]); d=r.json() if r.content else {}
    return d["json"] if isinstance(d,dict) and "json" in d else d
def calls(since=0):
    try: L=[json.loads(x) for x in open(LOG)]
    except FileNotFoundError: L=[]
    return [x for x in L if x["t"]>=since]
def newchat(policy): return un(client.post(B+"/conversation",json={"model":MODEL,"toolApprovalOverride":policy},headers=H))["conversationId"]
def conv(cid): return un(client.get(f"{B}/api/v2/conversations/{cid}"))
class Turn:
    def __init__(s,cid,text,ask=None,on=None,limit=600):
        s.cid,s.ask,s.on,s.seen,s.asks=cid,ask,on,set(),[]; s.t0=time.time(); s.gen=str(uuid.uuid4()); s.mid=str(uuid.uuid4()); s.length=0; s.stopped=None
        msgs=conv(cid)["messages"]; d={"inputs":text,"generationId":s.gen,"assistantMessageId":s.mid,"userMessageId":str(uuid.uuid4())}
        if msgs: d["id"]=msgs[-1]["id"]
        with client.stream("POST",f"{B}/conversation/{cid}",files={"data":(None,json.dumps(d))},headers=H) as r:
            if r.status_code!=200: raise AssertionError((r.status_code,r.read()[:400]))
            for l in r.iter_lines():
                l=l.strip().strip("\0")
                if l: s.see(json.loads(l))
        # The turn's own log, from the start: complete, and it goes on after an approval.
        s.ups=[]; s.end=None; cur=0
        while s.end is None and time.time()-s.t0<limit:
            with client.stream("GET",f"{B}/conversation/{cid}/stream",params={"messageId":s.mid,"fromSeq":cur}) as r:
                ev=None
                for l in r.iter_lines():
                    if l.startswith("event:"): ev=l[6:].strip()
                    elif l.startswith("id:"): cur=int(l[3:])
                    elif l.startswith("data:"):
                        d=json.loads(l[5:])
                        if ev=="end": s.end=d["status"]; break
                        s.ups.append(d); s.see(d)
                    if time.time()-s.t0>limit: break
        s.secs=time.time()-s.t0; m=[x for x in conv(cid)["messages"] if x["id"]==s.mid]; s.msg=m[0] if m else {}; s.text=s.msg.get("content","")
        s.errors=[u for u in s.ups if u["type"]=="status" and u.get("status")=="error"]; s.tools=[u["call"]["name"] for u in s.ups if u["type"]=="tool" and u.get("subtype")=="call"]
        s.subs={u["uuid"]:u for u in s.ups if u["type"]=="subAgent"}
    def see(s,u):
        if u["type"]=="stream": s.length+=len(u.get("token") or "")
        if u["type"]=="elicitation" and u["subtype"]=="request":
            q=u["request"]; i=q["elicitationId"]
            if i not in s.seen:
                s.seen.add(i); s.asks.append(q); a=s.ask or "accept"
                body={"elicitationId":i,"action":a}; 
                if a=="accept": body["content"]={"scope":"once"}
                s.before=len(calls(s.t0)); un(client.post(f"{B}/conversation/{s.cid}/elicitation",json=body,headers=H))
        if s.on: s.on(s,u)
    def stop(s):
        s.stopped=time.time(); r=client.post(f"{B}/conversation/{s.cid}/stop-generating",json={"generationId":s.gen,"seenContentLength":s.length},headers=H); assert r.status_code<300,r.text[:200]
def words(n): 
    k,out=f"start-{n}",[]
    while k:
        x=rm_mcp.clue(k); out.append(re.search(r": (\w+)\.",x)[1]); m=re.search(r"Next key: (\S+)",x); k=m and m[1]
    return out
def ordered(text,ws):
    p=0; t=text.lower()
    for w in ws:
        p=t.find(w,p)
        if p<0: return False
        p+=len(w)
    return True
def app(ok,what,why=""):
    if not ok: raise AssertionError(f"{what} {why}")
R=[]
def case(name):
    def deco(f):
        if os.environ.get("ONLY") and name not in os.environ["ONLY"].split(","): return
        t=time.time()
        try: v,d=f()
        except Exception as e: v,d="FAIL",f"{type(e).__name__}: {str(e)[:500]}"
        R.append((name,v)); print(f"{v} {name} ({time.time()-t:.0f}s) {d}",flush=True)
    return deco
def healthy(t): app(t.end=="completed","turn ended",t.end); app(not t.errors,"no error",t.errors[:1]); app(t.text.strip() or t.msg.get("interrupted"),"has an answer")
def results(t):
    """Every stored call has exactly one ending."""
    c=[u["uuid"] for u in t.ups if u["type"]=="tool" and u.get("subtype")=="call"]; e=[u["uuid"] for u in t.ups if u["type"]=="tool" and u.get("subtype") in("result","error")]
    app(all(e.count(x)==1 for x in c),"each call has one result",(len(c),len(e))); return len(c)
CH=lambda n:f"Use the next_clue tool. The first key is start-{n}. Each answer gives a word and the next key; call the tool again with exactly that key, one call at a time, until an answer says DONE. "

@case("chain")
def _():
    t=Turn(newchat("always-allow"),CH(25)+"Then list all the words in order, separated by commas."); healthy(t); n=results(t); c=[x for x in calls(t.t0) if not x["bad"]]
    full=len({x["args"]["key"] for x in c})>=25; ok=ordered(t.text,words(25))
    return ("PASS" if full and ok else "MODEL"),f"calls={n} connector={len(c)} all words in the answer={ok} {t.secs:.0f}s"
@case("followup")
def _():
    cid=newchat("always-allow"); a=Turn(cid,CH(4)+"Then list the words."); healthy(a); results(a); b=Turn(cid,"Without calling any tool: what was the second word of that chain? One word."); healthy(b); w=words(4)[1]
    return ("PASS" if w in b.text.lower() else "MODEL"),f"second word {w!r}, answer {b.text[:60]!r}, tools in the second turn={b.tools}"
@case("helper")
def _():
    cid=newchat("always-allow"); t=Turn(cid,"Delegate this to a sub-agent with the delegate tool, and do not call next_clue yourself. Its task: "+CH(8)+"Then report the words in order. When it reports, repeat the words to me."); healthy(t); results(t)
    if not t.subs: return "MODEL","did not delegate, tools="+str(t.tools)
    u,s=next(iter(t.subs.items())); app(s["status"]=="done","helper ended",s["status"]); tr=un(client.get(f"{B}/api/v2/conversations/{cid}/subagents/{u}"))["transcript"]
    k=[e for e in tr["entries"] if e["kind"]=="call"]; app(tr["entries"][0]["kind"]=="asked" and tr["status"]=="done","transcript",tr["status"]); app(all(e["outcome"]!="pending" for e in k),"no pending call left"); real=len(calls(t.t0)); app(sum("next_clue" in e["tool"] for e in k)==real,"transcript has every connector call",(len(k),real))
    return ("PASS" if ordered(t.text,words(8)) else "MODEL"),f"helper calls={real}, transcript entries={len(tr['entries'])}, {t.secs:.0f}s"
@case("two-helpers")
def _():
    t=Turn(newchat("always-allow"),"Start two sub-agents with the delegate tool, both in the same step. Task of the first: "+CH(4)+"Report the words. Task of the second: "+CH(5)+"Report the words. Then give me both lists."); healthy(t); results(t)
    if len(t.subs)<2: return "MODEL",f"helpers={len(t.subs)}"
    app(all(s["status"]=="done" for s in t.subs.values()),"both ended",[s["status"] for s in t.subs.values()]); return ("PASS" if ordered(t.text,words(4)) and ordered(t.text,words(5)) else "MODEL"),f"helpers={len(t.subs)} {t.secs:.0f}s"
def approval(answer,helper):
    say="Write the note 'blue kite' with the write_note tool, once. If it is refused, do not try again. Then tell me in one sentence whether it was written."
    if helper: say="Delegate this to a sub-agent with the delegate tool. Its task: "+say+" When it reports, tell me what it said."
    t=Turn(newchat("manual"),say,ask=answer); healthy(t); results(t); w=[x for x in calls(t.t0) if x["tool"]=="write_note"]
    if not t.asks: app(not w,"nothing is written without a card",w); return "MODEL","did not call write_note"
    app(t.before==0,"nothing ran before the answer",t.before); app(len(w)==(len(t.asks) if answer=="accept" else 0),"written only when allowed",(len(w),len(t.asks)))
    if helper: app(all(s["status"]=="done" for s in t.subs.values()),"helper ended",[s["status"] for s in t.subs.values()])
    return "PASS",f"cards={len(t.asks)} written={len(w)} answer={t.text[:110]!r}"
case("approve")(lambda:approval("accept",False)); case("deny")(lambda:approval("decline",False)); case("helper-approve")(lambda:approval("accept",True)); case("helper-deny")(lambda:approval("decline",True))
def stopping(helper):
    cid=newchat("always-allow"); say=CH(30)+"Then list the words."
    if helper: say="Delegate this to a sub-agent with the delegate tool, and do not call next_clue yourself. Its task: "+say
    def on(t,u):
        if u["type"]=="subAgent": state[u["uuid"]]=u["status"]
        if not t.stopped and len(calls(t.t0))>=4: live.update(k for k,v in state.items() if v=="running"); t.stop()
    live,state=set(),{}; t=Turn(cid,say,on=on)
    if not t.stopped: return "MODEL",f"never reached 4 calls, tools={t.tools[:5]}"
    ended=time.time()-t.stopped; n=len(calls(t.t0)); time.sleep(8); later=len(calls(t.t0)); app(later==n,"no call after the turn ended",(n,later)); after=len([x for x in calls(t.t0) if x["t"]>t.stopped+3]); app(after==0,"no call later than 3 s after Stop",after)
    app(t.end in("completed","interrupted") and not t.errors,"ended cleanly",(t.end,t.errors[:1])); app(ended<20,"ended soon after Stop",ended)
    if helper: app(live and all(t.subs[k]["status"]=="stopped" for k in live),"every helper running at Stop is stopped",[(s["status"],k in live) for k,s in t.subs.items()])
    b=Turn(cid,"Without calling any tool: reply with the single word ready."); healthy(b); return ("PASS" if "ready" in b.text.lower() else "MODEL"),f"calls at stop={n}, turn over {ended:.1f}s after Stop, next message answered {b.text[:30]!r}"
case("stop")(lambda:stopping(False)); case("helper-stop")(lambda:stopping(True))
def preload(cid):
    """The connector's tools are loaded for the conversation before the helper starts."""
    healthy(Turn(cid,"Call the next_clue tool once with the key start-1 and tell me the word."))
def background(loaded):
    cid=newchat("always-allow"); box={}
    if loaded: preload(cid)
    def on(t,u):
        if "r" not in box and u["type"]=="subAgent" and u["status"]=="running" and len(calls(t.t0))>=2: box["u"]=u["uuid"]; box["r"]=client.post(f"{B}/api/v2/conversations/{cid}/subagents/{u['uuid']}/background",json={},headers=H).status_code
    t=Turn(cid,"Delegate this to a sub-agent with the delegate tool, and do not call next_clue yourself. Its task: "+CH(12)+"Then report the words in order.",on=on)
    if "r" not in box: return "MODEL",f"never delegated, tools={t.tools[:5]}"
    app(box["r"]==200,"moved to the background",box["r"]); healthy(t); app(t.subs[box["u"]]["status"]=="background","card says background",t.subs[box["u"]]["status"]); t1=time.time()
    while time.time()-t1<300:
        ts=un(client.get(f"{B}/api/v2/conversations/{cid}/tasks"))["tasks"]
        if ts and ts[0]["state"] not in("running","queued","waiting"): break
        time.sleep(3)
    app(ts and ts[0]["state"]=="done","task ended",ts and ts[0]["state"]); cs=[x for x in calls(t.t0) if x["tool"]=="next_clue" and not x["bad"]]; keys={x["args"]["key"] for x in cs}; twice=len(cs)-len(keys)
    return ("PASS" if len(keys)>=12 else "MODEL"),f"chain finished in the background, {len(keys)} calls, {twice} repeated, states {[x['state'] for x in ts]}"
case("background")(lambda:background(True)); case("background-own-tools")(lambda:background(False))
@case("resumed-stop")
def _():
    """Stop must reach a helper that went on after an approval, and must not cost later messages."""
    cid=newchat("manual"); preload(cid)
    def on(t,u):
        if not t.stopped and len([x for x in calls(t.t0) if x["tool"]=="next_clue"])>=3: t.stop()
    t=Turn(cid,"Delegate this to a sub-agent with the delegate tool, and do not call other tools yourself. Its task: First write the note 'blue kite' with the write_note tool, once. After that, "+CH(40)+"Then list the words.",on=on,limit=300)
    if not t.asks or not t.stopped: return "MODEL",f"cards={len(t.asks)}, stopped={bool(t.stopped)}, tools={t.tools[:5]}"
    b=Turn(cid,"Without calling any tool: reply with the single word ready."); healthy(b); n=-1
    for _ in range(12):
        if len(calls(t.t0))==n: break
        n=len(calls(t.t0)); time.sleep(8)
    time.sleep(5); late=[x for x in calls(t.t0) if x["t"]>t.stopped+3]
    ids=[m["id"] for m in conv(cid)["messages"]]; app(b.mid in ids,"the message sent after Stop is still there",f"late helper calls={len(late)}"); app(not late,"no helper call later than 3 s after Stop",len(late))
    return "PASS",f"calls at stop={len(calls(t.t0))}, later message kept"
print("RESULT "+" ".join(f"{n}={v}" for n,v in R)); print("REALMODEL_FAIL" if any(v=="FAIL" for _,v in R) else "REALMODEL_OK")
if any(v=="FAIL" for _,v in R): sys.exit(1)
