81 sessions ok, 0 faults

## Reuse: tokens reused / tokens the two prompts share

| Model | Prompt | Condition | New question: reused of shared | | Same prompt: reused of all | | Right answers |
|---|---|---|---|---|---|---|---|
| llama31-8b | long | N (n=3) | [0] of 29966 (0.0%) | baseline | - | - | 3/3 |
| llama31-8b | long | S (n=3) | [29966] of 29966 (100.0%) | WORKS | [29999] of 30000 (100.0%) | WORKS | 9/9 |
| llama31-8b | long | D (n=3) | [29966] of 29966 (100.0%) | WORKS | [29999] of 30000 (100.0%) | WORKS | 9/9 |
| llama31-8b | long | W (n=3) | [29966] of 29966 (100.0%) | WORKS | [29998] of 29999 (100.0%) | WORKS | 9/9 |
| llama31-8b | short | N (n=3) | [0] of 466 (0.0%) | baseline | - | - | 3/3 |
| llama31-8b | short | S (n=3) | [466] of 466 (100.0%) | WORKS | [499] of 500 (99.8%) | WORKS | 9/9 |
| llama31-8b | short | D (n=3) | [0] of 466 (0.0%) | FAILS | [0] of 500 (0.0%) | FAILS | 9/9 |
| llama31-8b | short | Dlow (n=3) | [466] of 466 (100.0%) | WORKS | [499] of 500 (99.8%) | WORKS | 9/9 |
| llama31-8b | short | W (n=3) | [466] of 466 (100.0%) | WORKS | [498] of 499 (99.8%) | WORKS | 9/9 |
| qwen38-27b | long | N (n=3) | [0] of 29962 (0.0%) | baseline | - | - | 3/3 |
| qwen38-27b | long | S (n=3) | [29484] of 29962 (98.4%) | WORKS | [29996] of 30000 (100.0%) | WORKS | 9/9 |
| qwen38-27b | long | D (n=3) | [29484] of 29962 (98.4%) | WORKS | [29996] of 30000 (100.0%) | WORKS | 9/9 |
| qwen38-27b | long | W (n=3) | [29484] of 29962 (98.4%) | WORKS | [29995] of 29999 (100.0%) | WORKS | 9/9 |
| qwen38-27b | short | N (n=3) | [0] of 461 (0.0%) | baseline | - | - | 3/3 |
| qwen38-27b | short | S (n=3) | [0] of 461 (0.0%) | FAILS | [495] of 499 (99.2%) | WORKS | 9/9 |
| qwen38-27b | short | D (n=3) | [0] of 461 (0.0%) | FAILS | [0] of 499 (0.0%) | FAILS | 9/9 |
| qwen38-27b | short | Dlow (n=3) | [0] of 461 (0.0%) | FAILS | [495] of 499 (99.2%) | WORKS | 9/9 |
| qwen38-27b | short | W (n=3) | [0] of 461 (0.0%) | FAILS | [494] of 498 (99.2%) | WORKS | 9/9 |
| qwen4-35b | long | N (n=3) | [0] of 29963 (0.0%) | baseline | - | - | 3/3 |
| qwen4-35b | long | S (n=3) | [29483] of 29963 (98.4%) | WORKS | [29995] of 29999 (100.0%) | WORKS | 9/9 |
| qwen4-35b | long | D (n=3) | [29483] of 29963 (98.4%) | WORKS | [29995] of 29999 (100.0%) | WORKS | 9/9 |
| qwen4-35b | long | W (n=3) | [29483] of 29963 (98.4%) | WORKS | [29994] of 29998 (100.0%) | WORKS | 9/9 |
| qwen4-35b | short | N (n=3) | [0] of 463 (0.0%) | baseline | - | - | 3/3 |
| qwen4-35b | short | S (n=3) | [13] of 463 (2.8%) | FAILS | [495] of 499 (99.2%) | WORKS | 9/9 |
| qwen4-35b | short | D (n=3) | [0] of 463 (0.0%) | FAILS | [0] of 499 (0.0%) | FAILS | 9/9 |
| qwen4-35b | short | Dlow (n=3) | [13] of 463 (2.8%) | FAILS | [495] of 499 (99.2%) | WORKS | 9/9 |
| qwen4-35b | short | W (n=3) | [13] of 463 (2.8%) | FAILS | [494] of 498 (99.2%) | WORKS | 9/9 |

## Long prompt, new question: time to first word (s), median (range)

