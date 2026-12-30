27 sessions ok, 0 faults

## Reuse: tokens reused / tokens the two prompts share

| Model | Prompt | Condition | New question: reused of shared | | Same prompt: reused of all | | Right answers |
|---|---|---|---|---|---|---|---|
| llama31-8b | long | N (n=1) | [0] of 15966 (0.0%) | baseline | - | - | 1/1 |
| llama31-8b | long | S (n=1) | [15966] of 15966 (100.0%) | WORKS | [15999] of 16000 (100.0%) | WORKS | 3/3 |
| llama31-8b | long | D (n=1) | [15966] of 15966 (100.0%) | WORKS | [15999] of 16000 (100.0%) | WORKS | 3/3 |
| llama31-8b | long | W (n=1) | [15966] of 15966 (100.0%) | WORKS | [15998] of 15999 (100.0%) | WORKS | 3/3 |
| llama31-8b | short | N (n=1) | [0] of 466 (0.0%) | baseline | - | - | 1/1 |
| llama31-8b | short | S (n=1) | [466] of 466 (100.0%) | WORKS | [499] of 500 (99.8%) | WORKS | 3/3 |
| llama31-8b | short | D (n=1) | [0] of 466 (0.0%) | FAILS | [0] of 500 (0.0%) | FAILS | 3/3 |
| llama31-8b | short | Dlow (n=1) | [466] of 466 (100.0%) | WORKS | [499] of 500 (99.8%) | WORKS | 3/3 |
| llama31-8b | short | W (n=1) | [466] of 466 (100.0%) | WORKS | [498] of 499 (99.8%) | WORKS | 3/3 |
| qwen38-27b | long | N (n=1) | [0] of 15962 (0.0%) | baseline | - | - | 1/1 |
| qwen38-27b | long | S (n=1) | [15484] of 15962 (97.0%) | WORKS | [15996] of 16000 (100.0%) | WORKS | 3/3 |
| qwen38-27b | long | D (n=1) | [15484] of 15962 (97.0%) | WORKS | [15996] of 16000 (100.0%) | WORKS | 3/3 |
| qwen38-27b | long | W (n=1) | [15484] of 15962 (97.0%) | WORKS | [15995] of 15999 (100.0%) | WORKS | 3/3 |
| qwen38-27b | short | N (n=1) | [0] of 461 (0.0%) | baseline | - | - | 1/1 |
| qwen38-27b | short | S (n=1) | [0] of 461 (0.0%) | FAILS | [495] of 499 (99.2%) | WORKS | 3/3 |
| qwen38-27b | short | D (n=1) | [0] of 461 (0.0%) | FAILS | [0] of 499 (0.0%) | FAILS | 3/3 |
| qwen38-27b | short | Dlow (n=1) | [0] of 461 (0.0%) | FAILS | [495] of 499 (99.2%) | WORKS | 3/3 |
| qwen38-27b | short | W (n=1) | [0] of 461 (0.0%) | FAILS | [494] of 498 (99.2%) | WORKS | 3/3 |
| qwen4-35b | long | N (n=1) | [0] of 15964 (0.0%) | baseline | - | - | 1/1 |
| qwen4-35b | long | S (n=1) | [15484] of 15964 (97.0%) | WORKS | [15996] of 16000 (100.0%) | WORKS | 3/3 |
| qwen4-35b | long | D (n=1) | [15484] of 15964 (97.0%) | WORKS | [15996] of 16000 (100.0%) | WORKS | 3/3 |
| qwen4-35b | long | W (n=1) | [15484] of 15964 (97.0%) | WORKS | [15995] of 15999 (100.0%) | WORKS | 3/3 |
| qwen4-35b | short | N (n=1) | [0] of 463 (0.0%) | baseline | - | - | 1/1 |
| qwen4-35b | short | S (n=1) | [13] of 463 (2.8%) | FAILS | [495] of 499 (99.2%) | WORKS | 3/3 |
| qwen4-35b | short | D (n=1) | [0] of 463 (0.0%) | FAILS | [0] of 499 (0.0%) | FAILS | 3/3 |
| qwen4-35b | short | Dlow (n=1) | [13] of 463 (2.8%) | FAILS | [495] of 499 (99.2%) | WORKS | 3/3 |
| qwen4-35b | short | W (n=1) | [13] of 463 (2.8%) | FAILS | [494] of 498 (99.2%) | WORKS | 3/3 |

## Long prompt, new question: time to first word (s), median (range)

