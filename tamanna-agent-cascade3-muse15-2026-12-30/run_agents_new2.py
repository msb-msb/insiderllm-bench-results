# usage: run_agents.py <model-key> <harness,...> <reps> ; resumes: finished (model,harness,task,rep) rows are skipped
import sys,os,json,time,subprocess,tempfile,shutil,urllib.request,socket,http.client,signal
B='/mnt/models/coding-2026-12'; sys.path.insert(0,B+'/harness')
from grade import grade,seed,T
Q4='/mnt/models/qwen4-2026-12-04/model-mtp1207/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf'
STOCK='/mnt/models/qwen4-2026-12-04/llama.cpp-b13012/build/bin/llama-server'
M=B+'/models/'
def smp(t,p,k,m): return ['--temp',t,'--top-p',p,'--top-k',k,'--min-p',m,'--presence-penalty','0.0','--repeat-penalty','1.0']
QS=smp('1.0','0.95','20','0.0')   # protocol amendment A2: each build at its own card's settings, every value passed explicitly
MODELS={
 'cascade-3-30b':(STOCK,M+'bartowski-Nemotron-Labs-Cascade-3-30B-A3B-GGUF-c7f1d2f6/Nemotron-Labs-Cascade-3-30B-A3B-Q4_K_S.gguf',smp('1.0','0.95','0','0.05')),
 'muse-glimmer-1.5-30b':(STOCK,M+'unsloth-Muse-Glimmer-1.5-30B-GGUF-3fd47b68/Muse-Glimmer-1.5-30B-UD-Q4_K_XL.gguf',smp('1.0','0.95','64','0.05')),
 'qwen4-35b-a3b':(STOCK,Q4,QS+['-lzm','off']),
 'qwen3.8-27b':(STOCK,'/home/user/nariq-t/model/Qwen3.8-27B-UD-Q4_K_XL.gguf',QS),
 'qwen3.8-27b-iq3xxs':(STOCK,'/home/user/nariq-t/model/Qwen3.8-27B-UD-IQ3_XXS.gguf',QS),
 'bonsai-2.5-27b':(STOCK,M+'prism-ml-Ternary-Bonsai-2.5-27B-GGUF/Ternary-Bonsai-2.5-27B-Q2_0.gguf',QS),
 'qwen3.6-35b-a3b':(STOCK,'/mnt/models/qwen4-2026-12-04/control/Qwen3.6-35B-A3B-UD-Q4_K_M.gguf',smp('0.6','0.95','20','0.0')),
 'ornith-1.5-9b':(STOCK,M+'ornith-ai-Ornith-1.5-9B-GGUF/Ornith-1.5-9B-Q4_K_M.gguf',smp('0.6','0.95','20','0.0')),
 'ornith-1.5-35b':(STOCK,M+'ornith-ai-Ornith-1.5-35B-A3B-GGUF/Ornith-1.5-35B-Q4_K_M.gguf',smp('0.6','0.95','20','0.05')),
 'minicpm5-15b':(STOCK,M+'openbmb-MiniCPM5-15B-A2.5B-GGUF/MiniCPM5-15B-A2.5B-Q4_K_M.gguf',smp('1.0','0.95','40','0.0')),
 'gpt-oss-20b':(STOCK,M+'unsloth-gpt-oss-20b-GGUF/gpt-oss-20b-UD-Q4_K_XL.gguf',smp('1.0','1.0','0','0.0')+['--chat-template-kwargs','{"reasoning_effort":"high"}']),   # amendment A3
}
CTX=65536; SD=B+'/run/sock'; SOCK=SD+'/s.sock'; URL='http://127.0.0.1:8080'
FWD='''import socket,threading
def pipe(a,b):
    try:
        while (d:=a.recv(65536)): b.sendall(d)
    except OSError: pass
    for s in (a,b):
        try: s.shutdown(socket.SHUT_RDWR)
        except OSError: pass
l=socket.socket(); l.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); l.bind(("127.0.0.1",8080)); l.listen(64)
while True:
    c,_=l.accept(); u=socket.socket(socket.AF_UNIX); u.connect("/mnt/sock/s.sock")
    threading.Thread(target=pipe,args=(c,u),daemon=True).start(); threading.Thread(target=pipe,args=(u,c),daemon=True).start()
'''
class UC(http.client.HTTPConnection):
    def connect(self): self.sock=socket.socket(socket.AF_UNIX); self.sock.settimeout(10); self.sock.connect(SOCK)
