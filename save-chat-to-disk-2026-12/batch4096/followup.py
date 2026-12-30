#!/usr/bin/env python3
"""Follow-up to harness.py: Qwen 4 on Rushuna with the tuned batch. Usage: followup.py smoke | followup.py run
Reuses the original harness's functions (same prompts, same cooling, same request), with its own server command and output folder."""
import json, os, re, shutil, subprocess, sys, threading, time
B = os.path.expanduser('~/save-chat-2026-12'); HERE = os.path.dirname(os.path.abspath(__file__))
src = open(f'{B}/harness.py').read(); assert src.rstrip().endswith('\nmain()'); src = src.rstrip()[:-len('main()')]
g = {'__name__': 'h'}; exec(compile(src, 'harness.py', 'exec'), g)
req, ask, cool, resident, listing, gpu, now, user, shards = (g[k] for k in 'req ask cool resident listing gpu now user shards'.split())
cfg = json.load(open(f'{B}/rushuna.json')); M = 'qwen4-35b'; P = json.load(open(f'{B}/prompts/{M}.json'))
MODEL = os.path.expanduser(cfg['models'][M]['path'])
TUNED = ['-c', '32768', '-np', '1', '--jinja', '-ngl', '99', '-ncmoe', '27', '-b', '4096', '-ub', '4096', '-fa', 'on']
class Srv(g['Server']):
    def __init__(s, log, extra, verbose=True):
        s.log = log; s.cmd = [f'{B}/llama.cpp/build/bin/llama-server', '-m', MODEL, *TUNED, *extra, '--host', '127.0.0.1', '--port', str(g['PORT']), '--metrics', '--slots', *(['-lv', '4'] if verbose else [])]
        env = dict(os.environ); env.update(cfg['env']); s.f = open(log, 'ab'); t = time.monotonic()
        s.p = subprocess.Popen(s.cmd, stdout=s.f, stderr=subprocess.STDOUT, env=env)
        while True:
            if s.p.poll() is not None: raise RuntimeError(f'server exited {s.p.returncode}, see {log}')
            try:
                if req('GET', '/health', t=5).get('status') == 'ok': break
            except (OSError, RuntimeError, g['http'].client.HTTPException): pass
            if time.monotonic() - t > 900: s.stop(); raise RuntimeError('start timeout')
            time.sleep(0.05)
        s.start_s = round(time.monotonic() - t, 3)
