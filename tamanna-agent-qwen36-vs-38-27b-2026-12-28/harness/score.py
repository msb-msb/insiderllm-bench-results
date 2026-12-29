"""Exact paired test, written before the run. usage: score.py agents-27b.jsonl"""
import json,sys
from math import comb
R={(r['model'],r['task'],r['rep']):r for r in map(json.loads,open(sys.argv[1]))}; A,B='qwen3.6-27b','qwen3.8-27b'
K=[(t,n) for t in ('T1','T2','T3','T4','T5','T6') for n in (1,2)]; assert len(R)==24 and all((m,)+k in R for m in (A,B) for k in K)
a={k:R[(A,)+k]['ok'] for k in K}; b={k:R[(B,)+k]['ok'] for k in K}
x=sum(a[k] and not b[k] for k in K); y=sum(b[k] and not a[k] for k in K); n=x+y; p=min(1,2*sum(comb(n,i) for i in range(min(x,y)+1))/2**n)
for m in (A,B): print(m,sum(R[(m,)+k]['ok'] for k in K),'of 12, mean',round(sum(R[(m,)+k]['sec'] for k in K)/12),'s, mean tokens',round(sum(R[(m,)+k]['gen_tok'] for k in K)/12),'; failed:',[(k,R[(m,)+k]['timeout'],R[(m,)+k]['why'][-120:]) for k in K if not R[(m,)+k]['ok']])
print(f'only 3.6 passed {x}, only 3.8 passed {y}, pairs of models compared 1, exact two-sided p = {p:.4f}:','a difference' if p<.05 else 'no difference found')
