#!/usr/bin/env python3
"""analyze.py RESULTS.jsonl PROMPTS_DIR  -> markdown tables. Written and hashed before the scored runs."""
import json, os, statistics as st, sys
R = [r for r in map(json.loads, open(sys.argv[1])) if r['ok']]; bad = [r for r in map(json.loads, open(sys.argv[1])) if not r['ok']]
P = {f[:-5]: json.load(open(os.path.join(sys.argv[2], f))) for f in os.listdir(sys.argv[2]) if f.endswith('.json')}
cells = {}
for r in R: cells.setdefault((r['model'], r['case'], r['cond']), []).append(r)
order = ['N', 'S', 'D', 'Dlow', 'W']; key = lambda k: (k[0], k[1], order.index(k[2]))
def rng(v, d=2): return f'{st.median(v):.{d}f} ({min(v):.{d}f}..{max(v):.{d}f})'
def verdict(ps): return 'WORKS' if min(ps) >= .9 else 'FAILS' if min(ps) < .05 else 'PARTIAL'
print(f'{len(R)} sessions ok, {len(bad)} faults', *(f"\n- fault {b['tag']}: {b['error']}" for b in bad))
print('\n## Reuse: tokens reused / tokens the two prompts share\n\n| Model | Prompt | Condition | New question: reused of shared | | Same prompt: reused of all | | Right answers |\n|---|---|---|---|---|---|---|---|')
for k in sorted(cells, key=key):
    rs = cells[k]; p = P[k[0]][k[1]]; a = [r['new_q']['cache_n'] for r in rs]; pa = [x / p['shared'] for x in a]
    row = f"{sorted(set(a))} of {p['shared']} ({min(pa):.1%}) | {'baseline' if k[2] == 'N' else verdict(pa)}"
    if 'same_q' in rs[0]:
        n = p['n_q2'] if k[2] == 'W' else p['n_q1']; b = [r['same_q']['cache_n'] for r in rs]; pb = [x / n for x in b]
        row += f" | {sorted(set(b))} of {n} ({min(pb):.1%}) | {verdict(pb)}"
    else: row += ' | - | -'
    ok = [r[q]['right'] for r in rs for q in ('first', 'new_q', 'same_q') if q in r]
    print(f"| {k[0]} | {k[1]} | {k[2]} (n={len(rs)}) | {row} | {sum(ok)}/{len(ok)} |")
print('\n## Long prompt, new question: time to first word (s), median (range)\n\n| Model | Condition | First word | With restore call | % of N (with restore) | Ranges apart from N | Start to ready | Read from SSD vs file (MB) | Saved file in RAM before |\n|---|---|---|---|---|---|---|---|---|')
for m in sorted({k[0] for k in cells}):
    N = [r['new_q']['ttft_s'] for r in cells.get((m, 'long', 'N'), [])]
    for c in ('N', 'S', 'D', 'W'):
        rs = cells.get((m, 'long', c), [])
        if not rs: continue
        t = [r['new_q']['ttft_s'] for r in rs]; tot = [r['new_q']['ttft_s'] + r.get('restore_client_s', 0) for r in rs]; ex = ['-', '-']
        if c in 'SD':
            fb = [sum(f['bytes'] for f in r['saved']['files']) for r in rs]; rb = [r['restore_read_bytes'] if c == 'S' else r['new_q']['read_bytes'] for r in rs]; ram = [r['saved_in_ram_before_restore'] for r in rs]
            ex = [f'{min(rb)/1e6:.0f}..{max(rb)/1e6:.0f} vs {max(fb)/1e6:.0f}', f'{max(ram)/1e6:.1f} MB: ' + ('SSD' if all(x < .01 * f and y >= .99 * f for x, y, f in zip(ram, rb, fb)) else 'FILE MAY HAVE BEEN IN RAM')]
        pct = f'{st.median(tot)/st.median(N):.1%}' if N else '-'
        print(f"| {m} | {c} | {rng(t,3)} | {rng(tot,3)} | {pct} | {'-' if c == 'N' or not N else 'yes' if max(tot) < min(N) else 'no'} | {rng([r['start_s'] for r in rs])} | {ex[0]} | {ex[1]} |")
print('\n## Saving\n\n| Model | Prompt | Condition | File (MB) | Save call or stop (s) | Restore call (s) | Modes (dir, files) | Erase call leaves the file |\n|---|---|---|---|---|---|---|---|')
for k in sorted(cells, key=key):
    if k[2] in ('N', 'W'): continue
    rs = cells[k]; sv = [r['save_client_s'] if k[2] == 'S' else r['stop']['stop_s'] for r in rs]
    print(f"| {k[0]} | {k[1]} | {k[2]} | {sorted({round(sum(f['bytes'] for f in r['saved']['files'])/1e6) for r in rs})} | {rng(sv)} | {rng([r['restore_client_s'] for r in rs]) if k[2] == 'S' else '-'} | {sorted({(r['saved']['dir_mode'], *sorted({f['mode'] for f in r['saved']['files']})) for r in rs})} | {sorted({r.get('file_exists_after_erase', '-') for r in rs}, key=str)} |")
print('\n## Do the answers match? Distinct texts for the new question, and whether each equals a W text\n')
for m, c in sorted({k[:2] for k in cells}):
    W = {r['new_q']['text'] for r in cells.get((m, c, 'W'), [])}
    print(f'- {m} {c}: W has {len(W)} distinct text(s);', '; '.join(f"{x} {sum(r['new_q']['text'] in W for r in cells[(m, c, x)])}/{len(cells[(m, c, x)])} match" for x in order if x != 'W' and (m, c, x) in cells))
print('\n## Same prompt: does the answer equal the first answer of its own session?\n')
for k in sorted(cells, key=key):
    if k[2] in ('S', 'D', 'Dlow'): print(f"- {' '.join(k)}: {sum(r['same_q']['text'] == r['first']['text'] for r in cells[k])}/{len(cells[k])}")
