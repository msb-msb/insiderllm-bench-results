#!/usr/bin/env python3
"""tensor_hashes.py: sha256 of every tensor's data in a GGUF file, for lineage (which tensors differ between two files).

Reads the header and the tensor data sequentially. Never loads the model. Tensor byte ranges are taken from the
sorted data offsets (each tensor runs to the next one's offset; the last runs to the end of the file), so alignment
padding is included in each hash. Two files with the same layout compare tensor for tensor.

Usage:
  tensor_hashes.py FILE.gguf [--out OUT.json]        write {name: {type, shape, offset, bytes, sha256}}
  tensor_hashes.py --diff A.json B.json               list tensors that differ, are missing, or change type/shape
Lock: docs/candidates/qwen4-uncensored-3090-2026-12.md (G11 lineage step).
"""
import hashlib, json, os, struct, sys

# GGUF value types: 0 u8, 1 i8, 2 u16, 3 i16, 4 u32, 5 i32, 6 f32, 7 bool, 8 string, 9 array, 10 u64, 11 i64, 12 f64
FIXED = {0: 1, 1: 1, 2: 2, 3: 2, 4: 4, 5: 4, 6: 4, 7: 1, 10: 8, 11: 8, 12: 8}


def rd(f, fmt):
    n = struct.calcsize(fmt)
    b = f.read(n)
    if len(b) != n:
        raise EOFError("truncated header")
    return struct.unpack("<" + fmt, b)[0]


def rstr(f):
    n = rd(f, "Q")
    if n > 64 * 1024 * 1024:
        raise ValueError("absurd string length")
    return f.read(n).decode("utf-8", "replace")


def skip_val(f, t):
    if t in FIXED:
        f.seek(FIXED[t], 1)
    elif t == 8:
        f.seek(rd(f, "Q"), 1)
    elif t == 9:
        et = rd(f, "I"); n = rd(f, "Q")
        if et in FIXED:
            f.seek(FIXED[et] * n, 1)
        else:
            for _ in range(n):
                skip_val(f, et)
    else:
        raise ValueError(f"unknown value type {t}")


def read_val(f, t):
    if t == 4: return rd(f, "I")
    if t == 5: return rd(f, "i")
    if t == 10: return rd(f, "Q")
    if t == 8: return rstr(f)
    skip_val(f, t); return None


def tensor_hashes(path):
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        if f.read(4) != b"GGUF":
            raise ValueError("not a GGUF file")
        ver = rd(f, "I"); nt = rd(f, "Q"); nkv = rd(f, "Q")
        align = 32
        for _ in range(nkv):
            k = rstr(f); t = rd(f, "I")
            if k == "general.alignment":
                align = read_val(f, t) or 32
            else:
                skip_val(f, t)
        tensors = []
        for _ in range(nt):
            name = rstr(f); nd = rd(f, "I")
            shape = [rd(f, "Q") for _ in range(nd)]
            ttype = rd(f, "I"); off = rd(f, "Q")
            tensors.append([name, ttype, shape, off])
        data_start = (f.tell() + align - 1) // align * align
        tensors.sort(key=lambda x: x[3])
        out = {}
        for i, (name, ttype, shape, off) in enumerate(tensors):
            end = tensors[i + 1][3] if i + 1 < len(tensors) else size - data_start
            f.seek(data_start + off)
            h = hashlib.sha256(); left = end - off
            while left > 0:
                b = f.read(min(left, 16 << 20))
                if not b:
                    raise EOFError(f"data ends inside {name}")
                h.update(b); left -= len(b)
            out[name] = {"type": ttype, "shape": shape, "offset": off, "bytes": end - off, "sha256": h.hexdigest()}
    return {"file": os.path.basename(path), "gguf_version": ver, "file_bytes": size, "n_tensors": nt, "tensors": out}


def diff(a, b):
    A, B = a["tensors"], b["tensors"]
    same = [n for n in A if n in B and A[n]["sha256"] == B[n]["sha256"]]
    changed = [n for n in A if n in B and A[n]["sha256"] != B[n]["sha256"]]
    only_a = [n for n in A if n not in B]; only_b = [n for n in B if n not in A]
    retyped = [n for n in changed if A[n]["type"] != B[n]["type"] or A[n]["shape"] != B[n]["shape"]]
    return {"a": a["file"], "b": b["file"], "identical": len(same), "differ": len(changed), "retyped_or_reshaped": len(retyped),
            "only_in_a": only_a, "only_in_b": only_b, "differing_tensors": changed,
            "differing_bytes": sum(B[n]["bytes"] for n in changed)}


if __name__ == "__main__":
    if sys.argv[1] == "--diff":
        print(json.dumps(diff(json.load(open(sys.argv[2])), json.load(open(sys.argv[3]))), indent=1))
    else:
        r = tensor_hashes(sys.argv[1])
        if "--out" in sys.argv:
            json.dump(r, open(sys.argv[sys.argv.index("--out") + 1], "w"), indent=1)
        print(f'{r["file"]}: {r["n_tensors"]} tensors, {r["file_bytes"]} bytes')
