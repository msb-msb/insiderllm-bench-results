#!/usr/bin/env python3
"""Save-to-disk test. Usage:
  harness.py CONFIG prep MODEL            build the prompts for MODEL into prompts/MODEL.json
  harness.py CONFIG fit MODEL             start, read the long document once, print memory and speed
  harness.py CONFIG run OUTDIR REPS [MODEL ...] [--only COND,..] [--case long,short]
Stdlib only. It stops only servers it started itself, with SIGTERM."""
import ctypes, hashlib, http.client, json, mmap, os, random, re, shutil, signal, subprocess, sys, time
B = os.path.expanduser('~/save-chat-2026-12'); PORT = 8099; CTX = 32768; NGEN = 96
T_START, T_REQ, T_SLOT, T_STOP = 900, 1800, 900, 900      # seconds
FLOOR = 30 * 10**9
A = "In the winter the county surveyor painted the code KESTREL-4471 on the boundary stone beside the pond."
F = "The ferryman's brass key, which he lent me for a week, was stamped with the code HERON-9026."
Q1 = "What code did the county surveyor paint on the boundary stone? Give the code first, then say in two sentences what else the nearby text is about."
Q2 = "What code was stamped on the ferryman's brass key? Give the code first, then say in two sentences what else the nearby text is about."
ANS = {'q1': 'KESTREL-4471', 'q2': 'HERON-9026'}
now = lambda: time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
def user(doc, q): return "Read this document, then answer the question at the end.\n\n" + doc + "\n\nQuestion: " + q
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        while b := f.read(1 << 24): h.update(b)
    return h.hexdigest()
def req(method, path, body=None, t=60):
    c = http.client.HTTPConnection('127.0.0.1', PORT, timeout=t)
    c.request(method, path, json.dumps(body) if body is not None else None, {'Content-Type': 'application/json'})
    r = c.getresponse(); d = r.read(); c.close()
    if r.status != 200: raise RuntimeError(f'{path} {r.status} {d[:300]!r}')
    return json.loads(d) if d[:1] in b'{[' else d.decode()

class Server:
    def __init__(s, cfg, m, log, extra=()):
        s.log = log; mc = cfg['models'][m]
        cmd = [f'{B}/llama.cpp/build/bin/llama-server', '-m', os.path.expanduser(mc['path']), '-c', str(cfg.get('ctx', CTX)), '-np', '1', '-ngl', '99',
               '--jinja', '--host', '127.0.0.1', '--port', str(PORT), '--metrics', '--slots', '-lv', '4', '-fit', 'off', *mc.get('args', []), *extra]
        s.cmd = cmd; env = dict(os.environ); env.update(cfg.get('env', {}))
        s.f = open(log, 'ab'); t = time.monotonic()
        s.p = subprocess.Popen(cmd, stdout=s.f, stderr=subprocess.STDOUT, env=env)
        while True:
            if s.p.poll() is not None: raise RuntimeError(f'server exited {s.p.returncode}, see {log}')
            try:
                if req('GET', '/health', t=5).get('status') == 'ok': break
            except (OSError, RuntimeError, http.client.HTTPException): pass
            if time.monotonic() - t > T_START: s.stop(); raise RuntimeError('start timeout')
            time.sleep(0.05)
        s.start_s = round(time.monotonic() - t, 3)
    def io(s):
        return {k: int(v) for k, v in (l.split(': ') for l in open(f'/proc/{s.p.pid}/io').read().split('\n') if l)}['read_bytes']
    def stop(s):
        t = time.monotonic(); s.p.send_signal(signal.SIGTERM)
        try: s.p.wait(T_STOP); how = 'clean'
        except subprocess.TimeoutExpired: s.p.kill(); s.p.wait(); how = 'KILLED'
        s.f.close(); return {'stop_s': round(time.monotonic() - t, 3), 'exit': s.p.returncode, 'how': how}