def get(p):
    c=UC('x'); c.request('GET',p); r=c.getresponse(); return r.status,r.read().decode()
def metrics():
    try: s=get('/metrics')[1]
    except Exception: return {}
    return {l.split()[0].split(':')[-1]:float(l.split()[1]) for l in s.splitlines() if l and l[0]!='#'}
def files(h,home,model):
    W=lambda p,c:(os.makedirs(os.path.dirname(f'{home}/{p}'),exist_ok=True),open(f'{home}/{p}','w').write(c))
    if h=='opencode':
        W('.config/opencode/opencode.jsonc',json.dumps({"$schema":"https://opencode.ai/config.json","model":f"llamacpp/{model}","permissions":[{"action":"*","resource":"*","effect":"allow"}],
          "providers":{"llamacpp":{"name":"llama.cpp","env":["LLAMA_API_KEY"],"package":"@opencode/ai/providers/openai-compatible","settings":{"baseURL":URL+"/v1"},
          "models":{model:{"name":model,"limit":{"context":CTX,"output":16384},"capabilities":{"tools":True}}}}}},indent=1))
        return ['opencode','run','--model',f'llamacpp/{model}']
    if h=='claude':
        W('.claude/settings.json',json.dumps({"env":{"CLAUDE_CODE_ATTRIBUTION_HEADER":"0","CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC":"1"}}))
        return ['claude','--model',model,'--dangerously-skip-permissions','-p']
    if h=='codex':
        W('.codex/config.toml',f'model = "{model}"\nmodel_provider = "llamacpp"\nmodel_context_window = {CTX}\n[model_providers.llamacpp]\nname = "llama.cpp"\nbase_url = "{URL}/v1"\nwire_api = "responses"\n')
        return ['codex','exec','--skip-git-repo-check','--dangerously-bypass-approvals-and-sandbox']
    if h=='qwen': return ['qwen','--auth-type','openai','--model',model,'--yolo','-p']
    if h=='pi':
        W('.pi/agent/models.json',json.dumps({"providers":{"llamacpp":{"baseUrl":URL+"/v1","api":"openai-completions","apiKey":"local","models":[{"id":model,"contextWindow":CTX,"maxTokens":16384,"reasoning":True}]}}}))
        return ['pi','--provider','llamacpp','--model',model,'-p']
    if h=='aider': return ['aider','--model','openai/'+model,'--yes-always','--no-check-update','--no-show-model-warnings','--analytics-disable','--no-stream','--no-auto-commits','--auto-test','--test-cmd','python3 -m unittest','--message']
