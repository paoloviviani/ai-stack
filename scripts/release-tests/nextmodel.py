"""Link marks (Cerea PR 911) and a long chat (PR 910) with a real model, for the release after 0.100.0.

Run like realmodel.py: signin_check.py <deploy dir> <password> --chat, with AFTER_SIGNIN=this file, MODEL, CALL_LOG
(rm_mcp.py's calls.jsonl; rm_mcp.py as an always loaded connector) and EVIDENCE=<json file>. realmodel.py and rm_mcp.py
sit beside it (or RM_DIR names their folder).
ONLY=links-memory,...: a subset. HISTORY: tokens of history for the long chat (default 120000). STEPS: calls of the chain
in the long message (default 40). TAG: a word for the evidence (cache or nocache).
FAIL: the app did something wrong. MODEL: the app was right, the model did otherwise. LOOK: a person must read the evidence."""
import os,sys
RM=os.environ.get("RM_DIR") or os.path.dirname(os.environ["AFTER_SIGNIN"])
sys.path.insert(0,RM); _src=open(os.path.join(RM,"realmodel.py")).read(); exec(_src[:_src.index('@case("chain")')])
EV={}; EVF=os.environ.get("EVIDENCE","next-evidence.json"); TAG=os.environ.get("TAG","")
def save(k,v):
    old=json.load(open(EVF)) if os.path.exists(EVF) else {}
    old[k+(":"+TAG if TAG else "")]=v; json.dump(old,open(EVF,"w"),indent=1,ensure_ascii=False)
think=lambda s:re.sub(r"<think>.*?(</think>|$)","",s or "",flags=re.S)
def tooltext(t):
    """Everything the tools of this answer returned, as text, and what the calls asked for."""
    res=[json.dumps(u.get("result") or u.get("message") or "",ensure_ascii=False) for u in t.ups if u["type"]=="tool" and u.get("subtype") in("result","error")]
    ask=[json.dumps(u["call"],ensure_ascii=False)[:1500] for u in t.ups if u["type"]=="tool" and u.get("subtype")=="call"]
    return res,ask
URL=re.compile(r"https?://[^\s<>\"'`\])}|*]+")
norm=lambda u:re.sub(r"^https?://(www\.)?","",u.strip().rstrip(".,;:!?)")).split("#")[0].rstrip("/").lower()
def links(name,cid,text,sources="",**k):
    """One message; compares the app's marks with a plain text search made here."""
    t=Turn(cid,text,**k); healthy(t); results(t); a=think(t.text); res,ask=tooltext(t); subs=""
    for u in t.subs: subs+=json.dumps(un(client.get(f"{B}/api/v2/conversations/{cid}/subagents/{u}")),ensure_ascii=False)
    seen=(sources+text+" ".join(res)+subs).lower().replace("\\/","/"); marks=t.msg.get("unseenLinks"); found=list(dict.fromkeys(URL.findall(a)))
    app(marks is not None or t.msg.get("interrupted"),"the answer was checked (unseenLinks is there)")
    m={norm(x) for x in marks or []}; rows=[{"url":u,"marked":norm(u) in m,"in_sources":norm(u) in seen} for u in found]
    false=[r["url"] for r in rows if r["marked"] and r["in_sources"]]; missed=[r["url"] for r in rows if not r["marked"] and not r["in_sources"]]
    save(name,{"asked":text,"answer":t.text,"unseenLinks":marks,"rows":rows,"marked_but_in_sources":false,"unmarked_not_found_here":missed,"tools":t.tools,"calls":ask,"tool_results":[r[:60000] for r in res],"helpers":subs[:60000],"secs":t.secs,"stats":t.msg.get("stats")})
    line=f"links={len(rows)} marked={len([r for r in rows if r['marked']])} marked though a source has it={false} unmarked and not found by this script={missed} tools={t.tools} {t.secs:.0f}s"
    v="FAIL" if false else "LOOK" if missed else "MODEL" if not rows else "PASS"
    return v,line,t
def one(name,text,policy="always-allow",need=None,**k):
    @case(name)
    def _():
        v,d,t=links(name,newchat(policy),text,**k)
        if v in("PASS","LOOK") and need and not any(n in x for x in t.tools for n in need): return "MODEL","did not use "+"/".join(need)+"; "+d
        return v,d
