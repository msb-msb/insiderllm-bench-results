import os,sys,subprocess,tempfile,shutil,ast
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tasks import T
VISIBLE=lambda n: os.path.basename(n).startswith('test_')
BW=['bwrap','--ro-bind','/','/','--dev','/dev','--proc','/proc','--tmpfs','/home','--tmpfs','/mnt','--unshare-all','--die-with-parent']
def ut(d,mod,timeout=60):
    # graded code is model-written: run it sandboxed, no network
    try: r=subprocess.run(BW+['--bind',d,'/mnt/work','--chdir','/mnt/work','python3','-B','-m','unittest',mod],capture_output=True,text=True,timeout=timeout)
    except subprocess.TimeoutExpired: return False,'timeout'
    return r.returncode==0,(r.stderr or r.stdout)[-600:]
def grade(task,repo):
    t=T[task]; tmp=tempfile.mkdtemp(prefix='grade-',dir='/tmp')
    d=os.path.join(tmp,'r'); shutil.copytree(repo,d,ignore=shutil.ignore_patterns('.git','__pycache__','.aider*'))
    try:
        if task=='T5':
            if open(os.path.join(d,'roman.py')).read()!=t['files']['roman.py']: return False,'roman.py changed'
            if not os.path.exists(os.path.join(d,'test_roman.py')): return False,'no test file'
            ok,e=ut(d,'test_roman')
            if not ok: return False,'own tests fail: '+e
            r=subprocess.run(['grep','-c','def test',os.path.join(d,'test_roman.py')],capture_output=True,text=True)
            if int(r.stdout or 0)<1: return False,'no tests'
            alive=[]
            for i,m in enumerate(t['mutants']):
                open(os.path.join(d,'roman.py'),'w').write(m)
                if ut(d,'test_roman')[0]: alive.append(i)
            return not alive,f'mutants survived: {alive}'
        for n,c in t['files'].items():
            if VISIBLE(n): open(os.path.join(d,n),'w').write(c)
            # visible tests restored from the originals
        for n in t['files']:
            if VISIBLE(n):
                ok,e=ut(d,n[:-3])
                if not ok: return False,'visible: '+e
        open(os.path.join(d,'hidden_check.py'),'w').write(t['hidden'])
        ok,e=ut(d,'hidden_check'); return ok,'' if ok else 'hidden: '+e
    finally: shutil.rmtree(tmp,ignore_errors=True)
def seed(task,d):
    for n,c in T[task]['files'].items():
        p=os.path.join(d,n); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w').write(c)
