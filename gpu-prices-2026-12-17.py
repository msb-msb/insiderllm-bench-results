#!/usr/bin/env python3
"""Seven eBay sold pulls saved by Mark 2026-12-17 (HTML, kept local in docs/ebay_sold/2026-12-17/, not committed:
the pages carry account details). Writes gpu-prices-2026-12-17.csv (every sale, kept or dropped, with the reason) and
prints the bands. Rules: card by TITLE; located in the US; Pre-Owned (Open Box / refurbished / new reported apart);
drops parts, stated faults, lots, accessories, wrong card or memory, SXM modules and SXM-to-PCIe conversions.
Window: the dense run of days each page covers; a sale before a gap of more than 3 days on a capped page is dropped.
M40 and the two A100 pages are complete result sets, so all 90 days (from 09-18) count."""
import csv, html, re, statistics as st
from datetime import datetime, date, timedelta
from pathlib import Path
H = Path(__file__).resolve().parent; D = H.parent / "ebay_sold/2026-12-17"
F = {"m40": "Tesla M40 24GB", "p40": "Tesla P40 24GB", "p100": "Tesla P100 16GB", "v100-16": "Tesla V100 16GB",
     "v100-32": "Tesla V100 32GB", "a100-40": "A100 40GB Pcie", "a100-80": "A100 80GB Pcie"}
COMPLETE = {"m40", "a100-40", "a100-80"}

def tx(x):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<!--.*?-->", "", x)))).strip()

def load(k):
    s = (D / f"{F[k]} in Graphics_Video Cards for sale _ eBay.html").read_text(errors="replace")
    for m in re.finditer(r'(?s)<li class="su-item-card.*?(?=<li class="su-item-card|</ul>)', s):
        b = m[0]; sold = re.search(r"Sold\s+([A-Z][a-z]{2} \d{1,2}, \d{4})", b)
        if not sold: continue
        subs = [tx(x) for x in re.findall(r'(?s)su-item-card__subtitle">(.*?)</div>', b)]
        pr = tx(re.search(r'(?s)su-item-card__price-container">(.*?)</div>', b)[1])
        a = tx(b.split("su-card-container__attributes", 1)[1].split("su-card-container__footer")[0].split(">", 1)[1])
        q = re.search(r"\$([\d,]+\.\d\d)\s*(?:delivery|shipping)", a)
        ship = 0.0 if re.search(r"Free (delivery|shipping)", a) else float(q[1].replace(",", "")) if q else None
        loc = re.search(r"Located in (United States|[A-Z][a-z]+(?: [A-Z][a-z]+)?)", a)
        yield dict(id=re.search(r'data-listingid="(\d+)"', b)[1], sold=datetime.strptime(sold[1], "%b %d, %Y").date(),
                   price=float(re.search(r"\$([\d,]+\.\d\d)", pr)[1].replace(",", "")), shipping=ship, condition=subs[-1],
                   model=subs[0] if len(subs) > 1 else "", location=loc[1] if loc else "", best_offer="Best offer accepted" in a,
                   title=tx(re.search(r'(?s)role="heading" aria-level="3">(.*?)</span>\s*</a>', b)[1]), page=k)

def card(t):
    """(card, None) or (None, reason) from the title."""
    if re.search(r"170HX|CMP", t): return None, "modified or plain CMP mining card"
    if re.search(r"A800|21004", t): return None, "different card (A800 / A100X)"
    if re.search(r"housing|shroud mounting|cooling shroud|adapter board|adapter kit|fan kit|water.?cool|vapor chamber|^heatsink|heatsink cooling module|PLX87|SXM2 To PCI|SXM4 To PCI|2-card|SXM2 NVLink (PCI-E )?Adapter|triple fan mod", t, re.I):
        return None, "accessory, adapter or water-cooling kit"
    if re.search(r"S[XM][MX] ?[234]", t, re.I): return None, "SXM module or SXM-to-PCIe conversion"
    if re.search(r"^\s*\d+ ?x\b|\b\d+ ?pcs?\b(?<!\b1PC)|\blot\b|P100[’']s", t, re.I): return None, "lot"
    if re.search(r"\bA100\b|900-21001|699-21001", t):
        g = "a100-80" if re.search(r"80 ?GB", t) else "a100-40" if re.search(r"40 ?GB", t, re.I) else None
        return (g, None) if g else (None, "A100, memory not stated")
    if re.search(r"V100", t):
        if re.search(r"32 ?GB", t): return "v100-32", None
        return ("v100-16", None) if re.search(r"16 ?GB?", t, re.I) else (None, "V100, memory not stated")
    if re.search(r"P100", t):
        if re.search(r"12 ?GB", t): return None, "12 GB P100"
        return ("p100", None) if re.search(r"16 ?GB", t, re.I) else (None, "P100, memory not stated")
    if re.search(r"P40", t): return "p40", None
    if re.search(r"M40", t, re.I): return (None, "12 GB M40") if re.search(r"12 ?GB", t) else ("m40", None)
    return None, "other card"

FAULT = re.compile(r"for parts|parts/repair|not working|\bbad\b|failed|(?<!0 )ECC errors?|DBE ECC|no detect|as[- ]is", re.I)
rows, seen = [], set()
for k in F:
    for r in load(k):
        if r["id"] in seen: continue
        seen.add(r["id"]); r["card"], why = card(r["title"])
        if not why and r["location"] != "United States": why = "not located in the US"
        if not why and (r["condition"] == "Parts Only" or FAULT.search(r["title"])): why = "parts, or stated memory fault"
        r["drop"] = why; rows.append(r)

def start(c):
    if c in COMPLETE: return date(2026, 9, 18)
    ds = sorted({r["sold"] for r in rows if r["page"] == c}, reverse=True); s = ds[0]
    for d in ds[1:]:
        if (s - d).days > 3: break
        s = d
    return s
R5 = lambda x: int(x / 5 + .5) * 5
def band(v):
    v = sorted(v); q = st.quantiles(v, n=4, method="inclusive") if len(v) > 1 else v * 3
    return f"n={len(v):<3} p25/med/p75 {R5(q[0]):,}/{R5(q[1]):,}/{R5(q[2]):,}  range {min(v):,.0f}-{max(v):,.0f}"
for c in F:
    w = start(c)
    for r in rows:
        if r["card"] == c and not r["drop"] and r["sold"] < w: r["drop"] = "outside the page's window"
    ok = [r for r in rows if r["card"] == c and not r["drop"]]
    u = [r for r in ok if r["condition"] == "Pre-Owned"]
    for r in ok:
        if r not in u: r["drop"] = "condition: " + r["condition"]
    print(f"\n{c}  window {w}..{max(r['sold'] for r in ok)}")
    print("  sold price     ", band([r["price"] for r in u])); print("  with shipping  ", band([r["price"] + (r["shipping"] or 0) for r in u]), " no shipping shown:", sum(r["shipping"] is None for r in u))
    print("  all conditions ", band([r["price"] for r in ok])); nb = [r["price"] for r in u if not r["best_offer"]]
    print("  no best-offer  ", band(nb)); l14 = [r["price"] for r in u if r["sold"] >= date(2026, 12, 3)]
    if l14: print("  since 12-03    ", band(l14))
with open(H / "gpu-prices-2026-12-17.csv", "w", newline="") as f:
    w = csv.writer(f); cols = "card page sold price shipping condition location best_offer title drop id".split(); w.writerow(cols)
    for r in sorted(rows, key=lambda r: (r["drop"] is not None, r["card"] or "~", r["sold"])): w.writerow([r[c] if r[c] is not None else "" for c in cols])
