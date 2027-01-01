# usage: ctx_search.py <llama-server> <gguf> <outdir>. Does 131072 load? Then the largest multiple of 1024 that loads and survives a nearly full prompt.
import sys,time,json,subprocess,urllib.request
S,G,O=sys.argv[1:4]; U='http://127.0.0.1:18115'
free=lambda:int(subprocess.run(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],capture_output=True,text=True).stdout)
def trial(c,prompt):
    lf=open(f'{O}/ctx-{c}{"-prompt" if prompt else ""}.log','w'); r=dict(ctx=c,prompt=prompt,ok=False)
    p=subprocess.Popen([S,'-m',G,'-c',str(c),'-np','1','-ngl','99','-fa','on','--fit','off','--host','127.0.0.1','--port','18115'],stdout=lf,stderr=subprocess.STDOUT)
    try:
        for _ in range(300):
            if p.poll() is not None: r['why']='server exited'; break
            try: urllib.request.urlopen(U+'/health',timeout=5); r.update(ok=True,free_load=free()); break
            except Exception: time.sleep(1)
        else: r['why']='load timeout'
        if r['ok'] and prompt:
            b=json.dumps({'prompt':[1000+i%5000 for i in range(c-600)],'n_predict':16,'ignore_eos':True}).encode()
            o=json.load(urllib.request.urlopen(urllib.request.Request(U+'/completion',b,{'Content-Type':'application/json'}),timeout=1800)); t=o['timings']
            r.update(free_prompt=free(),prompt_n=t['prompt_n'],prompt_tps=round(t['prompt_per_second'],1),gen_tps=round(t['predicted_per_second'],2)); r['ok']=o['tokens_predicted']==16
    except Exception as e: r.update(ok=False,why=repr(e))
    finally: p.terminate(); p.wait(); time.sleep(3)
    print(json.dumps(r),flush=True); return r['ok']
if trial(131072,False): lo=128
else:
    lo,hi=32,128
    while hi-lo>1:
        m=(lo+hi)//2
        if trial(m*1024,False): lo=m
        else: hi=m
while lo>32 and not trial(lo*1024,True): lo-=1
print(f'LARGEST CTX={lo*1024}',flush=True)
