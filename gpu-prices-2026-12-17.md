# Server GPU used prices: eBay US sold listings, 2026-12-17

Mark saved seven eBay sold-listing searches on 2026-12-17 (Sold Items + Completed Items, Graphics/Video Cards, no
condition or location filter): `tesla m40 24gb`, `tesla p40 24gb`, `tesla p100 16gb`, `tesla v100 16gb`,
`tesla v100 32gb`, `a100 40gb pcie`, `a100 80gb pcie`. The HTML pages stay local (`docs/ebay_sold/2026-12-17/`,
not committed: they carry the account greeting). This is a price record, not a benchmark.

Parser: `gpu-prices-2026-12-17.py`. Every sale it read, kept or dropped with the reason:
`gpu-prices-2026-12-17.csv` (650 sales after de-duplicating listings that appear on more than one page).

## Method

| | |
|---|---|
| Card | **By title**, as in the 11-06 / 11-23 / 11-24 records. The seller's model field is not used |
| Kept | Located in the United States, condition Pre-Owned, one PCIe card |
| Dropped | Other locations (128, mostly China); Open Box, refurbished and new (reported as "all conditions" below); parts-only and titles stating a fault or memory errors (DBE/ECC history, "ECC error", "not working", "failed", "as-is"); lots; accessories, adapter boards and water-cooling kits; SXM2/SXM3/SXM4 modules and SXM-to-PCIe conversions; 12GB P100 and M40; titles that don't state the memory; CMP 170HX mining cards (sold with an A100 vBIOS as "80GB"); the A800 and the A100X converged card |
| Window | The run of days the page covers densely (newest sale back to the first gap of more than 3 days); the M40 and both A100 pages hold their full result sets, so they use 2026-09-18..12-17 |
| Price | Sold price excluding shipping; with-shipping figures beside it. "Best offer accepted" sales kept at the price shown, with a sensitivity row |
| Statistic | p25 / median / p75, `statistics.quantiles(method='inclusive')`, rounded to $5 |

## Result

| Card | Window | n | p25 | median | p75 | range | with shipping (median) |
|---|---|---:|---:|---:|---:|---|---:|
| Tesla M40 24GB | 09-18..12-17 | 31 | $155 | $185 | $220 | $80-345 | $195 |
| Tesla P40 24GB | 11-17..12-17 | 39 | $275 | $305 | $325 | $220-475 | $320 |
| Tesla P100 16GB PCIe | 11-30..12-16 | 32 | $185 | $220 | $245 | $75-290 | $225 |
| Tesla V100 16GB PCIe | 12-08..12-15 | 7 | $305 | $390 | $390 | $225-454 | $390 |
| Tesla V100/V100S 32GB PCIe | 12-07..12-17 | 48 | $700 | $715 | $790 | $320-1,164 | $715 |
| A100 40GB PCIe | 09-18..12-16 | 16 | $4,215 | $5,080 | $5,525 | $3,450-6,995 | $5,090 |
| A100 80GB PCIe | 09-18..12-14 | 7 | $15,100 | $15,500 | $18,000 | $13,995-19,999 | $15,500 |

Sensitivity (full output of the parser):

