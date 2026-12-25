"""A relay in front of the model provider that makes its prompt cache useless: it puts a new random line at the start of
each chat request, so no two prompts begin the same way. Nothing else changes. Prints one line per request with the
usage the provider reported, and never a header or a key. UPSTREAM=https://host/v1, listens on BIND:PORT."""
import http.client,json,os,secrets,ssl,sys,urllib.parse as U
from http.server import *
up=U.urlsplit(os.environ["UPSTREAM"])
class H(BaseHTTPRequestHandler):
    protocol_version="HTTP/1.0"
    def log_message(s,*a): pass
    def fwd(s,method):
        b=s.rfile.read(int(s.headers.get("content-length",0)))
        if s.path.endswith("/chat/completions"):
            d=json.loads(b); ms=d["messages"]; line=f"Request {secrets.token_hex(16)}.\n"
            if ms and ms[0]["role"]=="system" and isinstance(ms[0]["content"],str): ms[0]={**ms[0],"content":line+ms[0]["content"]}
            else: ms.insert(0,{"role":"system","content":line})
            b=json.dumps(d).encode()
        c=(http.client.HTTPSConnection if up.scheme=="https" else http.client.HTTPConnection)(up.netloc,timeout=600)
        path=up.path.rstrip("/")+(s.path[3:] if s.path.startswith("/v1") else s.path)
        h={k:v for k,v in s.headers.items() if k.lower() in("authorization","content-type","accept") or k.lower().startswith("x-")}
        c.request(method,path,body=b or None,headers={**h,"content-length":str(len(b))}); r=c.getresponse()
        s.send_response(r.status); s.send_header("content-type",r.getheader("content-type","application/json")); s.end_headers(); tail=b""
        while True:
            x=r.read1(65536)
            if not x: break
            s.wfile.write(x); s.wfile.flush(); tail=(tail+x)[-4000:]
        i=tail.rfind(b'"usage"'); print(r.status,s.path,tail[i:i+400].decode("utf-8","replace").replace("\n"," ") if i>=0 else "",flush=True)
    def do_GET(s): s.fwd("GET")
    def do_POST(s): s.fwd("POST")
ThreadingHTTPServer((os.environ.get("BIND","127.0.0.1"),int(os.environ.get("PORT","38960"))),H).serve_forever()
