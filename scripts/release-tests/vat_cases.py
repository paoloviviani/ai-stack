"""Which 11-digit numbers reach the upstream, through a running gateway.

VAT picks the policy's types: context (IT_VAT_CODE_IN_CONTEXT, the default) lets a number with
no VAT word near it through; stock (IT_VAT_CODE, Presidio's own) and both hide every one here.

Test stacks only: it writes a policy and a pipeline for everybody (removed at the end), a key and
a model grant (left). Run it with Pystino's scripts/ on PYTHONPATH and the environment that
scripts/test_redaction_live.py needs there; ENGINE=spacy or gliner with a model image."""
import json, sys, random, os
from live_session import GATEWAY, login, admin_credentials, user_credentials, grant_model
import test_redaction_live as T
def ok(n10):  # Luhn-style check digit of an Italian VAT number
    s=0
    for i,c in enumerate(n10):
        d=int(c); d = d if i%2==0 else (d*2-9 if d*2>9 else d*2); s+=d
    return n10+str((10-s%10)%10)
random.seed(7)
V="00743110157"; assert ok(V[:10])==V
sizes=[ok(str(random.randint(10**9,10**10-1))) for _ in range(12)]
A=lambda args:[{"role":"user","content":"go"},{"role":"assistant","content":None,"tool_calls":[{"id":"c1","type":"function","function":{"name":"save","arguments":json.dumps(args)}}]},{"role":"tool","tool_call_id":"c1","content":"ok"},{"role":"user","content":"next"}]
R=lambda text:[{"role":"user","content":"go"},{"role":"assistant","content":None,"tool_calls":[{"id":"c1","type":"function","function":{"name":"run","arguments":"{}"}}]},{"role":"tool","tool_call_id":"c1","content":text},{"role":"user","content":"next"}]
U=lambda t:[{"role":"user","content":t}]
ls="\n".join(f"-rw-r--r-- 1 paolo users {s} Dec 24 09:1{i%10} wiki_{i}.zim" for i,s in enumerate(sizes))
HIDE={
 "P.IVA in a sentence":(U(f"Fattura a Rossi Srl, P.IVA {V}, Torino"),[V]),
 "partita iva IT prefix":(U(f"partita IVA: IT {V}"),[V]),
 "codice fiscale":(U(f"Codice fiscale e n. iscrizione al Registro delle Imprese di Torino {V}"),[V]),
 "VAT word after":(U(f"{V} is our VAT number"),[V]),
 "tool call argument field vat_number":(A({"vat_number":V}),[V]),
 "tool call argument field partitaIva, nested":(A({"customer":{"name":"x","partitaIva":V}}),[V]),
 "tool result JSON field":(R(json.dumps({"customer":"x","vatNumber":V})),[V]),
 "markdown table column":(R("| Name | P.IVA |\n|---|---|\n"+"\n".join(f"| Firm {i} | {s} |" for i,s in enumerate(sizes))),sizes),
 "CSV column":(R("name,vat,city\n"+"\n".join(f"Firm{i},{s},Roma" for i,s in enumerate(sizes))),sizes),
}
PASS={
 "the size from the bug report":(R("-rw-r--r-- 1 u u 10747890290 Dec 24 wikipedia_it.zim"),["10747890290"]),
 "file sizes, ls -l":(R(ls),sizes),
 "file size in a sentence":(U(f"The file is {sizes[0]} bytes, is that too big?"),sizes[:1]),
 "size field of a tool result":(R(json.dumps([{"file":f"f{i}","size":s} for i,s in enumerate(sizes)])),sizes),
 "size as tool argument":(A({"size":sizes[1],"offset":int(sizes[2])}),sizes[1:3]),
 "words that only look alike":(U(f"Private oliva archive, activation id {sizes[3]}, privati"),sizes[3:4]),
}
TYPES={"context":["IT_VAT_CODE_IN_CONTEXT"],"stock":["IT_VAT_CODE"],"both":["IT_VAT_CODE","IT_VAT_CODE_IN_CONTEXT"]}[os.getenv("VAT","context")]
bad=0
def main():
    global bad
    a=login(*admin_credentials()); m=login(*user_credentials()); grant_model(a,m,T.MODEL)
    import test_providers_live as P
    formats=os.getenv("FORMATS","IBAN_CODE,EMAIL_ADDRESS").split(",")+TYPES; eng=os.getenv("ENGINE") or None
    orig=P.api
    def api(o,path,**k):
        b=k.get("json_body")
        if eng and b and path.endswith("/policies"): b["policy"].update(engine=eng,entities={"PERSON":{},"LOCATION":{}})
        return orig(o,path,**k)
    P.api=api
    assert T.install_admin_redaction(a, tuple(formats))
    P.api=orig
    try:
        key=T.mint_key(); auth={"authorization":f"Bearer {key}"}
        if eng:
            st,b=T.post(f"{GATEWAY}/v1/chat/completions",{"model":T.MODEL,"messages":U("My colleague Giovanni Bianchi lives in Berlin."),"stream":False},auth)
            sent=json.dumps(T.get(f"{T.UPSTREAM}/_last_request")[1]); g="Giovanni Bianchi" not in sent; bad+=not g; print("ok  " if g else "BAD ","names are found, so the language model runs",eng)
        if "IT_VAT_CODE" in TYPES:  # the text argument only
            PASS["size as tool argument"]=(PASS["size as tool argument"][0],sizes[1:2])
        for want,group in (("hidden",HIDE),("sent" if TYPES==["IT_VAT_CODE_IN_CONTEXT"] else "hidden",PASS)):
            for name,(msgs,nums) in group.items():
                st,body=T.post(f"{GATEWAY}/v1/chat/completions",{"model":T.MODEL,"messages":msgs,"stream":False},auth)
                if st!=200: print("ERR",name,st,str(body)[:200]); bad+=1; continue
                sent=json.dumps(T.get(f"{T.UPSTREAM}/_last_request")[1]); n=sum(x in sent for x in nums)
                good=(n==0) if want=="hidden" else (n==len(nums)); bad+=not good
                print("ok  " if good else "BAD ",f"should be {want}: {name}: {n}/{len(nums)} numbers reached the model")
    finally: T.remove_admin_redaction(a)
    print("VAT_OK" if not bad else f"VAT_BAD {bad}")
main()