def one(model,h,task,rep,out):
    w=tempfile.mkdtemp(prefix=f'{task}-',dir=B+'/run/work'); repo,home=w+'/repo',w+'/home'; os.makedirs(repo); os.makedirs(home)
    seed(task,repo); subprocess.run('git init -q . && git add -A && git -c user.name=t -c user.email=t@example.invalid commit -qm init',shell=True,cwd=repo,check=True)
    cmd=files(h,home,model); prompt=T[task]['prompt']; args=cmd+[prompt]
    if h=='aider': args+=sorted(T[task]['files'])   # aider edits only files it is given
    open(w+'/home/fwd.py','w').write(FWD)
    open(w+'/home/go.sh','w').write('python3 /mnt/home/fwd.py & sleep 0.5; cd /mnt/repo; exec "$@" < /dev/null\n')
    env={'HOME':'/mnt/home','PATH':'/mnt/tools/node_modules/.bin:/mnt/tools/aider-venv/bin:/usr/bin:/bin','TERM':'dumb','LANG':'C.UTF-8','LLAMA_API_KEY':'local','OPENAI_API_KEY':'local','OPENAI_BASE_URL':URL+'/v1','OPENAI_API_BASE':URL+'/v1','ANTHROPIC_BASE_URL':URL,'ANTHROPIC_AUTH_TOKEN':'local','GIT_AUTHOR_NAME':'t','GIT_AUTHOR_EMAIL':'t@example.invalid','GIT_COMMITTER_NAME':'t','GIT_COMMITTER_EMAIL':'t@example.invalid','ANTHROPIC_DEFAULT_HAIKU_MODEL':model}
    bw=['bwrap','--ro-bind','/','/','--dev','/dev','--proc','/proc','--tmpfs','/home','--tmpfs','/tmp','--tmpfs','/mnt','--tmpfs','/run','--ro-bind',B+'/tools','/mnt/tools','--ro-bind',B+'/tools','/mnt/models/coding-2026-12/tools','--bind',repo,'/mnt/repo','--bind',home,'/mnt/home','--bind',SD,'/mnt/sock','--ro-bind','/home/user/.local/share/uv','/home/user/.local/share/uv','--unshare-all','--die-with-parent','--new-session','--clearenv']
    for k,v in env.items(): bw+=['--setenv',k,v]
    m0=metrics(); t=time.time(); to=False
    with open(w+'/agent.log','wb') as lf:
        p=subprocess.Popen(bw+['bash','/mnt/home/go.sh']+args,stdout=lf,stderr=subprocess.STDOUT,start_new_session=True)
        try: rc=p.wait(900)
        except subprocess.TimeoutExpired: to=True; os.killpg(p.pid,signal.SIGKILL); rc=p.wait()
    dt=time.time()-t; m1=metrics(); d=lambda k:int(m1.get(k,0)-m0.get(k,0))
    ok,why=grade(task,repo); ok=ok and not to
    diff=subprocess.run('git add -A; git diff --cached',shell=True,cwd=repo,capture_output=True,text=True,errors='replace').stdout
    ld=f'{B}/run/'+os.environ.get('LOGD','logs')+f'/{model}/{h}'; os.makedirs(ld,exist_ok=True); shutil.copy(w+'/agent.log',f'{ld}/{task}-{rep}.log'); open(f'{ld}/{task}-{rep}.diff','w').write(diff)
    row=dict(model=model,harness=h,task=task,rep=rep,ok=ok,timeout=to,rc=rc,sec=round(dt,1),prompt_tok=d('prompt_tokens_total'),gen_tok=d('tokens_predicted_total'),empty_diff=not diff.strip(),why=why[-300:])
    out.write(json.dumps(row)+'\n'); out.flush(); print(row,flush=True); shutil.rmtree(w,ignore_errors=True)
def main():
    model,hs,reps=sys.argv[1],sys.argv[2].split(','),int(sys.argv[3]); tasks=sys.argv[4].split(',') if len(sys.argv)>4 else list(T)
    res=B+'/run/agents.jsonl' if len(sys.argv)<6 else sys.argv[5]
    for d in ('work',os.environ['LOGD'],'sock'): os.makedirs(f'{B}/run/{d}',exist_ok=True)
    done={(r['model'],r['harness'],r['task'],r['rep']) for r in map(json.loads,open(res))} if os.path.exists(res) else set()
    b,g,extra=MODELS[model]
    if os.path.exists(SOCK): os.remove(SOCK)
    cmd=[b,'-m',g,'-a',model,'--host',SOCK,'-c',str(CTX),'-np','1','-ngl','99','-fa','on','--jinja','--metrics']+extra
    sl=open(f'{B}/run/'+os.environ['LOGD']+f'/server-{model}.log','ab'); s=subprocess.Popen(cmd,stdout=sl,stderr=subprocess.STDOUT)
    try:
        for _ in range(300):
            time.sleep(1)
            if s.poll() is not None: raise SystemExit('server died')
            try:
                if get('/health')[0]==200: break
            except Exception: pass
        else: raise SystemExit('server timeout')
        v=subprocess.run(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader'],capture_output=True,text=True).stdout.strip(); print('loaded',model,v,' '.join(cmd),flush=True)
        if model=='gpt-oss-20b':   # A3 gate: no scored run unless the rendered prompt asks for high effort
            c=UC('x'); c.request('POST','/apply-template',json.dumps({'messages':[{'role':'system','content':'x'},{'role':'user','content':'hi'}]}),{'Content-Type':'application/json'})
            pr=json.loads(c.getresponse().read())['prompt']; print('A3 gate, rendered prompt:',repr(pr[:300]),flush=True)
            if 'Reasoning: high' not in pr: raise SystemExit('A3 gate failed: Reasoning: high not in the rendered prompt')
        with open(res,'a') as out:
            for rep in range(1,reps+1):
                for h in hs:
                    for task in tasks:
                        if (model,h,task,rep) not in done: one(model,h,task,rep,out)
        v=subprocess.run(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader'],capture_output=True,text=True).stdout.strip(); print('after',model,v,flush=True)
    finally: s.terminate(); s.wait()
main()
