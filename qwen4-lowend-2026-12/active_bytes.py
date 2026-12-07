import struct, sys, os, re
def rd(f, fmt): return struct.unpack("<"+fmt, f.read(struct.calcsize("<"+fmt)))
def rstr(f): (n,) = rd(f,"Q"); return f.read(n).decode("utf-8","replace")
SZ = {0:1,1:1,2:2,3:2,4:4,5:4,6:4,7:1,10:8,11:8,12:8}
def val(f, t):
    if t == 8: return rstr(f)
    if t == 9:
        (at,) = rd(f,"I"); (n,) = rd(f,"Q")
        if at == 8: [rstr(f) for _ in range(n)]; return None
        f.seek(SZ[at]*n, 1); return None
    return rd(f, {0:"B",1:"b",2:"H",3:"h",4:"I",5:"i",6:"f",7:"?",10:"Q",11:"q",12:"d"}[t])[0]
def tensors(path):
    with open(path,"rb") as f:
        assert f.read(4) == b"GGUF"; rd(f,"I"); (nt,) = rd(f,"Q"); (nkv,) = rd(f,"Q")
        kv = {}
        for _ in range(nkv):
            k = rstr(f); (t,) = rd(f,"I"); kv[k] = val(f, t)
        infos = []
        for _ in range(nt):
            name = rstr(f); (nd,) = rd(f,"I"); dims = rd(f,"Q"*nd); (tt,) = rd(f,"I"); (off,) = rd(f,"Q")
            infos.append([off, name, dims, tt])
        align = kv.get("general.alignment", 32); pos = f.tell(); data0 = (pos + align - 1)//align*align
    end = os.path.getsize(path); infos.sort()
    out = []
    for i, (off, name, dims, tt) in enumerate(infos):
        nxt = infos[i+1][0] if i+1 < len(infos) else end - data0
        out.append((name, dims, tt, nxt - off))
    return kv, out
label, *paths = sys.argv[1:]
kv = {}; T = []
for p in paths:
    k, t = tensors(p); kv.update({a:b for a,b in k.items() if b is not None}); T += t
arch = kv["general.architecture"]; ne = kv[f"{arch}.expert_count"]; nu = kv[f"{arch}.expert_used_count"]
nl = kv[f"{arch}.block_count"]; mtp = kv.get(f"{arch}.nextn_predict_layers", 0)
skip_blk = {nl - i - 1 for i in range(mtp)}
dense = routed = table = embd = mtpb = 0; types = {}
for name, dims, tt, sz in T:
    m = re.match(r"blk\.(\d+)\.", name)
    if m and int(m.group(1)) in skip_blk: mtpb += sz; continue
    if name.startswith("per_layer_token_embd"): table += sz; continue
    if name == "token_embd.weight": embd += sz; continue
    if "_exps" in name: routed += sz; types.setdefault("exps", set()).add(tt); continue
    dense += sz; types.setdefault("dense", set()).add(tt)
ra = routed * nu / ne
G = 1e9
print(f"{label}: arch {arch} experts {nu}/{ne} layers {nl} (mtp {mtp})  file-total {sum(t[3] for t in T)/G:.2f} GB")
print(f"   dense(read every token) {dense/G:.3f} GB | routed total {routed/G:.2f} GB -> active {ra/G:.3f} GB/token | token_embd {embd/G:.2f} (lookup) | table {table/G:.2f} (rows) | mtp layer {mtpb/G:.2f}")
print(f"   bytes/token CPU-only = {(dense+ra)/G:.3f} GB ; host part at -ncmoe all = {ra/G:.3f} GB ; resident need (dense+routed, excl table) = {(dense+routed+embd)/G:.2f} GB ; types dense {sorted(types.get('dense',[]))} exps {sorted(types.get('exps',[]))}")
TN={0:"F32",1:"F16",8:"Q8_0",12:"Q4_K",13:"Q5_K",14:"Q6_K",16:"IQ2_XXS",17:"IQ2_XS",19:"IQ1_S",23:"IQ4_XS",29:"IQ1_M",30:"BF16"}
agg={}
for name, dims, tt, sz in T:
    m = re.match(r"blk\.(\d+)\.", name)
    if (m and int(m.group(1)) in skip_blk) or name.startswith("per_layer_token_embd") or name=="token_embd.weight" or "_exps" in name: continue
    key=(TN.get(tt,tt), re.sub(r"blk\.\d+\.","blk.N.",name))
    agg[key]=agg.get(key,0)+sz
for (t,n),s in sorted(agg.items(), key=lambda x:-x[1])[:12]: print(f"   {t:6s} {s/G:6.3f} GB  {n}")
