#!/usr/bin/env python3
"""cubie-a7a-llm-2026-12 G6 void check for one cell. usage: check_cell.py OUTDIR TAG [--no-thermal]
Prints one JSON line: rates per test, spread, throttle and swap/paging as reported signals (L0-1, L0-5), verdict.
Void only on: spread > 5%, missing output, nonzero exit, or a sampler/cap event (skin stop at 48 C, time-cap kill)."""
import csv, json, sys, os
out, tag = sys.argv[1], sys.argv[2]; thermal = '--no-thermal' not in sys.argv
res = {'tag': tag, 'tests': [], 'void': []}
try:
    for l in open(os.path.join(out, tag + '.jsonl')):
        d = json.loads(l)
        sp = d['stddev_ts'] / d['avg_ts'] if d['avg_ts'] else None
        res['tests'].append({'n_prompt': d['n_prompt'], 'n_gen': d['n_gen'], 'n_depth': d.get('n_depth', 0),
                             'avg_ts': d['avg_ts'], 'stddev_ts': d['stddev_ts'], 'spread': sp})
        if sp is not None and sp > 0.05: res['void'].append(f"spread {sp:.3f} p{d['n_prompt']}n{d['n_gen']}d{d.get('n_depth',0)}")
except FileNotFoundError: res['void'].append('no jsonl')
if not res['tests']: res['void'].append('no tests')
r = list(csv.DictReader(open(os.path.join(out, tag + '.csv'))))
if r:
    dl = lambda k: int(r[-1][k]) - int(r[0][k])
    res.update({'pswpin': dl('pswpin'), 'pswpout': dl('pswpout'), 'pgmajfault': dl('pgmajfault'),
                'blk_MB_read': round(dl('blk_sectors_read') * 512 / 1e6, 1)})
    for k in ('VmRSS_kB', 'VmHWM_kB', 'RssAnon_kB', 'RssFile_kB'):
        res['peak_' + k] = max(int(x[k] or 0) for x in r)
    zt = [k for k in r[0] if k.endswith('_thermal_zone') or k.endswith('_zone')]
    res['peak_temp'] = {k: max(int(x[k]) for x in r) / 1000 for k in zt}
    # Throttling is reported, not a void (amendment L0-5, Mark 2026-12-22): % of samples with each policy's
    # scaling_max_freq below its hardware max, lowest cap, cooling-device nonzero %, and a 60 C passive-trip flag.
    hw = {'policy0': 1794000, 'policy6': 2002000}
    res['throttle'] = {}
    for pol, mx in hw.items():
        k = 'maxfreq_' + pol
        if k in r[0]:
            caps = [int(x[k]) for x in r]
            res['throttle'][pol] = {'pct_capped': round(100 * sum(c < mx for c in caps) / len(caps), 1), 'lowest_cap': min(caps)}
    for k in [k for k in r[0] if k.startswith('cd_cpufreq') or k.startswith('cd_idle')]:
        res['throttle'][k] = round(100 * sum(int(x[k]) > 0 for x in r) / len(r), 1)
    res['passive_trip_60C'] = [z for z in ('cpul_thermal_zone', 'cpub_thermal_zone') if z in r[0] and any(int(x[z]) >= 60000 for x in r)]
if os.path.exists(os.path.join(out, tag + '.csv.events')):
    res['void'].append('events: ' + open(os.path.join(out, tag + '.csv.events')).read().strip())
st = open(os.path.join(out, tag + '.state')).read()
if 'exit 0' not in st: res['void'].append('nonzero exit')
cf = os.path.join(out, tag + '.cooldown')
if os.path.exists(cf): res['cooldown'] = open(cf).read().strip()
res['verdict'] = 'void' if res['void'] else 'ok'
print(json.dumps(res))
