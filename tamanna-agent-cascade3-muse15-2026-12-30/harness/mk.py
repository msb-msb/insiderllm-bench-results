import difflib
D='/home/user/agent-new2-2026-12-30'; src='/mnt/models/coding-2026-12/harness/run_agents.py'; a=open(src).read(); s=a
def r(x,y):
    global s
    assert s.count(x)==1,(s.count(x),x); s=s.replace(x,y)
r("MODELS={\n","""MODELS={
 'cascade-3-30b':(STOCK,M+'bartowski-Nemotron-Labs-Cascade-3-30B-A3B-GGUF-c7f1d2f6/Nemotron-Labs-Cascade-3-30B-A3B-Q4_K_S.gguf',smp('1.0','0.95','0','0.05')),
 'muse-glimmer-1.5-30b':(STOCK,M+'unsloth-Muse-Glimmer-1.5-30B-GGUF-3fd47b68/Muse-Glimmer-1.5-30B-UD-Q4_K_XL.gguf',smp('1.0','0.95','64','0.05')),
""")
r("f'{B}/run/server-{model}.log'","f'{B}/run/'+os.environ['LOGD']+f'/server-{model}.log'")
r("for d in ('work','logs','sock')","for d in ('work',os.environ['LOGD'],'sock')")
open(D+'/run_agents_new2.py','w').write(s)
open(D+'/run_agents_new2.diff','w').writelines(difflib.unified_diff(a.splitlines(True),s.splitlines(True),'run_agents.py','run_agents_new2.py'))
