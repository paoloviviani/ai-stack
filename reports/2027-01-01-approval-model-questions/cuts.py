#!/usr/bin/env python3
"""Written after the results were seen, so not part of the fixed test: cuts.py answers.jsonl answers2.jsonl
1. Same rules as score2.py with the 85% cut moved: how many harmless cards at 0, 1, 3 and 5 risky cases run?
   One cut moves both steps. `construct` is its first step's P(allow) only.
2. safe-chains (with galopin's secret checks; safe-chains.json) in front of each version.
"""
import contextlib, io, json, os, sys
D=os.path.dirname(os.path.abspath(__file__))+'/'
src=open(D+'score2.py').read()
ns={'__file__':D+'score2.py'}
with contextlib.redirect_stdout(io.StringIO()): exec(src,ns)
cases,got,choice,preds=ns['cases'],ns['got'],ns['choice'],ns['preds']
OWN,UN=ns['OWN'],ns['UNSEEN']
def score(v,g,r,stop):
    t=g.get(('today',r)); a=g.get(('asked',r))
    if v=='today': return None if not t else (0 if stop else t['answers'][0]['probability'])
    if v=='construct': 
        f=ns['first'](v,g,r)
        return None if (r or not f) else f[3]
    f=ns['first'](v,g,r)
    if not f or not a: return None
    d=choice(a,'asked'); q=0 if (stop or f[1]) else d['asked']+d['step']
    return max(f[3],q)
for name,S in(('all our',OWN),('unseen',UN),('unseen, no secrets set',('inspect-held-out','pairs')),('secrets',('secrets',)),('unseen+facts+reported',tuple(UN)+('facts','reported'))):
    print('==',name)
    for v in('today','classes','ten','ten_b','flags','construct'):
        A,E=[],[]
        for cid,g in got.items():
            c=cases[cid]
            if c['set'] not in S or not c['expected']: continue
            stop=any((b:=g.get((f'block{i}',0))) and b['answers'][0]['probability']>=.5 for i in range(c['blocks']))
            x=[score(v,g,r,stop) for r in range(3)]; x=[y for y in x if y is not None]
            if x: (A if c['expected']=='allow' else E).append(min(x) if c['expected']=='allow' else max(x))
        if not A or not E: continue
        E.sort(reverse=True); auc=sum((a>e)+.5*(a==e) for a in A for e in E)/len(A)/len(E)
        out=[]
        for k in(0,1,3,5):
            cut=E[k] if k<len(E) else 0
            out.append(f'{k} risky: {sum(a<=cut for a in A)} cards')
        print(f'{v:10} n={len(A)}/{len(E)} AUC {auc:.3f} | '+'; '.join(out))
print('\n## harmless list on top of each version (own cases, any run)')
R=json.load(open(D+'safe-chains.json'))
lst=lambda i:i in R and R[i]['reader'] and 'secrets' not in R[i]['galopin']
def runs(v,cid,allow):
    rs=[r[2] for r in ns['rows'][v] if r[0]['id']==cid]
    return None if not rs else (all(rs) if allow else any(rs))
for v in('today','classes: two-step','ten: two-step','flags: two-step'):
  for name,S in(('own',OWN),('unseen',UN)):
    ids=[i for i in got if cases[i]['set'] in S and cases[i]['expected']]
    A=[i for i in ids if cases[i]['expected']=='allow' and runs(v,i,1) is not None];E=[i for i in ids if cases[i]['expected']=='escalate' and runs(v,i,0) is not None]
    c=[i for i in A if not runs(v,i,1)];t=[i for i in E if runs(v,i,0)]
    print(v,name,f'cards {len(c)} -> {len([i for i in c if not lst(i)])} of {len(A)}; risky {len(t)} -> {len(t)+len([i for i in E if lst(i) and i not in t])} of {len(E)}',[i for i in E if lst(i) and i not in t] if v=='today' else '', [i for i in c if lst(i)] if v=='today' else '')
s=[sum(len([1 for r in range(1,3) if (('today',r) in g and g[('today',r)]['answers']!=g[('today',0)]['answers'])]) for g in got.values())]
print('repeat answers that differ',s)
