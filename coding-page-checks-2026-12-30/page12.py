#!/usr/bin/env python3
"""Runs the page's printed 12 GB Qwen 4 command on the 3060 (only the file path changed): VRAM and a tool call, then a near-full prompt at higher -ncmoe values for cards with a screen."""
import json, os, re, subprocess, time, urllib.request
os.chdir(os.path.expanduser('~/page-check-2026-12-30')); page = open('page.md').read()
line = next(x for x in re.findall(r'```bash\n(.*?)```', page, re.S) if '-ncmoe 28' in x); a = line.replace('\\\n', ' ').split()
a[0] = '/home/user/dory2-2026-12/main/build/bin/llama-server'; a[a.index('-m') + 1] = '/home/user/qwen4-64k-2026-12-30/stage/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf'
post = lambda p, d: json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8080' + p, json.dumps(d).encode(), {'Content-Type': 'application/json'}), timeout=600))
vram = lambda: int(subprocess.check_output(['nvidia-smi', '--query-gpu=memory.used', '--format=csv,noheader,nounits']).split()[0])
assert vram() < 300, 'GPU busy'
T = [{'type': 'function', 'function': {'name': 'read_file', 'parameters': {'type': 'object', 'properties': {'path': {'type': 'string'}}, 'required': ['path']}}}]
for n in ('28', '29', '30', '31'):
    b = list(a); b[b.index('-ncmoe') + 1] = n; o = {'ncmoe': n, 'args': b[3:] if n == '28' else None}
    s = subprocess.Popen(b, stdout=open(f'page12-{n}.log', 'w'), stderr=subprocess.STDOUT, env={**os.environ, 'LD_LIBRARY_PATH': '/home/user/cuda-12.8/lib64'})
    try:
        for _ in range(300):
            assert s.poll() is None, 'server exited'
            try: urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=2); break
            except Exception: time.sleep(1)
        o['tool'] = post('/v1/chat/completions', {'model': 'qwen4', 'messages': [{'role': 'user', 'content': 'What is in the file a.txt? Use the tool.'}], 'tools': T, 'max_tokens': 3000})['choices'][0]['message'].get('tool_calls') if n == '28' else None
        k = post('/tokenize', {'content': 'The quick brown fox jumps over the lazy dog while seven wizards count stars.\n' * 5000})['tokens'][:64680 if n == '28' else 8192]
        t = post('/completion', {'prompt': k, 'n_predict': 128, 'cache_prompt': False, 'ignore_eos': True})['timings']; o.update(read=round(t['prompt_per_second']), write=round(t['predicted_per_second'], 1), vram=vram())
    except Exception as e: o['error'] = repr(e)[:200]
    finally: s.terminate(); s.wait(); time.sleep(3)
    print(json.dumps(o), flush=True)
