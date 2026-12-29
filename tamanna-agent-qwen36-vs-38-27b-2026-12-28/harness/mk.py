import difflib,sys
D='/home/minotaur/agent-27b-2026-12-28'; src='/mnt/models/coding-2026-12/harness/run_agents.py'
a=open(src).read(); s=a
def r(x,y):
    global s
    assert s.count(x)==1,(s.count(x),x); s=s.replace(x,y)
r("/home/minotaur/nariq-t/model/Qwen3.8-27B-UD-Q4_K_XL.gguf',QS),",f"{D}/model/Qwen3.8-27B-UD-Q4_K_XL.gguf',QS),\n 'qwen3.6-27b':(STOCK,'{D}/model/Qwen3.6-27B-UD-Q4_K_XL.gguf',QS),")
r("f'{B}/run/server-{model}.log'","f'{B}/run/'+os.environ['LOGD']+f'/server-{model}.log'")
r("for d in ('work','logs','sock')","for d in ('work',os.environ['LOGD'],'sock')")
open(D+'/run_agents_27b.py','w').write(s)
open(D+'/run_agents_27b.diff','w').writelines(difflib.unified_diff(a.splitlines(True),s.splitlines(True),'run_agents.py','run_agents_27b.py'))
