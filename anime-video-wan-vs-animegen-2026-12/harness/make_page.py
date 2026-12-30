"""One self-contained page from the blind clips: python make_page.py BLIND_DIR OUT.html (run in harness/; knows nothing about the key)"""
import base64, html, json, os, sys
d, out = sys.argv[1:3]; here = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(here, "scenes.json")))["scenes"]
b = lambda p: base64.b64encode(open(p, "rb").read()).decode()
names = {"1-keeper": "Lighthouse keeper", "2-cook": "Noodle cook", "3-courier": "Courier in the rain", "4-platform": "Goodbye on the platform", "5-gardener": "Gardener and cat", "6-train": "Train on the viaduct"}
sec = ""
for n, s in enumerate(S, 1):
    vids = "".join(f'<figure><figcaption>{x}</figcaption><video muted loop playsinline preload="auto" src="data:video/mp4;base64,{b(os.path.join(d, s["id"] + "-" + x + ".mp4"))}"></video></figure>' for x in "AB")
    opts = "".join(f'<label><input type="radio" name="p{n}" value="{v}"><span>{t}</span></label>' for v, t in (("A", "A"), ("tie", "No real difference"), ("B", "B")))
    sec += f'''<section id="s{n}"><h2>{n}. {names[s["id"]]}</h2><p class="ask">Asked for: {html.escape(s["motion"])}</p>
<div class="pair">{vids}</div><div class="ctl"><button data-a="play">Pause</button><button data-a="restart">Start again</button><button data-a="slow">Half speed</button></div>
<fieldset><legend>Which clip would you keep?</legend>{opts}</fieldset></section>'''
open(out, "w").write('''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>Anime clips: pick A or B</title><style>
:root{--bg:#f6f5f1;--ink:#1d2329;--dim:#5b646d;--line:#d5d3ca;--card:#fff;--pick:#0b5d57;--on:#fff}
@media(prefers-color-scheme:dark){:root{--bg:#14181b;--ink:#e9e7e1;--dim:#a0a8af;--line:#343b41;--card:#1d2226;--pick:#6cc5bb;--on:#10201e}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.5 system-ui,sans-serif}
main{max-width:1500px;margin:auto;padding:24px 16px 120px}h1{font-size:1.7rem;margin:0 0 .3em}h2{font-size:1.2rem;margin:0}
header p,.ask{color:var(--dim);max-width:70ch;margin:.2em 0 .8em}section{border-top:1px solid var(--line);padding:22px 0}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:10px}figure{margin:0}figcaption{font-weight:700;font-size:1.2rem}
video{width:100%;display:block;background:#000;aspect-ratio:832/480}
.ctl{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}button{font:inherit;padding:8px 14px;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:6px;cursor:pointer}
fieldset{border:0;padding:0;margin:8px 0 0;display:flex;flex-wrap:wrap;gap:8px;align-items:center}legend{font-weight:600;padding:0 0 6px}
label{cursor:pointer}input[type=radio]{position:absolute;opacity:0}label span{display:block;padding:10px 26px;border:2px solid var(--line);border-radius:6px;background:var(--card)}
input:checked+span{background:var(--pick);border-color:var(--pick);color:var(--on)}input:focus-visible+span,button:focus-visible{outline:3px solid var(--pick);outline-offset:2px}
#bar{position:fixed;bottom:0;left:0;right:0;background:var(--card);border-top:1px solid var(--line);padding:10px 16px;display:flex;gap:12px;align-items:center;flex-wrap:wrap}#out{font-family:ui-monospace,monospace;user-select:all}
@media(max-width:640px){.pair{grid-template-columns:1fr}}</style></head><body><main>
<header><h1>Anime clips: pick A or B</h1><p>Six stills, each animated by two models from the same picture, prompt and seed. Which model is A changes from pair to pair. Pick the clip you would keep, then send the line at the bottom back to Claude.</p></header>
''' + sec + '''</main><div id="bar"><span>Your picks:</span><span id="out"></span><button id="copy">Copy</button></div><script>
const K="anime-ab-2026-12-30";let P={};try{P=JSON.parse(localStorage[K]||"{}")}catch(e){}
const show=()=>{let t=[];for(let i=1;i<7;i++)t.push(i+":"+(P[i]||"-"));out.textContent=t.join("  ")};const out=document.getElementById("out");
document.querySelectorAll("section").forEach((s,k)=>{const n=k+1,v=[...s.querySelectorAll("video")],b=s.querySelector("[data-a=play]");let want=true;
const sync=()=>{v[1].currentTime=v[0].currentTime},play=()=>{v.forEach(x=>x.play().catch(()=>{}));b.textContent="Pause"},stop=()=>{v.forEach(x=>x.pause());b.textContent="Play"};
v[0].addEventListener("seeked",()=>{if(Math.abs(v[0].currentTime-v[1].currentTime)>.12)sync()});
new IntersectionObserver(e=>e[0].isIntersecting?want&&play():v.forEach(x=>x.pause()),{threshold:.3}).observe(s);
s.addEventListener("click",e=>{const a=e.target.dataset.a;if(a=="play"){want=v[0].paused;want?play():stop()}
if(a=="restart"){v.forEach(x=>x.currentTime=0);want=true;play()}
if(a=="slow"){const r=v[0].playbackRate==1?.5:1;v.forEach(x=>x.playbackRate=r);e.target.textContent=r==1?"Half speed":"Normal speed"}});
s.querySelectorAll("input").forEach(r=>{r.checked=P[n]==r.value;r.addEventListener("change",()=>{P[n]=r.value;try{localStorage[K]=JSON.stringify(P)}catch(e){}show()})})});
show();document.getElementById("copy").onclick=async e=>{try{await navigator.clipboard.writeText(out.textContent);e.target.textContent="Copied"}catch(_){getSelection().selectAllChildren(out);e.target.textContent="Selected: press Ctrl+C"}};
</script></body></html>''')
print(out, round(os.path.getsize(out) / 1e6, 1), "MB")
