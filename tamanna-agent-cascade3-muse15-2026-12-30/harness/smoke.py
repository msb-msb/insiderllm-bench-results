"""Unscored check from the lock: loads at 64K with every layer on the card, readable answer, valid tool call, uses the result, near-full prompt fits."""
import json,os,re,subprocess,sys,time,urllib.request
D='/home/user/agent-new2-2026-12-30'; os.chdir(D); src=open(D+'/run_agents_new2.py').read().split('CTX=65536')[0]; ns={}; exec(src,ns)
P=lambda p,d:json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8080'+p,json.dumps(d).encode(),{'Content-Type':'application/json'}),timeout=900))
vram=lambda:subprocess.check_output(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader'],text=True).strip()
TL=[{'type':'function','function':{'name':'read_file','description':'Read a file','parameters':{'type':'object','properties':{'path':{'type':'string'}},'required':['path']}}}]
for m in sys.argv[1:]:
    b,g,x=ns['MODELS'][m]; log=f'{D}/smoke-{m}.log'; o={'model':m}
    s=subprocess.Popen([b,'-m',g,'-a',m,'--port','8080','-c','65536','-np','1','-ngl','99','-fa','on','--jinja','--metrics']+x,stdout=open(log,'w'),stderr=subprocess.STDOUT)
    try:
        for _ in range(600):
            time.sleep(1)
            if s.poll() is not None: raise RuntimeError(f'server exited {s.returncode}')
            try: urllib.request.urlopen('http://127.0.0.1:8080/health',timeout=2); break
            except Exception: pass
        o['vram_loaded']=vram(); o['offload']=re.findall(r'offloaded \d+/\d+ layers to GPU',open(log,errors='replace').read())
        c=P('/v1/chat/completions',{'messages':[{'role':'user','content':'In two sentences, what does a hash table do?'}],'max_tokens':6000})['choices'][0]; o['plain']=(c['finish_reason'],c['message'].get('content'),len(c['message'].get('reasoning_content') or ''))
        q=[{'role':'user','content':'What number is in the file a.txt? Use the tool to read it.'}]; c=P('/v1/chat/completions',{'messages':q,'tools':TL,'max_tokens':6000})['choices'][0]; o['call']=(c['finish_reason'],c['message'].get('tool_calls'))
        t=c['message']['tool_calls'][0]; json.loads(t['function']['arguments']); q+=[c['message'],{'role':'tool','tool_call_id':t.get('id') or 'x','content':'The number is 7319.'}]
        c=P('/v1/chat/completions',{'messages':q,'tools':TL,'max_tokens':6000})['choices'][0]; o['after_tool']=(c['finish_reason'],c['message'].get('content'))
        k=P('/tokenize',{'content':'The quick brown fox jumps over the lazy dog while seven wizards count stars.\n'*5000})['tokens'][:64680]
        r=P('/completion',{'prompt':k,'n_predict':32,'cache_prompt':False,'ignore_eos':True})['timings']; o['full']=(r['prompt_n'],round(r['prompt_per_second']),round(r['predicted_per_second'],1)); o['vram_full']=vram()
    except Exception as e: o['error']=repr(e)[:300]; o['log_tail']=open(log,errors='replace').read()[-700:]
    finally: s.terminate(); s.wait(); time.sleep(3)
    print(json.dumps(o,indent=1),flush=True)
print('SMOKEDONE')
