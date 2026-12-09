import json,glob,os,hashlib,datetime,sys
sys.path.insert(0,os.path.expanduser('~/video-2026-12/harness'))
import av,numpy as np
B=os.path.expanduser('~/video-2026-12')
for f in sorted(glob.glob(B+'/runs/scored-rushuna-2026-12-07/V3*/result.json')):
    cell=f.split('/')[-2]
    r=json.load(open(f))
    for x in r['runs']:
        if x.get('clips'): continue
        p=f"{B}/ComfyUI/output/video/{cell}/{x['label']}_s{x['seed']}_00001_.mp4"
        print(cell,x['label'],x['seconds'],'err',bool(x['error']),end=' ')
        if not os.path.exists(p): print('NOT ON DISK');continue
        with av.open(p) as c:
            fr=[q.to_ndarray(format='rgb24').astype(np.float32) for q in c.decode(video=0)]
            au=len(c.streams.audio)
        mp=[round(float(z.mean()),1) for z in (fr[0],fr[len(fr)//2],fr[-1])]
        print('mtime-wall_done',round(os.path.getmtime(p)-x['wall_done'],3),'mtime-post',round(os.path.getmtime(p)-x['wall_post'],1),len(fr),fr[0].shape,'audio',au,mp,'mad',round(float(abs(fr[0]-fr[-1]).mean()),1),hashlib.sha256(open(p,'rb').read()).hexdigest()[:12],os.path.getsize(p))
# gaps for runs that did record
for cell in ['V3-Q4-L','V3-Q4-L-rerun','V3-Q4-L-RV-rv4-rerun']:
    r=json.load(open(f"{B}/runs/scored-rushuna-2026-12-07/{cell}/result.json"))
    for x in r['runs']:
        p=f"{B}/ComfyUI/output/video/{cell}/{x['label']}_s{x['seed']}_00001_.mp4"
        if os.path.exists(p): print('gap',cell,x['label'],x['seconds'],round(os.path.getmtime(p)-x['wall_post']-x['seconds'],3),'recorded',bool(x.get('clips')))
    a,b=r['vmstat_scored_start'],r['vmstat_scored_end']; print('swapin MiB',(b['pswpin']-a['pswpin'])*4/1024,'out',(b['pswpout']-a['pswpout'])*4/1024)