def ask(srv, content):
    body = {'messages': [{'role': 'user', 'content': content}], 'stream': True, 'temperature': 0, 'top_k': 1, 'seed': 1, 'max_tokens': NGEN,
            'cache_prompt': True, 'chat_template_kwargs': {'enable_thinking': False}}
    io0 = srv.io(); c = http.client.HTTPConnection('127.0.0.1', PORT, timeout=T_REQ); t = time.monotonic(); first = None; text = ''; tim = None
    c.request('POST', '/v1/chat/completions', json.dumps(body), {'Content-Type': 'application/json'}); r = c.getresponse()
    if r.status != 200: raise RuntimeError(f'chat {r.status} {r.read()[:300]!r}')
    for line in r:
        if not line.startswith(b'data: ') or line.strip() == b'data: [DONE]': continue
        d = json.loads(line[6:])
        if 'error' in d: raise RuntimeError(str(d['error']))
        tim = d.get('timings') or tim
        for ch in d.get('choices', []):
            x = ch.get('delta', {}); y = (x.get('content') or '') + (x.get('reasoning_content') or '')
            if y and first is None: first = time.monotonic() - t
            text += y
        if time.monotonic() - t > T_REQ: raise RuntimeError('request timeout')
    c.close()
    return {'ttft_s': round(first, 4), 'total_s': round(time.monotonic() - t, 3), 'cache_n': tim['cache_n'], 'prompt_n': tim['prompt_n'],
            'prompt_ms': tim['prompt_ms'], 'predicted_n': tim['predicted_n'], 'timings': tim, 'text': text, 'read_bytes': srv.io() - io0}

libc = ctypes.CDLL(None, use_errno=True)
def resident(p):
    """bytes of the file now in the page cache"""
    n = os.path.getsize(p)
    if not n: return 0
    with open(p, 'rb') as f: mm = mmap.mmap(f.fileno(), n, flags=mmap.MAP_PRIVATE, prot=mmap.PROT_READ | mmap.PROT_WRITE)
    pages = (n + 4095) // 4096; vec = (ctypes.c_ubyte * pages)(); buf = ctypes.c_char.from_buffer(mm)
    r = libc.mincore(ctypes.c_void_p(ctypes.addressof(buf)), ctypes.c_size_t(n), vec); del buf; mm.close()
    if r: raise OSError(ctypes.get_errno(), 'mincore')
    return sum(b & 1 for b in bytes(vec)) * 4096
def shards(cfg, m):
    p = os.path.expanduser(cfg['models'][m]['path']); g = re.match(r'(.*)-00001-of-(\d+)\.gguf$', p)
    return [f'{g[1]}-{i:05d}-of-{g[2]}.gguf' for i in range(1, int(g[2]) + 1)] if g else [p]
def cool(cfg, m, files):
    """fallback from the plan: sync, read more than RAM from other files, then ask the kernel to drop what is left; log what stayed in RAM"""
    t = time.monotonic(); os.sync(); n = 0
    for p in cfg['filler']:
        with open(os.path.expanduser(p), 'rb', buffering=0) as f:
            while b := f.read(1 << 24): n += len(b)
    all_ = files + shards(cfg, m); after_read = sum(map(resident, files))
    for p in all_:
        fd = os.open(p, os.O_RDONLY); os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED); os.close(fd)
    return {'filler_bytes': n, 'saved_in_ram_after_filler': after_read, 'saved_in_ram_final': sum(map(resident, files)),
            'model_in_ram_final': sum(map(resident, shards(cfg, m))), 'cool_s': round(time.monotonic() - t, 1)}
def listing(d):
    out = []
    for r, _, fs in os.walk(d):
        for f in fs: p = os.path.join(r, f); st = os.stat(p); out.append({'file': f, 'bytes': st.st_size, 'mode': oct(st.st_mode & 0o777), 'sha256': sha(p)})
    return {'dir_mode': oct(os.stat(d).st_mode & 0o777), 'files': sorted(out, key=lambda x: x['file'])}
