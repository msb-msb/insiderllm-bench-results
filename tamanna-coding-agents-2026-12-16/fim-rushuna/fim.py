# HumanEval-Infilling single-line through llama-server /infill. usage: fim.py <label> <gguf> [extra server args]
import sys,json,gzip,subprocess,time,urllib.request,os,statistics
from concurrent.futures import ThreadPoolExecutor
B=os.environ.get('FB','/mnt/models/coding-2026-12'); MODE=os.environ.get('MODE','all'); label,g,extra=sys.argv[1],sys.argv[2],sys.argv[3:]
rows=[json.loads(l) for l in gzip.open(B+'/harness/sl.jsonl.gz')]
S=os.environ.get('LS','/mnt/models/qwen4-2026-12-04/llama.cpp-b13012/build/bin/llama-server'); P=18113; od=f'{B}/run/fim'; os.makedirs(od,exist_ok=True)
def post(p,d): return json.load(urllib.request.urlopen(urllib.request.Request(f'http://127.0.0.1:{P}{p}',json.dumps(d).encode(),{'Content-Type':'application/json'}),timeout=300))
SPM=os.environ.get('SPM')   # Seed-Coder: GGUF has no FIM token metadata, so build its card's suffix-prefix-middle prompt ourselves
def infill(pre,suf,**k):
    if SPM: return post('/completion',{'prompt':'<[fim-suffix]>'+suf+'<[fim-prefix]>'+pre+'<[fim-middle]>',**k})
    return post('/infill',{'input_prefix':pre,'input_suffix':suf,**k})
if MODE!='grade':
    s=subprocess.Popen([S,'-m',g,'--host','127.0.0.1','--port',str(P),'-c','8192','-np','1','-ngl','99','-fa','on']+extra,stdout=open(f'{od}/{label}.server.log','wb'),stderr=subprocess.STDOUT)
    try:
        for _ in range(300):
            time.sleep(1)
            if s.poll() is not None: sys.exit('server died')
            try: urllib.request.urlopen(f'http://127.0.0.1:{P}/health'); break
            except Exception: pass
        infill('def f(x):\n    ','\n',n_predict=8); print('tokcheck',post('/tokenize',{'content':'<[fim-suffix]>a<[fim-prefix]>b<[fim-middle]>','parse_special':True}) if SPM else '',flush=True)
        vram=subprocess.run(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader'],capture_output=True,text=True).stdout.strip()
        gen=[]
        for r in rows:
            t=time.time(); o=infill(r['prompt'],r['suffix'],n_predict=128,temperature=0,stop=['\n'],cache_prompt=False)
            gen.append(dict(task_id=r['task_id'],c=o['content'],ms=1000*(time.time()-t),tok=o.get('tokens_predicted')))
    finally: s.terminate(); s.wait()
    json.dump(dict(vram=vram,gen=gen),open(f'{od}/{label}.gen.json','w'))
if MODE=='gen': print('gen done',label,flush=True); sys.exit()
if MODE=='grade': o=json.load(open(f'{od}/{label}.gen.json')); gen,vram=o['gen'],o['vram']
def check(i):
    r,c=rows[i],gen[i]['c']; code=r['prompt']+c+'\n'+r['suffix'].lstrip('\n') if not r['suffix'].startswith('\n') else r['prompt']+c+r['suffix']
    code+='\n'+r['test']+f"\ncheck({r['entry_point']})\n"
    bw=['bwrap','--ro-bind','/','/','--dev','/dev','--proc','/proc','--tmpfs','/home','--tmpfs','/mnt','--tmpfs','/tmp','--unshare-all','--die-with-parent','python3','-I','-c',code]
    try: return subprocess.run(bw,capture_output=True,timeout=15).returncode==0
    except subprocess.TimeoutExpired: return False
if label=='canonical-check':
    for i,r in enumerate(rows): gen[i]['c']=r['canonical_solution'].rstrip('\n')
with ThreadPoolExecutor(8) as ex: ok=list(ex.map(check,range(len(rows))))
for a,b in zip(gen,ok): a['ok']=b
json.dump(gen,open(f'{od}/{label}.json','w'))
ms=sorted(x['ms'] for x in gen); ex_=sum(x['c'].strip()==r['canonical_solution'].strip() for x,r in zip(gen,rows))
line=dict(label=label,gguf=os.path.basename(g),n=len(rows),passed=sum(ok),pct=round(100*sum(ok)/len(rows),1),exact=ex_,p50_ms=round(statistics.median(ms)),p95_ms=round(ms[int(.95*len(ms))]),vram=vram,empty=sum(not x['c'].strip() for x in gen))
open(f'{od}/summary.jsonl','a').write(json.dumps(line)+'\n'); print(line)