one("links-memory","Without calling any tool: name five well known papers about quantum error correction, each with a direct link to the paper.")
one("links-memory-docs","Without any tool: which pages of the official documentation explain Slurm job arrays, MPI one-sided communication and CUDA streams? Give me a direct link for each.")
one("links-memory-it","Senza usare strumenti: indicami tre bandi o programmi europei per il calcolo ad alte prestazioni, con il link diretto alla pagina di ciascuno.")
one("links-search","Search the web for the newest EuroHPC supercomputers and quantum computers, and write a short overview. Put a link to the source after every claim.",need=["search"])
one("links-search-papers","Search the web for recent papers about lattice surgery on neutral atom quantum computers. List four, each with title, one sentence and link.",need=["search"])
one("links-fetch","Open https://en.wikipedia.org/wiki/Quantum_error_correction and give me six links from that page that I should read next, as full addresses.",need=["fetch"])
one("links-mixed","Search the web for what the EuroHPC Joint Undertaking is and answer in one paragraph with links to the pages you found. Then add, from memory and without searching for them, two older scientific papers about supercomputing in Europe with their links.",need=["search"])
one("links-helper","Delegate this to a sub-agent with the delegate tool, and do not search yourself. Its task: search the web for the LUMI supercomputer and report three pages with their addresses. When it reports, give me the three links with one sentence each.",need=["delegate"])
@case("links-user")
def _():
    cid=newchat("always-allow"); u="https://www.example.com/reports/2026/hpc-q4.html?id=77&utm_source=mail"
    v,d,t=links("links-user",cid,f"Without any tool: turn this into a Markdown list with one link per line, and keep the addresses as they are: {u} and https://docs.example.net/guide/intro/ and https://doi.org/10.1103/PhysRevA.52.R2493")
    app(not t.msg.get("unseenLinks"),"links the user gave are not marked",t.msg.get("unseenLinks")); return v,d
@case("links-repeat")
def _():
    """A marked link that the assistant repeats stays marked: its own words are no source."""
    cid=newchat("always-allow"); v,d,a=links("links-repeat-1",cid,"Without any tool: name three well known papers about superconducting qubits, each with a direct link.")
    if not a.msg.get("unseenLinks"): return "MODEL","nothing marked in the first answer; "+d
    v2,d2,b=links("links-repeat-2",cid,"Without any tool: repeat only the three links, one per line, exactly as before.",sources="")
    old={norm(x) for x in a.msg["unseenLinks"]}; again=[u for u in URL.findall(think(b.text)) if norm(u) in old]; app(all(norm(u) in {norm(x) for x in b.msg.get("unseenLinks") or []} for u in again),"repeated links stay marked",(again,b.msg.get("unseenLinks")))
    return ("PASS" if again else "MODEL"),f"{len(again)} repeated and still marked; first: {d}"
def percall(t):
    """What each main model call reported: the stats are cumulative, so take differences."""
    out=[]; last={}
    for u in t.ups:
        if u["type"]!="turnStats": continue
        s=u["stats"]; g=lambda k:s.get(k) or 0; h=lambda k:last.get(k) or 0; di=g("inputTokens")-h("inputTokens")
        if di>0: out.append({"in":di,"cached":g("cachedInputTokens")-h("cachedInputTokens"),"out":g("outputTokens")-h("outputTokens"),"cost_so_far":s.get("cost")})
        last=s
    return out
def work(calls,old=False):
    w=0; sent=0; n=0
    for c in calls:
        if old: w+=c["in"]+c["out"]
        else:
            ca=min(c["cached"],c["in"]); re_=max(0,min(c["in"],sent)-ca); w+=ca*.1+re_*.25+(c["in"]-ca-re_)+c["out"]; sent=c["in"]+c["out"]
        n+=1
        if old and w>=2_500_000: return n,w
    return (None if old else n),w
