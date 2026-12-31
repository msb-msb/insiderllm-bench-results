#!/usr/bin/env python3
"""Checks for the coding models page. 1) The page's own Qwen 4 server line and OpenCode config on OpenCode 2.7.0 and 2.5.1.
2) Which agent models leave room for the 1.5B autocomplete model on a 24 GB card: both servers up, a near-full 64K prompt before and after."""
import json, os, re, subprocess, sys, threading, time, urllib.request
W = os.path.expanduser('~/page-check-2026-12-30'); B = '/mnt/models/coding-2026-12'; BIN = '/mnt/models/qwen4-2026-12-04/llama.cpp-b13012/build/bin/llama-server'
os.chdir(W); sys.path.insert(0, B + '/harness'); out = open('results.jsonl', 'a')
def rec(**k): k['time'] = time.strftime('%F %T'); out.write(json.dumps(k) + '\n'); out.flush(); print(k, flush=True)
def vram(): return int(subprocess.check_output(['nvidia-smi', '--query-gpu=memory.used', '--format=csv,noheader,nounits']).split()[0])
def post(port, p, d, t=900): return json.load(urllib.request.urlopen(urllib.request.Request(f'http://127.0.0.1:{port}{p}', json.dumps(d).encode(), {'Content-Type': 'application/json'}), timeout=t))
def up(args, port, name):
    s = subprocess.Popen([BIN] + args + ['--port', str(port)], stdout=open(f'{name}.log', 'w'), stderr=subprocess.STDOUT)
    for _ in range(900):
        if s.poll() is not None: raise RuntimeError(f'{name} exited {s.returncode}')
        try: urllib.request.urlopen(f'http://127.0.0.1:{port}/health', timeout=2); return s
        except Exception: time.sleep(1)
    s.kill(); raise RuntimeError('timeout')
def down(s):
    if s and s.poll() is None: s.terminate(); s.wait()
    time.sleep(3)
Q4 = '/mnt/models/qwen4-2026-12-04/model/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf'; M = B + '/models/'
AC = M + 'ggml-org-Qwen2.5-Coder-1.5B-Q8_0-GGUF/qwen2.5-coder-1.5b-q8_0.gguf'
def full(port):
    t = post(port, '/tokenize', {'content': 'The quick brown fox jumps over the lazy dog while seven wizards count %d stars.\n' * 5000 })['tokens'][:64680]
    t0 = time.time(); r = post(port, '/completion', {'prompt': t, 'n_predict': 32, 'cache_prompt': False, 'ignore_eos': True}); return r['timings']['prompt_n']
def pair(name, model, extra):
    a = b = None; base = vram()
    try:
        a = up(['-m', model, '-c', '65536', '-np', '1', '-ngl', '99', '-fa', 'on', '--jinja'] + extra, 8080, 'agent-' + name); n1 = full(8080); v1 = vram()
        b = up(['-m', AC, '-c', '8192', '-np', '1', '-ngl', '99', '-fa', 'on'], 8012, 'auto-' + name)
        w = post(8012, '/infill', {'input_prefix': 'def is_even(n):\n    return ', 'input_suffix': '\n\nprint(is_even(4))\n', 'n_predict': 16})['content']; n2 = full(8080)
        rec(check='pair', agent=name, extra=extra, ok=True, before=base, agent_alone=v1, both=vram(), prompts=[n1, n2], infill=w); return True
    except Exception as e: rec(check='pair', agent=name, extra=extra, ok=False, why=repr(e)[:200], agent_alone=vram()); return False
    finally: down(b); down(a)
def opencode():
    src = open(B + '/harness/setup24.py').read(); page = open('page.md').read()
    cfg = re.search(r'opencode\.jsonc`:\n\n```json\n(.*?)```', page, re.S)[1]; json.loads(cfg)
    line = next(x for x in re.findall(r'```bash\n(.*?)```', page, re.S) if '-lzm off' in x)
    a = line.replace('\\\n', ' ').split(); a[a.index('-m') + 1] = Q4; assert a[0] == 'llama-server'; i = a.index('--port'); del a[i:i + 2]
    ns = {}; pre = src.split("env=dict(os.environ")[0].replace("W=B+'/setup-test'", f"W={W!r}"); s = None
    pre = pre.replace("B+'/tools','/mnt/tools'", "TOOLS,'/mnt/tools'"); exec(pre, ns)
    try:
        s = up(a[1:], 8080, 'page-qwen4'); rec(check='page-server', args=a[1:], vram=vram()); threading.Thread(target=ns['bridge'], daemon=True).start()
        for v in ('2.7.0', '2.5.1'):
            ns['TOOLS'] = f'{W}/tools-{v}'
            got = subprocess.run([f'{W}/tools-{v}/node_modules/.bin/opencode', '--version'], capture_output=True, text=True, env={'PATH': os.environ['PATH'], 'HOME': W}).stdout.strip(); rec(check='version', want=v, got=got)
            for t in (['T1', 'T3', 'T4'] if v == '2.7.0' else ['T1']):
                try: ns['run']('opencode-' + v, t, 'opencode run "$(cat /mnt/home/p.txt)"\n', cfg)
                except Exception as e: rec(check='run', v=v, task=t, why=repr(e)[:200])
    finally: down(s)
if vram() > 300: raise SystemExit('GPU busy')
opencode()
C = '/mnt/models/qwen4-2026-12-04/control/Qwen3.6-35B-A3B-UD-Q4_K_M.gguf'; N = '/home/user/nariq-t/model/Qwen3.8-27B-UD-Q4_K_XL.gguf'
for n, m in (('ornith-1.5-35b', M + 'ornith-ai-Ornith-1.5-35B-A3B-GGUF/Ornith-1.5-35B-Q4_K_M.gguf'), ('qwen3.6-35b-a3b', C), ('qwen3.8-27b', N)): pair(n, m, [])
for k in range(0, 9):
    if pair('qwen4-35b-a3b', Q4, ['-lzm', 'off'] + (['-ncmoe', str(k)] if k else [])): break
print('CHECKDONE', flush=True)
