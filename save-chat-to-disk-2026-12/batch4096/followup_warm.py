#!/usr/bin/env python3
"""Addition A1: the same a, b, c, but the server is restarted straight away, so whatever part of the model file Linux kept in RAM stays there.
Only the saved file is pushed out of RAM. Every arm, a included, has a first session. Uses followup.py's session code."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(f'{HERE}/followup.py').read(); head, _ = src.split("if sys.argv[1] == 'smoke':")
head = head.replace("if cond != 'a':", "if True:"); exec(compile(head, 'followup.py', 'exec'))
def cool(cfg, m, files):
    t = time.monotonic(); os.sync()
    for f in files:
        fd = os.open(f, os.O_RDONLY); os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED); os.close(fd)
    S = shards(cfg, m); return {'warm': True, 'saved_in_ram_final': sum(map(resident, files)), 'model_in_ram_final': sum(map(resident, S)), 'model_bytes': sum(os.path.getsize(os.path.expanduser(s)) for s in S), 'cool_s': round(time.monotonic() - t, 1)}
out = f'{HERE}/warm'; os.makedirs(out + '/logs')
for cond, rep in [('a', 1), ('b', 1), ('c', 1), ('b', 2), ('c', 2), ('a', 2), ('c', 3), ('a', 3), ('b', 3)]:
    R = session(cond, f'{cond}-w{rep}', out); R['rep'] = rep
    with open(out + '/results.jsonl', 'a') as f: f.write(json.dumps(R) + '\n')
    print(R['tag'], *([R['wait_s'], 'reused', R['new_q']['cache_n'], 'read', R['new_q']['prompt_n'], 'right' if R['right'] else 'WRONG', R['cool'], R['mem2']] if R['ok'] else ['FAULT', R['error']]), flush=True)
    if not R['ok']: sys.exit('STOP')
print('ALL_DONE', flush=True)
