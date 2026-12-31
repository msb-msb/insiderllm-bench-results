#!/usr/bin/env python3
"""Bonsai 2.5 27B Q2_0 on the 3060: VRAM with a near-full prompt at 64K, 48K, 32K. Waits for the 64K batch run to finish first."""
import json, os, shutil, subprocess, time, urllib.request, hashlib
W = os.path.expanduser('~/page-check-2026-12-30'); S = '/mnt/llmdata/LLM_repo/prism-ml-Ternary-Bonsai-2.5-27B-GGUF-28a7093c/Ternary-Bonsai-2.5-27B-Q2_0.gguf'; m = W + '/bonsai.gguf'
BIN = '/home/user/dory2-2026-12/main/build/bin/llama-server'; E = {**os.environ, 'LD_LIBRARY_PATH': '/home/user/cuda-12.8/lib64'}
while subprocess.run(['pgrep', '-f', 'python3 run64k.py'], capture_output=True).stdout.strip(): time.sleep(10)
def vram(): return int(subprocess.check_output(['nvidia-smi', '--query-gpu=memory.used', '--format=csv,noheader,nounits']).split()[0])
def post(p, d): return json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8090' + p, json.dumps(d).encode(), {'Content-Type': 'application/json'}), timeout=1200))
if vram() > 300: raise SystemExit('GPU busy')
if shutil.disk_usage(W).free < 38 * 2**30: raise SystemExit('disk floor')
if not os.path.exists(m): shutil.copyfile(S, m + '.part'); os.rename(m + '.part', m)
h = hashlib.sha256()
with open(m, 'rb') as f:
    while b := f.read(1 << 24): h.update(b)
print('sha256', h.hexdigest(), 'want', open(os.path.dirname(S) + '/SHA256SUMS').read(), flush=True)
for c in (65536, 49152, 32768):
    s = subprocess.Popen([BIN, '-m', m, '-c', str(c), '-np', '1', '-ngl', '99', '-fa', 'on', '--jinja', '--temp', '1.0', '--top-p', '0.95', '--top-k', '20', '--min-p', '0', '--port', '8090'], stdout=open(f'{W}/bonsai-{c}.log', 'w'), stderr=subprocess.STDOUT, env=E)
    try:
        for _ in range(600):
            if s.poll() is not None: raise RuntimeError(f'exit {s.returncode}')
            try: urllib.request.urlopen('http://127.0.0.1:8090/health', timeout=2); break
            except Exception: time.sleep(1)
        v0 = vram(); t = post('/tokenize', {'content': 'The quick brown fox jumps over the lazy dog while seven wizards count stars.\n' * 5000})['tokens'][:c - 600]
        r = post('/completion', {'prompt': t, 'n_predict': 64, 'cache_prompt': False, 'ignore_eos': True})['timings']
        x = post('/v1/chat/completions', {'messages': [{'role': 'user', 'content': 'What is in the file a.txt? Use the tool.'}], 'max_tokens': 2000, 'tools': [{'type': 'function', 'function': {'name': 'read_file', 'parameters': {'type': 'object', 'properties': {'path': {'type': 'string'}}, 'required': ['path']}}}]})['choices'][0]['message'].get('tool_calls')
        print(json.dumps(dict(ctx=c, loaded=v0, after=vram(), prompt_n=r['prompt_n'], write=round(r['predicted_per_second'], 1), tool=bool(x))), flush=True)
    except Exception as e: print(json.dumps(dict(ctx=c, fail=repr(e)[:200])), flush=True)
    finally: s.terminate(); s.wait(); time.sleep(3)
print('BONSAIDONE', flush=True)
