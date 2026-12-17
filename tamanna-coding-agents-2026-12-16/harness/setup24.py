# One real run of the article's 24 GB setup: downloaded folder, printed server line, printed OpenCode config, printed Claude Code variables.
# Agents run in bwrap with no network; a unix socket carries port 8080 in.
import subprocess,os,sys,json,time,socket,threading,tempfile,shutil,urllib.request,signal
B='/mnt/models/coding-2026-12'; sys.path.insert(0,B+'/harness'); W=B+'/setup-test'; os.chdir(W)
from tasks import T
from grade import seed,grade
SERVER=r'''llama-server -m UD-Q4_K_M/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf -a qwen4 --port 8080 \
  -c 65536 -np 1 -ngl 99 -fa on --jinja -lzm off \
  --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0'''
CFG='''{
  "$schema": "https://opencode.ai/config.json",
  "model": "llamacpp/qwen4",
  "providers": {
    "llamacpp": {
      "name": "llama.cpp",
      "env": ["LLAMA_API_KEY"],
      "package": "@opencode/ai/providers/openai-compatible",
      "settings": { "baseURL": "http://127.0.0.1:8080/v1" },
      "models": {
        "qwen4": {
          "name": "Qwen 4 35B",
          "limit": { "context": 65536, "output": 16384 },
          "capabilities": { "tools": true }
        }
      }
    }
  }
}
'''
CC='''export ANTHROPIC_BASE_URL=http://127.0.0.1:8080
export ANTHROPIC_AUTH_TOKEN=local
export ANTHROPIC_DEFAULT_HAIKU_MODEL=qwen4
export CLAUDE_CODE_MAX_CONTEXT_TOKENS=65536
export CLAUDE_CODE_MAX_OUTPUT_TOKENS=16384
export CLAUDE_CODE_ATTRIBUTION_HEADER=0
'''
FWD=open(B+'/harness/run_agents.py').read().split("FWD='''")[1].split("'''")[0]
SD=W+'/sock'; os.makedirs(SD,exist_ok=True); SP=SD+'/s.sock'
if os.path.exists(SP): os.remove(SP)
def pipe(a,b):
    try:
        while (d:=a.recv(65536)): b.sendall(d)
    except OSError: pass
    for s in (a,b):
        try: s.shutdown(2)
        except OSError: pass
def bridge():
    l=socket.socket(socket.AF_UNIX); l.bind(SP); l.listen(64)
    while True:
        c,_=l.accept(); u=socket.create_connection(('127.0.0.1',8080))
        for x in ((c,u),(u,c)): threading.Thread(target=pipe,args=x,daemon=True).start()
def run(name,task,script,cfg=None):
    w=tempfile.mkdtemp(prefix=name+'-',dir=W); repo,home=w+'/repo',w+'/home'; os.makedirs(repo); os.makedirs(home+'/.config/opencode'); seed(task,repo)
    subprocess.run('git init -q . && git add -A && git -c user.name=t -c user.email=t@example.invalid commit -qm init',shell=True,cwd=repo,check=True)
    if cfg: open(home+'/.config/opencode/opencode.jsonc','w').write(cfg)
    open(home+'/fwd.py','w').write(FWD); open(home+'/p.txt','w').write(T[task]['prompt'])
    open(home+'/go.sh','w').write('python3 /mnt/home/fwd.py & sleep 0.5; cd /mnt/repo; exec </dev/null\n'+script)
    bw=['bwrap','--ro-bind','/','/','--dev','/dev','--proc','/proc','--tmpfs','/home','--tmpfs','/tmp','--tmpfs','/mnt','--tmpfs','/run','--ro-bind',B+'/tools','/mnt/tools','--bind',repo,'/mnt/repo','--bind',home,'/mnt/home','--bind',SD,'/mnt/sock','--unshare-all','--die-with-parent','--new-session','--clearenv']
    for k,v in {'HOME':'/mnt/home','PATH':'/mnt/tools/node_modules/.bin:/usr/bin:/bin','TERM':'dumb','LANG':'C.UTF-8'}.items(): bw+=['--setenv',k,v]
    t=time.time(); p=subprocess.run(bw+['bash','/mnt/home/go.sh'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace',timeout=900)
    ok,why=grade(task,repo); print(f'== {name} {task} ok={ok} rc={p.returncode} sec={time.time()-t:.0f}\n{p.stdout[-600:]}\n{"" if ok else why[-300:]}',flush=True); shutil.rmtree(w,ignore_errors=True)
env=dict(os.environ,PATH='/mnt/models/qwen4-2026-12-04/llama.cpp-b13012/build/bin:'+os.environ['PATH'])
s=subprocess.Popen(['bash','-c','exec '+SERVER],stdout=open('server.log','w'),stderr=subprocess.STDOUT,env=env)
try:
    for _ in range(300):
        time.sleep(1); assert s.poll() is None,'server died'
        try: urllib.request.urlopen('http://127.0.0.1:8080/health',timeout=2); break
        except Exception: pass
    print('VRAM',subprocess.run(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader'],capture_output=True,text=True).stdout.strip(),flush=True)
    threading.Thread(target=bridge,daemon=True).start()
    noenv=CFG.replace('      "env": ["LLAMA_API_KEY"],\n','')
    run('opencode-noenv','T1','opencode run "$(cat /mnt/home/p.txt)"\n',noenv)
    run('opencode-env','T1','export LLAMA_API_KEY=local\nopencode run "$(cat /mnt/home/p.txt)"\n',CFG)
    run('claude','T1',CC+'claude --model qwen4 --dangerously-skip-permissions -p "$(cat /mnt/home/p.txt)"\n')
    run('claude-asis','T1',CC+'claude --model qwen4 --permission-mode acceptEdits -p "$(cat /mnt/home/p.txt)"\n')
finally: s.terminate(); s.wait()
print('SETUP24DONE')
