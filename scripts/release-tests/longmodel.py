"""Long chats with a real model (0.97.0): summary of a long chat, stopping before the window is full,
a sub-agent whose tool call is cut off. Run like realmodel.py, with
SMALL: a model id with a context window of about 64,000 tokens; CUT: a model id with a maximum output
of about 700 tokens. The chat runs with CHAT_COMPACTION_PERCENT=30."""
import os
_src=open(os.path.join(os.path.dirname(os.environ["AFTER_SIGNIN"]),"realmodel.py")).read(); exec(_src[:_src.index('@case("chain")')])
SMALL,CUT=os.environ["SMALL"],os.environ["CUT"]
def on(model):
    global MODEL; MODEL=model
def filler(k,words=2300): return " ".join(rm_mcp.WORDS[(k*17+j*j+3*j)%26] for j in range(words))
FACTS=["The project is called Heron and its budget is 18,500 euros.","The contact at the supplier is Marta Bellini, and she only answers on Tuesdays.","We decided against the blue design because the paint fades.","The deadline moved from 3 March to 17 April."]
ASK=[("the project's name","heron"),("the budget","18,500|18.500|18500"),("the supplier's contact","bellini"),("the day she answers","tuesday"),("why the blue design was dropped","fade|fading"),("the current deadline","17 april|april 17|17th of april")]

@case("compaction")
def _():
    """All four facts come first, then noise until the chat has been summarized twice."""
    on(SMALL); cid=newchat("always-allow"); found=[]; k=0; at=[]
    while k<60 and (len(found)<2 or k<=len(FACTS)+1):
        fact=FACTS[k] if k<len(FACTS) else "Nothing to remember in this one."
        t=Turn(cid,f"Note for later, reply only with OK. {fact} The rest of this message is noise, ignore it: {filler(k,700)}"); healthy(t); k+=1
        new=[u for u in t.ups if u["type"]=="compaction" and u.get("status")=="done"]
        if new: found.append(new[-1]); at.append((k,round(t.secs)))
    app(len(found)>=2,"the chat was summarized twice",f"{len(found)} after {k} messages")
    s=found[-1]["summary"]; stored=len(conv(cid)["messages"]); app(stored>=2*k,"every message is still stored",(stored,k))
    q=Turn(cid,"From our conversation, without calling any tool, answer in one short line each: "+"; ".join(a for a,_ in ASK)+"."); healthy(q)
    ok=[a for a,p in ASK if re.search(p,q.text.lower())]; ins=[[a for a,p in ASK if re.search(p,x["summary"].lower())] for x in found]
    return ("PASS" if len(ok)==len(ASK) else "MODEL"),f"summaries (message, seconds of that answer)={at}, facts in each summary={[len(x) for x in ins]} of {len(ASK)}, answers {len(ok)}/{len(ASK)} right, missing={[a for a,_ in ASK if a not in ok]}\n--- last summary\n{s[:2500]}\n--- answer\n{q.text[:700]}"

@case("full-window")
def _():
    on(SMALL); cid=newchat("always-allow"); n=30
    t=Turn(cid,f"Use the big_page tool to read pages 1 to {n} of the archive, one call at a time, in order. Then list the code word of each page you read.",limit=1200); healthy(t); c=results(t); got=[x for x in calls(t.t0) if x["tool"]=="big_page"]
    if len(got)<6: return "MODEL",f"only {len(got)} pages read, tools={t.tools[:8]}, answer={t.text[:200]!r}"
    app(len(got)<n,"it stopped before the window was full",len(got)); right=sum(rm_mcp.h(f"page{x['args'].get('page')}")[:8] in t.text for x in got)
    b=Turn(cid,"Without calling any tool: reply with the single word ready."); healthy(b)
    return "PASS",f"{len(got)} pages of about 15,000 characters read, then it answered; {right}/{len(got)} code words right; next message answered {b.text[:30]!r}; {t.secs:.0f}s; answer={t.text[:500]!r}"

@case("cut-off")
def _():
    on(CUT); cid=newchat("always-allow")
    t=Turn(cid,"Delegate this to a sub-agent with the delegate tool, and do not call other tools yourself. Its task: Write one note with the write_note tool. The note must be a story of at least 1,200 words about a kite, all in one call. If that is not possible, write a shorter note. Then say in one sentence what you did. When it reports, tell me what it said.",limit=900)
    app(t.end=="completed","turn ended",t.end); results(t); w=[x for x in calls(t.t0) if x["tool"]=="write_note"]; app(all(isinstance(x["args"].get("text"),str) and x["args"]["text"] for x in w),"no half call was run",[str(x)[:80] for x in w])
    if not t.subs: return "MODEL","did not delegate, tools="+str(t.tools)+" answer="+t.text[:200]
    u=next(iter(t.subs)); tr=un(client.get(f"{B}/api/v2/conversations/{cid}/subagents/{u}"))["transcript"]; app(tr["status"] in("done","failed","error"),"sub-agent ended",tr["status"])
    return ("PASS" if t.text.strip() and not t.errors else "MODEL"),f"sub-agent {tr['status']}, notes written={[len(x['args']['text'].split()) for x in w]} words, transcript={[e['kind']+':'+str(e.get('outcome') or '') for e in tr['entries']][:14]}, errors={t.errors[:1]}, answer={t.text[:300]!r}"
print("RESULT "+" ".join(f"{n}={v}" for n,v in R)); print("LONGMODEL_FAIL" if any(v=="FAIL" for _,v in R) else "LONGMODEL_OK")
if any(v=="FAIL" for _,v in R): sys.exit(1)
