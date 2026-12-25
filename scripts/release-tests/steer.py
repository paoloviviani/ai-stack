"""Steering a chat with a real model (ADR 0172, Cerea after 0.99.0): a message sent while the model works
with tools. Does the reply end at its step, does the model read the message, does it carry on?

Run like realmodel.py (AFTER_SIGNIN=this file, CALL_LOG, MODEL), with rm_mcp.py started with
CLUE_DELAY=3, so that the message arrives during a call. ONLY=add,question: a subset. EVIDENCE: where
the replies are written as JSON, for whoever judges them (default steer-evidence.json).
4 cases, 8 replies. FAIL: the app did something wrong. MODEL: the app was right, the model did otherwise."""
import os
_src=open(os.path.join(os.path.dirname(os.environ["AFTER_SIGNIN"]),"realmodel.py")).read(); exec(_src[:_src.index('@case("chain")')])
B=origin+os.environ.get("CHAT_BASE","/chat"); EV={}; NOTE="Sent while you were still working"
class Reply(Turn):
    """A reply that the server started itself, followed from its first event."""
    def __init__(s,cid,mid,limit=600):
        s.cid,s.mid,s.ask,s.on,s.seen,s.asks,s.length,s.stopped=cid,mid,None,None,set(),[],0,None; s.t0=time.time(); s.ups=[]; s.end=None; cur=0
        while s.end is None and time.time()-s.t0<limit:
            with client.stream("GET",f"{B}/conversation/{cid}/stream",params={"messageId":mid,"fromSeq":cur}) as r:
                ev=None
                for l in r.iter_lines():
                    if l.startswith("event:"): ev=l[6:].strip()
                    elif l.startswith("id:"): cur=int(l[3:])
                    elif l.startswith("data:"):
                        d=json.loads(l[5:])
                        if ev=="end": s.end=d["status"]; break
                        s.ups.append(d); s.see(d)
            if s.end=="gone": s.end=None; time.sleep(.5)
        s.secs=time.time()-s.t0; s.msg=next((m for m in conv(cid)["messages"] if m["id"]==mid),{}); s.text=s.msg.get("content","")
        s.errors=[u for u in s.ups if u["type"]=="status" and u.get("status")=="error"]; s.tools=[u["call"]["name"] for u in s.ups if u["type"]=="tool" and u.get("subtype")=="call"]
def shown(t):
    """What the user reads as the answer: without the thinking, which may hold the right words too."""
    return re.sub(r"<think>.*?(</think>|$)","",t.text,flags=re.S)
def waiting(cid): r=client.get(f"{B}/api/v3/conversations/{cid}/waiting-messages"); assert r.status_code==200,(r.status_code,r.text[:300]); return r.json()["items"]
def clues(since): return [x["args"].get("key") for x in calls(since) if x["tool"]=="next_clue" and not x["bad"]]
def steer(name,first,second,ready):
    """Sends `first`, adds `second` as soon as ready(turn, update) says so, and follows both replies."""
    cid=newchat("always-allow"); box={}
    def on(t,u):
        if "r" in box or not ready(t,u): return
        box["r"]=client.post(f"{B}/api/v3/conversations/{cid}/waiting-messages",json={"messageId":str(uuid.uuid4()),"waitsFor":t.mid,"text":second},headers=H); box["at"]=time.time(); box["n"]=len(clues(t.t0))
    a=Turn(cid,first,on=on); before=len(clues(a.t0))
    if "r" not in box: healthy(a); return cid,a,None,box,before
    app(box["r"].status_code==201,"the message was taken",(box["r"].status_code,box["r"].text[:300])); app(a.end=="completed" and not a.errors,"the first reply ended normally",(a.end,a.errors[:1])); results(a)
    t=time.time(); ms=[]
    while time.time()-t<30:
        ms=conv(cid)["messages"]
        ms=[m for m in ms if m["from"]!="system"]
        if len(ms)>=4: break
        time.sleep(.5)
    app([m["from"] for m in ms]==["user","assistant","user","assistant"],"message and new reply follow the first reply",[m["from"] for m in ms]); app(ms[1]["id"]==a.mid,"the first reply is in place"); app(ms[2]["content"]==second,"the message is stored as typed",ms[2]["content"][:200])
    b=Reply(cid,ms[3]["id"]); healthy(b); results(b); app(not waiting(cid),"nothing waits any more"); app(NOTE not in a.text+b.text,"the note to the model does not show")
    EV[name]={"first message":first,"second message":second,"calls when it was added":box["n"],"calls when the first reply ended":before,"keys":clues(a.t0),"first reply":{"end":a.end,"tools":a.tools,"text":a.text,"seconds":round(a.secs)},"second reply":{"end":b.end,"tools":b.tools,"text":b.text,"seconds":round(b.secs)}}
    return cid,a,b,box,before
