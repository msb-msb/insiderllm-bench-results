# GPU used prices, NVIDIA CMP 170HX: eBay US sold listings, 2026-12-01

A price record, not a benchmark. It refreshes `cmp-170hx-8gb` in the store (`mycoSwarm/data/gpu-reference.json`
1.18.4, mirrored to `insiderllm-hugo/data/gpus.json`) and, for context only, records the 10 GB card the store
excludes. **Data only:** no content page quotes this card. Previous record: `gpu-prices-2026-11-16-cmp170hx.md`.

## Method

| | |
|---|---|
| Source | eBay US, SOLD + completed, query `CMP 170HX`, category Graphics/Video Cards, no condition facet. Pulled by Mark; eBay's page says "last updated Dec-1 14:13" |
| Coverage | **Page 1 of 3** (120 per page). Page 1 reaches back to 10-31 and reproduces the 11-16 record's counts (below), so the November set is believed complete, not proven |
| Variant | **By title.** 8 GB, a 64 GB unlock claim, or PCI ID 10DE:20C2 = the 8 GB SK Hynix card. 10 GB or a 40 GB unlock = the 10 GB Samsung card. One title reads "10gb" while its item specific says 8 GB: counted as 10 GB |
| Kept | Pre-Owned single cards, any country, unlocked or not, PCIe-modded or not |
| Excluded | One damaged parts-only sale ($3,137.91), a 20-card lot ($200,000), a 2-card lot ($6,100), two Open Box sales ($6,580.88, $3,500), and one card "flashed to A100 80GB/110SM" ($10,999, a different product). Accessories (fan shrouds, blower kits, housings) are not cards |
| Basis | Sold price **excluding shipping** (shipping is in the CSV) |
| Statistic | Median and quartiles (Python `statistics.quantiles`, inclusive method) |
| Listing table | `gpu-prices-2026-12-01-cmp170hx.csv`: one row per sale, kept or excluded with the reason. The raw page is not saved (it carries account and location details) |

**Caveat: best offer.** For "Best offer accepted" sales eBay shows the struck-through asking price. 14 of the 74
kept 8 GB sales are best-offer; leaving them out moves the November median from $4,111 to $4,384 (n=60).

## 8 GB SK Hynix (tracked)

| Window | Days | n | P25 | Median | P75 | US-located only (n, median) |
|---|---:|---:|---:|---:|---:|---|
| **2026-11-01..11-30** | 30 | **74** | $3,322 | **$4,111** | $4,969 | 60, $4,000 |
| 2026-11-01..11-08 | 8 | 11 | $2,913 | $3,000 | $3,250 | 9, $3,000 |
| 2026-11-09..11-16 | 8 | 48 | $3,567 | $4,000 | $4,550 | 39, $4,000 |
| **2026-11-17..11-30** | **14** | **14** | $4,849 | **$5,000** | $5,256 | 11, $5,000 |

- **Cross-check against the 11-16 record:** 11-09..11-16 re-counts as $4,000 on n=48 (recorded $4,000, n=47);
  11-01..11-08 as $3,000 on n=11 (recorded $3,118, n=10). The old record's shipping basis wasn't recorded, which
  may explain the small difference.
- **Volume fell as the price rose:** 48 sales in the week of 11-09, then 9 (11-17..11-24) and 6 (11-25..12-01).
- **Titles that say "NOT UNLOCKED"** (7 sales) had a $4,500 median, so the price isn't only paying for a done unlock.

## 10 GB Samsung (excluded from the store; context)

| Window | n | P25 | Median | P75 |
|---|---:|---:|---:|---:|
| 2026-11-01..11-30 | 16 | $2,500 | $2,749 | $3,418 |

Roughly $2,750 for about 40 GB unlocked (as reported, unmeasured): about $69/GB, against about $64/GB for the 8 GB
card at $4,111 for 64 GB.

## Watch

`price_watch`: buy below **$2,000** on a 14-day median. The new latest window (11-17..11-30, 14 days) reads
**$5,000**, so there's no signal, and the market went the other way: about $78/GB unlocked, above a used RTX 3090's
$66/GB ($1,580 / 24 GB, store 1.13.0).

## How it's stored (store 1.18.4)

- `used_price_usd` = `{low: 3322, mid: 4111, high: 4969}` from the 74 November sales, status **`verified`** now that
  quartiles exist. Mid is the 30-day median; the latest window is in `used_price_history`.
- `used_price_history` gains `2026-11-17..2026-11-30` ($5,000, n=14, P25/P75). The two November entries from the
  11-16 record keep their recorded values, with this pull's re-counts beside them.
