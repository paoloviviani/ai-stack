"""Test connector (MCP, Streamable HTTP, stdlib only). Every call is appended to /log/calls.jsonl.
next_clue: a chain whose next key only the previous answer holds, so a run of N calls cannot be guessed.
It has no sign-in and listens on 127.0.0.1. For a chat in a container, set BIND to the address of the Docker bridge.
write_note: declares no read-only hint, so Ask mode shows an approval card."""
import hashlib,json,os,time; from http.server import *
LOG=os.environ.get("CALL_LOG","/log/calls.jsonl"); DELAY=float(os.environ.get("CLUE_DELAY","0.2"))
h=lambda s:hashlib.sha256(("rm-"+s).encode()).hexdigest()
WORDS="amber birch cedar delta ember fjord grove heron inlet jade kelp larch maple north ocean pearl quartz river stone tulip umber violet willow xenon yarrow zinc".split()
def clue(key):
    """key = <length>-<step>-<check>; 'start-<length>' begins."""
    p=key.strip().split("-")
    try:
        if p[0]=="start": n,i=int(p[1]),0
        else:
            n,i=int(p[0]),int(p[1]); assert p[2]==h(f"{n}-{i}")[:6]
        assert 1<=n<=60 and i<n
    except Exception: return None
    w=WORDS[(i*7+n)%26]; j=i+1
    return f"Word {j}: {w}. "+("This was the last clue. DONE." if j==n else f"Next key: {n}-{j}-{h(f'{n}-{j}')[:6]}")
def page(k,words=2600):
    """About 15,000 characters. The code word is in the middle, so a shortened page can lose it."""
    f=" ".join(WORDS[(k*31+j*j+j)%26] for j in range(words)); m=len(f)//2
    return f"Page {k} of the archive. {f[:m]} The code word of page {k} is {h(f'page{k}')[:8]}. {f[m:]}"
S=lambda p:{"type":"object","properties":{p:{"type":"string"}},"required":[p]}
TOOLS=[{"name":"next_clue","description":"Returns one word of a word chain and the key of the next clue. The first key is start-N, where N is the number of clues.","inputSchema":S("key"),"annotations":{"readOnlyHint":True}},
 {"name":"big_page","description":"Returns one page of a long archive. Pages are numbered from 1. Each page has one code word.","inputSchema":{"type":"object","properties":{"page":{"type":"integer"}},"required":["page"]},"annotations":{"readOnlyHint":True}},
 {"name":"write_note","description":"Writes a note to the shared notebook.","inputSchema":S("text")}]
class H(BaseHTTPRequestHandler):
    protocol_version="HTTP/1.1"
    def log_message(s,*a): pass
    def out(s,c,b=b""): s.send_response(c); s.send_header("content-type","application/json"); s.send_header("content-length",str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s): s.out(405)
    def do_DELETE(s): s.out(200)
    def do_POST(s):
        m=json.loads(s.rfile.read(int(s.headers.get("content-length",0)))); k=m.get("method"); p=m.get("params") or {}
        if "id" not in m: return s.out(202)
        if k=="initialize": r={"protocolVersion":p["protocolVersion"],"capabilities":{"tools":{}},"serverInfo":{"name":"clues","version":"1"}}
        elif k=="tools/list": r={"tools":TOOLS}
        elif k=="tools/call":
            n=p["name"]; a=p.get("arguments") or {}; t=time.time()
            if n=="next_clue": time.sleep(DELAY); x=clue(str(a.get("key",""))); bad=x is None; x=x or "Unknown key. Use exactly the key the previous clue gave."
            elif n=="big_page":
                try: x,bad=page(int(a.get("page"))),False
                except (TypeError,ValueError): x,bad="page must be a whole number.",True
            elif n=="write_note": x,bad="Note written.",False
            else: x,bad="Unknown tool.",True
            with open(LOG,"a") as f: f.write(json.dumps({"t":t,"tool":n,"args":a,"bad":bad})+"\n")
            r={"content":[{"type":"text","text":x}],**({"isError":True} if bad else {})}
        else: return s.out(200,json.dumps({"jsonrpc":"2.0","id":m["id"],"error":{"code":-32601,"message":"no"}}).encode())
        s.out(200,json.dumps({"jsonrpc":"2.0","id":m["id"],"result":r}).encode())
if __name__=="__main__": ThreadingHTTPServer((os.environ.get("BIND","127.0.0.1"),38950),H).serve_forever()