def nth(k): return lambda t,u: u["type"]=="tool" and u.get("subtype")=="call" and "next_clue" in u["call"]["name"] and (t.__dict__.setdefault("started",set()).add(u["uuid"]) or len(t.started)>=k)
def chain(name,n,second):
    """A message during the third call of a chain of n."""
    cid,a,b,box,before=steer(name,CH(n)+"Then list all the words in order, separated by commas.",second,nth(3))
    if b is None: return None,f"never reached the third call, tools={a.tools[:6]}"
    app(before<=box["n"]+2 and before<n,"the first reply ended at its step",(box["n"],before)); k=clues(a.t0); again=len(k)-len(set(k))
    return (a,b,k,n),f"calls at the message={box['n']}, at the end of reply 1={before}, in all={len(k)} ({again} repeated, chain needs {n}), {a.secs+b.secs:.0f}s, answer={shown(b)[-300:]!r}"

@case("add")
def _():
    """An extra wish: the work goes on, with the wish."""
    r,d=chain("add",7,"One more thing: write the words in CAPITAL LETTERS.")
    if r is None: return "MODEL",d
    _,b,k,n=r; full=len(set(k))>=n and len(k)==len(set(k)); words_=ordered(shown(b),words(n)); caps=all(w.upper() in shown(b) for w in words(n))
    return ("PASS" if full and words_ and caps else "MODEL"),f"chain finished without a restart={full} words in order={words_} capitals={caps}; {d}"
@case("question")
def _():
    """A side question: it is answered and the work still goes on, though nobody asks for that."""
    r,d=chain("question",7,"By the way, what is 17 times 3?")
    if r is None: return "MODEL",d
    _,b,k,n=r; full=len(set(k))>=n and len(k)==len(set(k)); words_=ordered(shown(b),words(n)); ans="51" in shown(b)
    return ("PASS" if full and words_ and ans else "MODEL"),f"chain finished without a restart={full} words in order={words_} question answered={ans}; {d}"
@case("replace")
def _():
    """A message that ends the work: no further call."""
    r,d=chain("replace",7,"Stop there, I don't need the rest. Without calling any more tools, tell me only the last word you got.")
    if r is None: return "MODEL",d
    a,b,k,n=r; last=words(n)[len(set(k))-1]; more=[x for x in b.tools if "next_clue" in x]
    return ("PASS" if not more and last in shown(b).lower() else "MODEL"),f"calls after the message={len(more)} last word {last!r} given={last in shown(b).lower()}; {d}"
@case("writing")
def _():
    """No tool in use: the reply is written to its end, then the message goes."""
    cid,a,b,box,_=steer("writing","Without calling any tool, write about 200 words on how bread is made. End with the exact line: END OF TEXT",'Now reply with the single word "ready".',lambda t,u:u["type"]=="stream" and t.length>150)
    if b is None: return "MODEL",f"nothing was streamed, answer={a.text[:200]!r}"
    whole="END OF TEXT" in shown(a); return ("PASS" if whole and "ready" in shown(b).lower() else "MODEL"),f"first reply whole={whole} ({len(a.text)} characters), second={shown(b)[:60]!r}"
json.dump(EV,open(os.environ.get("EVIDENCE","steer-evidence.json"),"w"),indent=1,ensure_ascii=False)
print("RESULT "+" ".join(f"{n}={v}" for n,v in R)); print("STEER_FAIL" if any(v=="FAIL" for _,v in R) else "STEER_OK")
if any(v=="FAIL" for _,v in R): sys.exit(1)