| Model | Condition | First word | With restore call | % of N (with restore) | Ranges apart from N | Start to ready | Read from SSD vs file (MB) | Saved file in RAM before |
|---|---|---|---|---|---|---|---|---|
| llama31-8b | N | 9.528 (9.528..9.528) | 9.528 (9.528..9.528) | 100.0% | - | 4.05 (4.05..4.05) | - | - |
| llama31-8b | S | 0.079 (0.079..0.079) | 1.824 (1.824..1.824) | 19.1% | yes | 3.89 (3.89..3.89) | 2108..2108 vs 2108 | 0.0 MB: SSD |
| llama31-8b | D | 2.163 (2.163..2.163) | 2.163 (2.163..2.163) | 22.7% | yes | 5.56 (5.56..5.56) | 2108..2108 vs 2108 | 0.2 MB: SSD |
| llama31-8b | W | 0.058 (0.058..0.058) | 0.058 (0.058..0.058) | 0.6% | yes | 4.00 (4.00..4.00) | - | - |
| qwen38-27b | N | 27.344 (27.344..27.344) | 27.344 (27.344..27.344) | 100.0% | - | 8.09 (8.09..8.09) | - | - |
| qwen38-27b | S | 1.258 (1.258..1.258) | 2.628 (2.628..2.628) | 9.6% | yes | 8.60 (8.60..8.60) | 1525..1525 vs 1525 | 0.0 MB: SSD |
| qwen38-27b | D | 2.613 (2.613..2.613) | 2.613 (2.613..2.613) | 9.6% | yes | 8.30 (8.30..8.30) | 1524..1524 vs 1525 | 0.2 MB: SSD |
| qwen38-27b | W | 1.183 (1.183..1.183) | 1.183 (1.183..1.183) | 4.3% | yes | 8.19 (8.19..8.19) | - | - |
| qwen4-35b | N | 49.071 (49.071..49.071) | 49.071 (49.071..49.071) | 100.0% | - | 7.18 (7.18..7.18) | - | - |
| qwen4-35b | S | 7.692 (7.692..7.692) | 8.224 (8.224..8.224) | 16.8% | yes | 7.13 (7.13..7.13) | 677..677 vs 677 | 0.0 MB: SSD |
| qwen4-35b | D | 8.233 (8.233..8.233) | 8.233 (8.233..8.233) | 16.8% | yes | 7.23 (7.23..7.23) | 10750..10750 vs 677 | 0.2 MB: SSD |
| qwen4-35b | W | 1.422 (1.422..1.422) | 1.422 (1.422..1.422) | 2.9% | yes | 7.08 (7.08..7.08) | - | - |

## Saving

| Model | Prompt | Condition | File (MB) | Save call or stop (s) | Restore call (s) | Modes (dir, files) | Erase call leaves the file |
|---|---|---|---|---|---|---|---|
| llama31-8b | long | S | [2108] | 1.08 (1.08..1.08) | 1.75 (1.75..1.75) | [('0o775', '0o664')] | [True] |
| llama31-8b | long | D | [2108] | 2.02 (2.02..2.02) | - | [('0o775', '0o664')] | ['-'] |
| llama31-8b | short | S | [78] | 0.05 (0.05..0.05) | 0.02 (0.02..0.02) | [('0o775', '0o664')] | [True] |
| llama31-8b | short | D | [0] | 0.26 (0.26..0.26) | - | [('0o775', '0o664')] | ['-'] |
| llama31-8b | short | Dlow | [78] | 0.26 (0.26..0.26) | - | [('0o775', '0o664')] | ['-'] |
| qwen38-27b | long | S | [1525] | 0.75 (0.75..0.75) | 1.37 (1.37..1.37) | [('0o775', '0o664')] | [True] |
| qwen38-27b | long | D | [1525] | 1.32 (1.32..1.32) | - | [('0o775', '0o664')] | ['-'] |
| qwen38-27b | short | S | [351] | 0.16 (0.16..0.16) | 0.10 (0.10..0.10) | [('0o775', '0o664')] | [True] |
| qwen38-27b | short | D | [0] | 0.36 (0.36..0.36) | - | [('0o775', '0o664')] | ['-'] |
| qwen38-27b | short | Dlow | [351] | 0.52 (0.52..0.52) | - | [('0o775', '0o664')] | ['-'] |
| qwen4-35b | long | S | [677] | 0.33 (0.33..0.33) | 0.53 (0.53..0.53) | [('0o775', '0o664')] | [True] |
| qwen4-35b | long | D | [677] | 1.62 (1.62..1.62) | - | [('0o775', '0o664')] | ['-'] |
| qwen4-35b | short | S | [214] | 0.10 (0.10..0.10) | 0.07 (0.07..0.07) | [('0o775', '0o664')] | [True] |
| qwen4-35b | short | D | [0] | 0.71 (0.71..0.71) | - | [('0o775', '0o664')] | ['-'] |
| qwen4-35b | short | Dlow | [214] | 0.77 (0.77..0.77) | - | [('0o775', '0o664')] | ['-'] |

## Do the answers match? Distinct texts for the new question, and whether each equals a W text

- llama31-8b long: W has 1 distinct text(s); N 1/1 match; S 1/1 match; D 1/1 match
- llama31-8b short: W has 1 distinct text(s); N 0/1 match; S 1/1 match; D 0/1 match; Dlow 1/1 match
- qwen38-27b long: W has 1 distinct text(s); N 1/1 match; S 1/1 match; D 1/1 match
- qwen38-27b short: W has 1 distinct text(s); N 1/1 match; S 1/1 match; D 1/1 match; Dlow 1/1 match
- qwen4-35b long: W has 1 distinct text(s); N 0/1 match; S 1/1 match; D 1/1 match
- qwen4-35b short: W has 1 distinct text(s); N 1/1 match; S 1/1 match; D 1/1 match; Dlow 1/1 match

## Same prompt: does the answer equal the first answer of its own session?

- llama31-8b long S: 1/1
- llama31-8b long D: 1/1
- llama31-8b short S: 1/1
- llama31-8b short D: 1/1
- llama31-8b short Dlow: 1/1
- qwen38-27b long S: 1/1
- qwen38-27b long D: 1/1
- qwen38-27b short S: 1/1
- qwen38-27b short D: 1/1
- qwen38-27b short Dlow: 1/1
- qwen4-35b long S: 1/1
- qwen4-35b long D: 1/1
- qwen4-35b short S: 1/1
- qwen4-35b short D: 1/1
- qwen4-35b short Dlow: 1/1