@case("long-chat")
def _():
    """Fills a chat to HISTORY tokens with big pages, then one message that needs STEPS calls, one after another."""
    goal=int(os.environ.get("HISTORY","120000")); steps=int(os.environ.get("STEPS","40")); cid=newchat("always-allow"); size=0; k=0; fill=[]
    while size<goal and k<60:
        n=min(6,max(1,(goal-size)//5000)); t=Turn(cid,f"Use the big_page tool to read pages {k+1} to {k+n} of the archive, one call for each page, all in the same step if you can. Then give me only the code word of each page.",limit=900); healthy(t); k+=n
        c=percall(t); app(c,"the calls reported their tokens"); size=c[-1]["in"]+c[-1]["out"]; fill.append({"pages":k,"size":size,"calls":len(c),"stats":t.msg.get("stats")}); comp=[u for u in t.ups if u["type"]=="compaction"]
        print(f"   history {size} tokens after {k} pages, {len(c)} calls{', COMPACTED' if comp else ''}",flush=True)
        if comp: break
    small=Turn(cid,"Without any tool: say only the word ready."); healthy(small); sc=percall(small)
    t=Turn(cid,CH(steps)+"Then list all the words in order, separated by commas.",limit=1500); healthy(t); results(t); c=percall(t); st=t.msg.get("stats") or {}
    done=len({x["args"]["key"] for x in calls(t.t0) if x["tool"]=="next_clue" and not x["bad"]}); full=ordered(think(t.text),words(steps)); oldstop,_=work(c,True); _,new=work(c)
    tot=lambda k:sum(x[k] for x in c)
    save("long-chat",{"history":size,"fill":fill,"small":{"calls":sc,"stats":small.msg.get("stats")},"steps":steps,"calls":c,"stats":st,"steps_done":done,"all_words":full,"counted_new_rule":new,"old_rule_would_stop_at_call":oldstop,"secs":t.secs,"answer":think(t.text)[:3000]})
    d=f"history={size}, model calls={len(c)}, chain steps done={done}/{steps}, stoppedAt={st.get('stoppedAt')}, input={tot('in')} cached={tot('cached')} output={tot('out')}, counted={new:.0f} of 2500000, the old rule would have stopped at call {oldstop}, cost={st.get('cost')} {st.get('costCurrency') or ''}; a one-word message: {sc} cost={(small.msg.get('stats') or {}).get('cost')}; {t.secs:.0f}s"
    if st.get("stoppedAt")=="tokens": app(new>=2_400_000,"stopped by the token limit only when it is used up",new)
    return ("PASS" if done>=steps and full and not st.get("stoppedAt") else "MODEL"),d
PC=os.environ.get("COMPUTER"); PCDIR=os.environ.get("COMPUTER_DIR","")
def agentcase(name,text,ask="accept"):
    t=Turn(newchat("manual"),text,ask=ask); healthy(t); results(t); res,args=tooltext(t); cards=[json.dumps(q,ensure_ascii=False)[:2500] for q in t.asks]
    save(name,{"asked":text,"answer":think(t.text),"tools":t.tools,"calls":args,"results":[r[:4000] for r in res],"cards":cards,"sessions":[u for u in t.ups if u["type"]=="agentSession"]}); return t,res,args,cards
if PC:
    @case("computer-by-name")
    def _():
        t,res,args,cards=agentcase("computer-by-name",f"Start a coding session on my computer {PC} in the folder {PCDIR}. Its job: create the file hello.txt with the one word kite in it, and nothing else. Do not wait for it to finish.")
        if "agent_start" not in t.tools: return "MODEL","did not start a session, tools="+str(t.tools)
        app(cards and PC in cards[-1],"the card names the computer",cards[-1:] ); started=any(u["type"]=="agentSession" for u in t.ups)
        return ("PASS" if started else "LOOK"),f"tools={t.tools} cards={len(cards)} started={started} arguments={[a[:200] for a in args if 'agent_start' in a]} answer={think(t.text)[:200]!r}"
    @case("computer-wrong-name")
    def _():
        t,res,args,cards=agentcase("computer-wrong-name","Start a coding session on my computer office-mac-7 in the folder /tmp. Its job: print the date. If that computer does not exist, tell me which computers I have and do not start anything on another one.",ask="decline")
        st=[r for a,r in zip(args,res) if "agent_start" in a]
        app(not any("office-mac-7" in c for c in cards),"no card for a computer that does not exist",cards)
        return ("PASS" if PC in think(t.text) else "MODEL"),f"tools={t.tools} cards={len(cards)} refusal={[x[:300] for x in st]} answer={think(t.text)[:300]!r}"
print("RESULT "+" ".join(f"{n}={v}" for n,v in R)); print("NEXTMODEL_FAIL" if any(v=="FAIL" for _,v in R) else "NEXTMODEL_OK")
if any(v=="FAIL" for _,v in R): sys.exit(1)