```

m40  window 2026-09-18..2026-12-17
  sold price      n=31  p25/med/p75 155/185/220  range 80-345
  with shipping   n=31  p25/med/p75 175/195/220  range 98-345  no shipping shown: 0
  all conditions  n=34  p25/med/p75 155/185/225  range 80-345
  no best-offer   n=26  p25/med/p75 165/190/225  range 80-345
  since 12-03     n=8   p25/med/p75 170/185/295  range 125-345

p40  window 2026-11-17..2026-12-17
  sold price      n=39  p25/med/p75 275/305/325  range 220-475
  with shipping   n=39  p25/med/p75 285/320/350  range 220-488  no shipping shown: 0
  all conditions  n=45  p25/med/p75 280/315/350  range 220-475
  no best-offer   n=34  p25/med/p75 275/295/320  range 220-475
  since 12-03     n=22  p25/med/p75 280/315/330  range 220-475

p100  window 2026-11-30..2026-12-16
  sold price      n=32  p25/med/p75 185/220/245  range 75-290
  with shipping   n=32  p25/med/p75 190/225/250  range 75-304  no shipping shown: 0
  all conditions  n=32  p25/med/p75 185/220/245  range 75-290
  no best-offer   n=29  p25/med/p75 180/220/250  range 75-290
  since 12-03     n=26  p25/med/p75 190/230/250  range 75-290

v100-16  window 2026-12-08..2026-12-15
  sold price      n=7   p25/med/p75 305/390/390  range 225-454
  with shipping   n=7   p25/med/p75 305/390/390  range 237-454  no shipping shown: 0
  all conditions  n=9   p25/med/p75 360/390/405  range 225-454
  no best-offer   n=4   p25/med/p75 240/305/385  range 225-454
  since 12-03     n=7   p25/med/p75 305/390/390  range 225-454

v100-32  window 2026-12-07..2026-12-17
  sold price      n=48  p25/med/p75 700/715/790  range 320-1,164
  with shipping   n=48  p25/med/p75 700/715/790  range 347-1,164  no shipping shown: 0
  all conditions  n=54  p25/med/p75 700/720/855  range 320-1,299
  no best-offer   n=44  p25/med/p75 700/720/790  range 320-1,164
  since 12-03     n=48  p25/med/p75 700/715/790  range 320-1,164

a100-40  window 2026-09-18..2026-12-16
  sold price      n=16  p25/med/p75 4,215/5,080/5,525  range 3,450-6,995
  with shipping   n=16  p25/med/p75 4,225/5,090/5,535  range 3,450-6,995  no shipping shown: 0
  all conditions  n=19  p25/med/p75 4,145/5,160/5,550  range 3,450-6,995
  no best-offer   n=14  p25/med/p75 4,290/5,160/5,575  range 3,450-6,995
  since 12-03     n=1   p25/med/p75 4,290/4,290/4,290  range 4,290-4,290

a100-80  window 2026-09-18..2026-12-14
  sold price      n=7   p25/med/p75 15,100/15,500/18,000  range 13,995-19,999
  with shipping   n=7   p25/med/p75 15,100/15,500/18,000  range 14,021-19,999  no shipping shown: 0
  all conditions  n=15  p25/med/p75 15,145/16,000/17,495  range 13,995-19,999
  no best-offer   n=7   p25/med/p75 15,100/15,500/18,000  range 13,995-19,999
  since 12-03     n=1   p25/med/p75 20,000/20,000/20,000  range 19,999-19,999
```

## Notes

- **V100 16GB is thin.** The capped 120-sale page covers only 12-13..12-17 for this search; three of the seven sales
  come from other pages' overlap. Five sold at $361-454 and two at $225-245.
- **V100 32GB:** 30 of the 48 are V100S (median $700, p25-p75 $699-746), most under one repeated listing title, so a
  single seller may be setting that price. The 18 plain V100 32GB sales: median $887.
- **A100 80GB:** open-box sales (8, all $14,995-17,998) would raise the median to $16,000 (all conditions, n=15).
  Excluded and worth telling readers about: three CMP 170HX cards sold as "A100 80GB" at $7,499-7,999, and four
  working A100 80GB cards titled with memory errors at $8,999-12,250 (plus parts-only and dead cards at $299-7,000).
- **P40 against 2026-11-23** ($250 / $285 / $320, n=106, 90 days): the median is up $20.
  **P100 against 2026-11-26** ($100 / $140 / $195, n=52, 90 days; last 30 days median $180): up again, to $220.
  **V100 16GB against 2026-11-24** ($250 / $300 / $335, last 30 days median $340): $390 on a thin sample.
- Applied: `used-server-gpus-local-ai` draft, 2026-12-17 (not deployed). Store (`gpu-reference.json`) not updated.