def mem():
    m = {k: int(v.split()[0]) for k, v in (l.split(':') for l in open('/proc/meminfo'))}; v = dict(l.split() for l in open('/proc/vmstat'))
    return {'avail_mib': m['MemAvailable'] // 1024, 'swap_used_mib': (m['SwapTotal'] - m['SwapFree']) // 1024, 'pswpin': int(v['pswpin']), 'pswpout': int(v['pswpout'])}
class Watch:
    """samples RAM, swap and the server's own memory twice a second while a server runs"""
    def __init__(w, srv): w.srv, w.rows, w.on = srv, [], True; w.t = threading.Thread(target=w.go, daemon=True); w.t.start()
    def go(w):
        while w.on:
            r = mem()
            try:
                st = open(f'/proc/{w.srv.p.pid}/status').read()
                for k in ('RssAnon', 'RssFile', 'VmSwap'): r[k] = int(re.search(rf'{k}:\s+(\d+)', st)[1]) // 1024
            except (OSError, TypeError): pass
            r['vram'] = int(gpu().split(',')[0]); w.rows.append(r); time.sleep(0.5)
    def end(w):
        w.on = False; w.t.join(); R = w.rows; f = lambda k, fn: fn([r[k] for r in R if k in r] or [0])
        return {'n': len(R), 'avail_min_mib': f('avail_mib', min), 'swap_first_mib': R[0]['swap_used_mib'], 'swap_max_mib': f('swap_used_mib', max), 'pswpin': R[-1]['pswpin'] - R[0]['pswpin'],
                'pswpout': R[-1]['pswpout'] - R[0]['pswpout'], 'rss_anon_max_mib': f('RssAnon', max), 'server_swap_max_mib': f('VmSwap', max), 'vram_max_mib': f('vram', max)}
def session(cond, tag, out):
    p = P['long']; q1, q2 = user(p['doc'], g['Q1']), user(p['doc'], g['Q2']); save = f'{out}/saves/{tag}'; os.makedirs(save, mode=0o700); L = f'{out}/logs/{tag}'
    R = {'tag': tag, 'cond': cond, 'begin': now(), 'gpu_before': gpu(), 'mem_before': mem()}; srv = w = None
    x = {'a': [], 'b': ['--cache-disk', save], 'c': ['--slot-save-path', save], 'd': ['--cache-ram', '0', '--cache-disk', save]}[cond]; V = cond != 'd'
    try:
        if shutil.disk_usage(B).free < 36 * 10**9: raise SystemExit('STOP: disk floor')
        if int(R['gpu_before'].split(',')[0]) > 300: raise SystemExit('STOP: GPU in use by something else')
        files = []
        if cond != 'a':
            srv = Srv(L + '.1.log', x, V); w = Watch(srv); R['cmd'] = srv.cmd; R['first'] = ask(srv, q1)
            if cond == 'c': t = time.monotonic(); R['save'] = req('POST', '/slots/0?action=save', {'filename': 'chat.bin'}, 900); R['save_client_s'] = round(time.monotonic() - t, 3)
            R['mem1'] = w.end(); w = None; R['stop'] = srv.stop(); srv = None; R['saved'] = listing(save); files = [f'{save}/{f}' for f in os.listdir(save)]
        R['cool'] = cool(cfg, M, files); srv = Srv(L + '.2.log', x, V); w = Watch(srv); R.setdefault('cmd', srv.cmd); R['start_s'] = srv.start_s; R['saved_in_ram_before'] = sum(map(resident, files))
        if cond == 'c': i = srv.io(); t = time.monotonic(); R['restore'] = req('POST', '/slots/0?action=restore', {'filename': 'chat.bin'}, 900); R['restore_client_s'] = round(time.monotonic() - t, 3); R['restore_read_bytes'] = srv.io() - i
        R['new_q'] = ask(srv, q2); R['wait_s'] = round(R['new_q']['ttft_s'] + R.get('restore_client_s', 0), 3); R['right'] = g['ANS']['q2'] in R['new_q']['text']
        R['mem2'] = w.end(); w = None; R['stop2'] = srv.stop(); srv = None; R['ok'] = True
    except Exception as e: R['ok'] = False; R['error'] = f'{type(e).__name__}: {e}'
    finally:
        if w: w.end()
        if srv: R['stop_after_fault'] = srv.stop()
        for f in os.listdir(save): os.unlink(f'{save}/{f}')      # only this run's own saved files
        os.rmdir(save)
    R['end'] = now(); return R
if sys.argv[1] == 'smoke':       # short prompt only: does it load and answer? unscored
    srv = Srv(f'{HERE}/smoke.log', []); w = Watch(srv); r = ask(srv, user(P['short']['doc'], g['Q1'])); print('start', srv.start_s, 'cache_n', r['cache_n'], 'prompt_n', r['prompt_n'], repr(r['text'][:60]), w.end(), srv.stop())
else:
    out = f'{HERE}/scored'; os.makedirs(out + '/logs'); faults = 0
    for cond, rep in [('a', 1), ('b', 1), ('c', 1), ('b', 2), ('c', 2), ('a', 2), ('c', 3), ('a', 3), ('b', 3), ('d', 1)]:
        for att in (1, 2):
            R = session(cond, f'{cond}-r{rep}-a{att}', out); R['rep'] = rep
            with open(out + '/results.jsonl', 'a') as f: f.write(json.dumps(R) + '\n')
            print(R['end'], R['tag'], *( [f"wait {R['wait_s']}s reused {R['new_q']['cache_n']} read {R['new_q']['prompt_n']} {'right' if R['right'] else 'WRONG'} saved {[f['bytes'] for f in R.get('saved', {}).get('files', [])]}", R['mem2']] if R['ok'] else [R['error']]), flush=True)
            if R['ok']: break
            faults += 1
        else: print('STOP: same session failed twice'); sys.exit(1)
        if faults >= 3: print('STOP: 3 faults'); sys.exit(1)
    print('ALL_DONE', flush=True)