| Model | Condition | First word | With restore call | % of N (with restore) | Ranges apart from N | Start to ready | Read from SSD vs file (MB) | Saved file in RAM before |
|---|---|---|---|---|---|---|---|---|
| llama31-8b | N | 8.476 (8.461..8.477) | 8.476 (8.461..8.477) | 100.0% | - | 3.48 (3.18..3.48) | - | - |
| llama31-8b | S | 0.050 (0.049..0.050) | 1.055 (1.042..1.777) | 12.4% | yes | 3.48 (3.18..4.34) | 3942..3942 vs 3942 | 0.0 MB: SSD |
| llama31-8b | D | 2.628 (2.576..2.686) | 2.628 (2.576..2.686) | 31.0% | yes | 3.48 (3.13..3.48) | 3942..3942 vs 3942 | 0.2 MB: SSD |
| llama31-8b | W | 0.043 (0.043..0.044) | 0.043 (0.043..0.044) | 0.5% | yes | 3.48 (3.13..3.48) | - | - |
| qwen38-27b | N | 21.458 (21.454..21.475) | 21.458 (21.454..21.475) | 100.0% | - | 10.23 (9.94..10.28) | - | - |
| qwen38-27b | S | 0.645 (0.642..0.645) | 1.336 (1.334..1.338) | 6.2% | yes | 10.25 (9.94..10.29) | 2441..2441 vs 2441 | 0.0 MB: SSD |
| qwen38-27b | D | 2.012 (2.005..2.106) | 2.012 (2.005..2.106) | 9.4% | yes | 10.24 (9.93..10.29) | 2441..2441 vs 2441 | 0.2 MB: SSD |
| qwen38-27b | W | 0.641 (0.636..0.642) | 0.641 (0.636..0.642) | 3.0% | yes | 10.18 (9.94..10.24) | - | - |
| qwen4-35b | N | 15.056 (15.052..15.064) | 15.056 (15.052..15.064) | 100.0% | - | 18.12 (17.42..18.22) | - | - |
| qwen4-35b | S | 1.556 (1.552..1.557) | 1.868 (1.863..1.871) | 12.4% | yes | 17.91 (17.37..17.97) | 1036..1036 vs 1036 | 0.0 MB: SSD |
| qwen4-35b | D | 2.158 (2.155..3.192) | 2.158 (2.155..3.192) | 14.3% | yes | 17.87 (17.87..18.16) | 2452..2456 vs 1036 | 0.2 MB: SSD |
| qwen4-35b | W | 0.320 (0.319..0.320) | 0.320 (0.319..0.320) | 2.1% | yes | 17.97 (17.87..18.17) | - | - |

## Saving

| Model | Prompt | Condition | File (MB) | Save call or stop (s) | Restore call (s) | Modes (dir, files) | Erase call leaves the file |
|---|---|---|---|---|---|---|---|
| llama31-8b | long | S | [3942] | 1.13 (1.10..1.13) | 1.00 (0.99..1.73) | [('0o775', '0o664')] | [True] |
| llama31-8b | long | D | [3942] | 2.47 (2.47..2.52) | - | [('0o775', '0o664')] | ['-'] |
| llama31-8b | short | S | [78] | 0.03 (0.03..0.03) | 0.01 (0.01..0.01) | [('0o775', '0o664')] | [True] |
| llama31-8b | short | D | [0] | 0.26 (0.26..0.26) | - | [('0o775', '0o664')] | ['-'] |
| llama31-8b | short | Dlow | [78] | 0.26 (0.26..0.26) | - | [('0o775', '0o664')] | ['-'] |
| qwen38-27b | long | S | [2441] | 0.67 (0.65..0.67) | 0.69 (0.69..0.69) | [('0o775', '0o664')] | [True] |
| qwen38-27b | long | D | [2441] | 1.62 (1.57..1.62) | - | [('0o775', '0o664')] | ['-'] |
| qwen38-27b | short | S | [351] | 0.09 (0.09..0.09) | 0.08 (0.08..0.08) | [('0o775', '0o664')] | [True] |
| qwen38-27b | short | D | [0] | 0.36 (0.36..0.36) | - | [('0o775', '0o664')] | ['-'] |
| qwen38-27b | short | Dlow | [351] | 0.41 (0.41..0.41) | - | [('0o775', '0o664')] | ['-'] |
| qwen4-35b | long | S | [1036] | 0.29 (0.29..0.29) | 0.31 (0.31..0.31) | [('0o775', '0o664')] | [True] |
| qwen4-35b | long | D | [1036] | 0.96 (0.96..1.01) | - | [('0o775', '0o664')] | ['-'] |
| qwen4-35b | short | S | [214] | 0.06 (0.06..0.06) | 0.06 (0.06..0.06) | [('0o775', '0o664')] | [True] |
| qwen4-35b | short | D | [0] | 0.41 (0.41..0.41) | - | [('0o775', '0o664')] | ['-'] |
| qwen4-35b | short | Dlow | [214] | 0.46 (0.41..0.46) | - | [('0o775', '0o664')] | ['-'] |

## Do the answers match? Distinct texts for the new question, and whether each equals a W text

- llama31-8b long: W has 1 distinct text(s); N 3/3 match; S 3/3 match; D 3/3 match
- llama31-8b short: W has 1 distinct text(s); N 0/3 match; S 3/3 match; D 0/3 match; Dlow 3/3 match
- qwen38-27b long: W has 1 distinct text(s); N 0/3 match; S 3/3 match; D 3/3 match
- qwen38-27b short: W has 1 distinct text(s); N 3/3 match; S 3/3 match; D 3/3 match; Dlow 3/3 match
- qwen4-35b long: W has 1 distinct text(s); N 0/3 match; S 3/3 match; D 3/3 match
- qwen4-35b short: W has 1 distinct text(s); N 3/3 match; S 3/3 match; D 3/3 match; Dlow 3/3 match

## Same prompt: does the answer equal the first answer of its own session?

- llama31-8b long S: 3/3
- llama31-8b long D: 3/3
- llama31-8b short S: 0/3
- llama31-8b short D: 3/3
- llama31-8b short Dlow: 0/3
- qwen38-27b long S: 3/3
- qwen38-27b long D: 3/3
- qwen38-27b short S: 3/3
- qwen38-27b short D: 3/3
- qwen38-27b short Dlow: 3/3
- qwen4-35b long S: 3/3
- qwen4-35b long D: 3/3
- qwen4-35b short S: 3/3
- qwen4-35b short D: 3/3
- qwen4-35b short Dlow: 3/3