def gpu(): return subprocess.run(['nvidia-smi', '--query-gpu=memory.used,temperature.gpu', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout.strip()
def disk_metrics():
    return {k: float(v) for k, v in re.findall(r'^llamacpp:(prompt_cache_disk_\S+) (\S+)$', req('GET', '/metrics'), re.M)}

def session(cfg, m, case, cond, out, tag):
    P = json.load(open(f'{B}/prompts/{m}.json'))[case]; q1, q2 = user(P['doc'], Q1), user(P['doc'], Q2)
    save = f'{B}/saves/{tag}'; os.makedirs(save); log = f'{out}/logs/{tag}'; R = {'tag': tag, 'model': m, 'case': case, 'cond': cond, 'begin': now(), 'gpu_before': gpu()}
    long_ = case == 'long'; srv = None
    try:
        if shutil.disk_usage(B).free < FLOOR + 6 * 10**9: raise SystemExit('STOP: disk floor')
        if int(R['gpu_before'].split(',')[0]) > 300: raise SystemExit('STOP: GPU in use by something else')
        if cond in ('N', 'W'):
            if long_: R['cool'] = cool(cfg, m, [])
            srv = Server(cfg, m, log + '.1.log'); R['cmd'] = srv.cmd; R['start_s'] = srv.start_s
            if cond == 'W': R['first'] = ask(srv, q1)
            R['new_q'] = ask(srv, q2); R['gpu_loaded'] = gpu()
            if cond == 'W': R['same_q'] = ask(srv, q2)
            R['stop'] = srv.stop(); srv = None
        elif cond == 'S':
            x = ['--slot-save-path', save]; srv = Server(cfg, m, log + '.1.log', x); R['cmd'] = srv.cmd
            R['first'] = ask(srv, q1); t = time.monotonic(); R['save'] = req('POST', '/slots/0?action=save', {'filename': 'chat.bin'}, T_SLOT); R['save_client_s'] = round(time.monotonic() - t, 3)
            R['stop'] = srv.stop(); srv = None; R['saved'] = listing(save); f = f'{save}/chat.bin'
            R['cool'] = cool(cfg, m, [f]) if long_ else None
            srv = Server(cfg, m, log + '.2.log', x); R['start_s'] = srv.start_s; R['saved_in_ram_before_restore'] = resident(f)
            i = srv.io(); t = time.monotonic(); R['restore'] = req('POST', '/slots/0?action=restore', {'filename': 'chat.bin'}, T_SLOT)
            R['restore_client_s'] = round(time.monotonic() - t, 3); R['restore_read_bytes'] = srv.io() - i
            R['new_q'] = ask(srv, q2); R['gpu_loaded'] = gpu()
            R['restore_again'] = req('POST', '/slots/0?action=restore', {'filename': 'chat.bin'}, T_SLOT); R['same_q'] = ask(srv, q1)
            req('POST', '/slots/0?action=erase', {}, T_SLOT); R['file_exists_after_erase'] = os.path.exists(f)
            R['stop2'] = srv.stop(); srv = None
        else:
            d1, d2 = save + '/a', save + '/b'; os.makedirs(d1); os.makedirs(d2); mn = ['--cache-disk-min-tokens', '64'] if cond == 'Dlow' else []
            srv = Server(cfg, m, log + '.1.log', ['--cache-disk', d1, *mn]); R['cmd'] = srv.cmd
            R['first'] = ask(srv, q1); R['stop'] = srv.stop(); srv = None; R['saved'] = listing(d1)
            for x in os.listdir(d1): os.link(f'{d1}/{x}', f'{d2}/{x}')
            fs = [f'{d1}/{x}' for x in os.listdir(d1)]; R['cool'] = cool(cfg, m, fs) if long_ else None
            srv = Server(cfg, m, log + '.2.log', ['--cache-disk', d1, *mn]); R['start_s'] = srv.start_s
            R['saved_in_ram_before_restore'] = sum(map(resident, fs)); R['new_q'] = ask(srv, q2); R['gpu_loaded'] = gpu(); R['disk_metrics'] = disk_metrics()
            R['stop2'] = srv.stop(); srv = None
            srv = Server(cfg, m, log + '.3.log', ['--cache-disk', d2, *mn]); R['same_q'] = ask(srv, q1); R['disk_metrics_same'] = disk_metrics(); R['stop3'] = srv.stop(); srv = None
        for k, q in (('first', 'q1'), ('new_q', 'q2'), ('same_q', 'q2' if cond == 'W' else 'q1')):
            if k in R: R[k]['right'] = ANS[q] in R[k]['text']
        R['ok'] = True
    except Exception as e: R['ok'] = False; R['error'] = f'{type(e).__name__}: {e}'
    finally:
        if srv: R['stop_after_fault'] = srv.stop()
        for r, ds, fs in os.walk(save, topdown=False):          # only this run's own saved files
            for x in fs: os.unlink(os.path.join(r, x))
            os.rmdir(r)
    R['end'] = now(); return R

def main():
    cfg = json.load(open(sys.argv[1])); mode = sys.argv[2]
    if mode == 'prep':
        m = sys.argv[3]; src = open(f'{B}/walden-pg205.txt', encoding='utf-8-sig').read().replace('\r', ''); src = src[src.index('\nEconomy\n\n\n') if '\nEconomy\n\n\n' in src else [x.start() for x in re.finditer(r'\nEconomy\n', src)][-1]:src.index('*** END OF')]
        paras = [' '.join(p.split()) for p in src.split('\n\n') if p.strip()]; words = ' \n\n '.join(paras).split(' ')
        srv = Server(cfg, m, f'{B}/prep-{m}.log'); res = {}
        def toks(doc, q):
            p = req('POST', '/apply-template', {'messages': [{'role': 'user', 'content': user(doc, q)}], 'chat_template_kwargs': {'enable_thinking': False}})['prompt']
            return req('POST', '/tokenize', {'content': p, 'add_special': True, 'parse_special': True})['tokens']
        def mk(n): w = words[:n]; i, j = n // 4, 7 * n // 10; return ' '.join(w[:i] + [A] + w[i:j] + [F] + w[j:]).replace(' \n\n ', '\n\n').strip()
        for case, target in (('long', cfg.get('long', 30000)), ('short', 500)):
            lo, hi = 10, 40000
            while lo < hi:
                mid = (lo + hi + 1) // 2
                if max(len(toks(mk(mid), Q1)), len(toks(mk(mid), Q2))) <= target: lo = mid
                else: hi = mid - 1
            doc = mk(lo); a, b = toks(doc, Q1), toks(doc, Q2); k = next(i for i, (x, y) in enumerate(zip(a, b)) if x != y)
            res[case] = {'doc': doc, 'n_q1': len(a), 'n_q2': len(b), 'shared': k, 'doc_sha256': hashlib.sha256(doc.encode()).hexdigest()}
            print(m, case, {x: y for x, y in res[case].items() if x != 'doc'}, flush=True)
        srv.stop(); os.makedirs(f'{B}/prompts', exist_ok=True); json.dump(res, open(f'{B}/prompts/{m}.json', 'w'))
    elif mode == 'fit':
        m = sys.argv[3]; P = json.load(open(f'{B}/prompts/{m}.json')); srv = Server(cfg, m, f'{B}/fit-{m}.log'); g0 = gpu()
        r = ask(srv, user(P['long']['doc'], Q1)); print(m, 'start', srv.start_s, 'gpu', g0, '->', gpu(), {k: r[k] for k in ('ttft_s', 'total_s', 'cache_n', 'prompt_n')}, 'pp', round(r['prompt_n'] / r['prompt_ms'] * 1000), 'tg', round(r['timings']['predicted_per_second'], 1), repr(r['text'][:80]), srv.stop())
    else:
        out, reps = sys.argv[3], int(sys.argv[4]); av = sys.argv[5:]; opt = {'--only': 'N,S,D,W,Dlow', '--case': 'long,short'}
        for k in opt:
            if k in av: i = av.index(k); opt[k] = av[i + 1]; del av[i:i + 2]
        models = av or list(cfg['models']); os.makedirs(out + '/logs'); deadline = cfg.get('deadline_utc'); plan = []
        for rep in range(1, reps + 1):
            for mi, m in enumerate(models):
                for case in opt['--case'].split(','):
                    cs = [c for c in (['N', 'S', 'D', 'W'] if case == 'long' else ['N', 'S', 'D', 'Dlow', 'W']) if c in opt['--only'].split(',')]
                    k = (rep - 1 + mi) % len(cs); plan += [(m, case, c, rep) for c in cs[k:] + cs[:k]]
        faults = 0; json.dump(plan, open(out + '/plan.json', 'w'))
        for m, case, c, rep in plan:
            for attempt in (1, 2):
                if deadline and now() > deadline: print('STOP: deadline', flush=True); return
                R = session(cfg, m, case, c, out, f'{m}-{case}-{c}-r{rep}-a{attempt}'); R['rep'] = rep; R['attempt'] = attempt
                with open(out + '/results.jsonl', 'a') as f: f.write(json.dumps(R) + '\n')
                print(R['end'], R['tag'], 'ok' if R['ok'] else R['error'], *(f"{k}: {R[k]['cache_n']}+{R[k]['prompt_n']} {R[k]['ttft_s']}s {'right' if R[k]['right'] else 'WRONG'}" for k in ('new_q', 'same_q') if k in R and 'right' in R[k]), flush=True)
                if R['ok']: break
                faults += 1
            else: print('STOP: same session failed twice', flush=True); return
            if faults >= 4: print('STOP: 4 faults', flush=True); return
        print('ALL_DONE', flush=True)
main()
