27 sessions ok, 0 faults

## Reuse: tokens reused / tokens the two prompts share

| Model | Prompt | Condition | New question: reused of shared | | Same prompt: reused of all | | Right answers |
|---|---|---|---|---|---|---|---|
| llama31-8b | long | N (n=1) | [0] of 29966 (0.0%) | baseline | - | - | 1/1 |
| llama31-8b | long | S (n=1) | [29966] of 29966 (100.0%) | WORKS | [29999] of 30000 (100.0%) | WORKS | 3/3 |
| llama31-8b | long | D (n=1) | [29966] of 29966 (100.0%) | WORKS | [29999] of 30000 (100.0%) | WORKS | 3/3 |
| llama31-8b | long | W (n=1) | [29966] of 29966 (100.0%) | WORKS | [29998] of 29999 (100.0%) | WORKS | 3/3 |
| llama31-8b | short | N (n=1) | [0] of 466 (0.0%) | baseline | - | - | 1/1 |
| llama31-8b | short | S (n=1) | [466] of 466 (100.0%) | WORKS | [499] of 500 (99.8%) | WORKS | 3/3 |
| llama31-8b | short | D (n=1) | [0] of 466 (0.0%) | FAILS | [0] of 500 (0.0%) | FAILS | 3/3 |
| llama31-8b | short | Dlow (n=1) | [466] of 466 (100.0%) | WORKS | [499] of 500 (99.8%) | WORKS | 3/3 |
| llama31-8b | short | W (n=1) | [466] of 466 (100.0%) | WORKS | [498] of 499 (99.8%) | WORKS | 3/3 |
| qwen38-27b | long | N (n=1) | [0] of 29962 (0.0%) | baseline | - | - | 1/1 |
| qwen38-27b | long | S (n=1) | [29484] of 29962 (98.4%) | WORKS | [29996] of 30000 (100.0%) | WORKS | 3/3 |
| qwen38-27b | long | D (n=1) | [29484] of 29962 (98.4%) | WORKS | [29996] of 30000 (100.0%) | WORKS | 3/3 |
| qwen38-27b | long | W (n=1) | [29484] of 29962 (98.4%) | WORKS | [29995] of 29999 (100.0%) | WORKS | 3/3 |
| qwen38-27b | short | N (n=1) | [0] of 461 (0.0%) | baseline | - | - | 1/1 |
| qwen38-27b | short | S (n=1) | [0] of 461 (0.0%) | FAILS | [495] of 499 (99.2%) | WORKS | 3/3 |
| qwen38-27b | short | D (n=1) | [0] of 461 (0.0%) | FAILS | [0] of 499 (0.0%) | FAILS | 3/3 |
| qwen38-27b | short | Dlow (n=1) | [0] of 461 (0.0%) | FAILS | [495] of 499 (99.2%) | WORKS | 3/3 |
| qwen38-27b | short | W (n=1) | [0] of 461 (0.0%) | FAILS | [494] of 498 (99.2%) | WORKS | 3/3 |
| qwen4-35b | long | N (n=1) | [0] of 29963 (0.0%) | baseline | - | - | 1/1 |
| qwen4-35b | long | S (n=1) | [29483] of 29963 (98.4%) | WORKS | [29995] of 29999 (100.0%) | WORKS | 3/3 |
| qwen4-35b | long | D (n=1) | [29483] of 29963 (98.4%) | WORKS | [29995] of 29999 (100.0%) | WORKS | 3/3 |
| qwen4-35b | long | W (n=1) | [29483] of 29963 (98.4%) | WORKS | [29994] of 29998 (100.0%) | WORKS | 3/3 |
| qwen4-35b | short | N (n=1) | [0] of 463 (0.0%) | baseline | - | - | 1/1 |
| qwen4-35b | short | S (n=1) | [13] of 463 (2.8%) | FAILS | [495] of 499 (99.2%) | WORKS | 3/3 |
| qwen4-35b | short | D (n=1) | [0] of 463 (0.0%) | FAILS | [0] of 499 (0.0%) | FAILS | 3/3 |
| qwen4-35b | short | Dlow (n=1) | [13] of 463 (2.8%) | FAILS | [495] of 499 (99.2%) | WORKS | 3/3 |
| qwen4-35b | short | W (n=1) | [13] of 463 (2.8%) | FAILS | [494] of 498 (99.2%) | WORKS | 3/3 |

## Long prompt, new question: time to first word (s), median (range)

| Model | Condition | First word | With restore call | % of N (with restore) | Ranges apart from N | Start to ready | Read from SSD vs file (MB) | Saved file in RAM before |
|---|---|---|---|---|---|---|---|---|
| llama31-8b | N | 8.446 (8.446..8.446) | 8.446 (8.446..8.446) | 100.0% | - | 2.12 (2.12..2.12) | - | - |
| llama31-8b | S | 0.049 (0.049..0.049) | 1.399 (1.399..1.399) | 16.6% | yes | 2.73 (2.73..2.73) | 3942..3942 vs 3942 | 0.0 MB: SSD |
| llama31-8b | D | 2.630 (2.630..2.630) | 2.630 (2.630..2.630) | 31.1% | yes | 2.52 (2.52..2.52) | 3942..3942 vs 3942 | 0.2 MB: SSD |
| llama31-8b | W | 0.043 (0.043..0.043) | 0.043 (0.043..0.043) | 0.5% | yes | 3.13 (3.13..3.13) | - | - |
| qwen38-27b | N | 21.462 (21.462..21.462) | 21.462 (21.462..21.462) | 100.0% | - | 9.99 (9.99..9.99) | - | - |
| qwen38-27b | S | 0.639 (0.639..0.639) | 1.340 (1.340..1.340) | 6.2% | yes | 9.94 (9.94..9.94) | 2441..2441 vs 2441 | 0.0 MB: SSD |
| qwen38-27b | D | 2.120 (2.120..2.120) | 2.120 (2.120..2.120) | 9.9% | yes | 9.94 (9.94..9.94) | 2441..2441 vs 2441 | 0.2 MB: SSD |
| qwen38-27b | W | 0.635 (0.635..0.635) | 0.635 (0.635..0.635) | 3.0% | yes | 10.00 (10.00..10.00) | - | - |
| qwen4-35b | N | 15.067 (15.067..15.067) | 15.067 (15.067..15.067) | 100.0% | - | 17.82 (17.82..17.82) | - | - |
| qwen4-35b | S | 1.557 (1.557..1.557) | 1.871 (1.871..1.871) | 12.4% | yes | 18.12 (18.12..18.12) | 1036..1036 vs 1036 | 0.0 MB: SSD |
| qwen4-35b | D | 2.169 (2.169..2.169) | 2.169 (2.169..2.169) | 14.4% | yes | 17.72 (17.72..17.72) | 2455..2455 vs 1036 | 0.2 MB: SSD |
| qwen4-35b | W | 0.319 (0.319..0.319) | 0.319 (0.319..0.319) | 2.1% | yes | 17.72 (17.72..17.72) | - | - |

## Saving

| Model | Prompt | Condition | File (MB) | Save call or stop (s) | Restore call (s) | Modes (dir, files) | Erase call leaves the file |
|---|---|---|---|---|---|---|---|
| llama31-8b | long | S | [3942] | 1.08 (1.08..1.08) | 1.35 (1.35..1.35) | [('0o775', '0o664')] | [True] |
| llama31-8b | long | D | [3942] | 2.52 (2.52..2.52) | - | [('0o775', '0o664')] | ['-'] |
| llama31-8b | short | S | [78] | 0.03 (0.03..0.03) | 0.01 (0.01..0.01) | [('0o775', '0o664')] | [True] |
| llama31-8b | short | D | [0] | 0.26 (0.26..0.26) | - | [('0o775', '0o664')] | ['-'] |
| llama31-8b | short | Dlow | [78] | 0.26 (0.26..0.26) | - | [('0o775', '0o664')] | ['-'] |
| qwen38-27b | long | S | [2441] | 0.67 (0.67..0.67) | 0.70 (0.70..0.70) | [('0o775', '0o664')] | [True] |
| qwen38-27b | long | D | [2441] | 1.62 (1.62..1.62) | - | [('0o775', '0o664')] | ['-'] |
| qwen38-27b | short | S | [351] | 0.09 (0.09..0.09) | 0.08 (0.08..0.08) | [('0o775', '0o664')] | [True] |
| qwen38-27b | short | D | [0] | 0.36 (0.36..0.36) | - | [('0o775', '0o664')] | ['-'] |
| qwen38-27b | short | Dlow | [351] | 0.41 (0.41..0.41) | - | [('0o775', '0o664')] | ['-'] |
| qwen4-35b | long | S | [1036] | 0.29 (0.29..0.29) | 0.31 (0.31..0.31) | [('0o775', '0o664')] | [True] |
| qwen4-35b | long | D | [1036] | 0.96 (0.96..0.96) | - | [('0o775', '0o664')] | ['-'] |
| qwen4-35b | short | S | [214] | 0.05 (0.05..0.05) | 0.06 (0.06..0.06) | [('0o775', '0o664')] | [True] |
| qwen4-35b | short | D | [0] | 0.41 (0.41..0.41) | - | [('0o775', '0o664')] | ['-'] |
| qwen4-35b | short | Dlow | [214] | 0.46 (0.46..0.46) | - | [('0o775', '0o664')] | ['-'] |

## Do the answers match? Distinct texts for the new question, and whether each equals a W text

- llama31-8b long: W has 1 distinct text(s); N 1/1 match; S 1/1 match; D 1/1 match
- llama31-8b short: W has 1 distinct text(s); N 0/1 match; S 1/1 match; D 0/1 match; Dlow 1/1 match
- qwen38-27b long: W has 1 distinct text(s); N 0/1 match; S 1/1 match; D 1/1 match
- qwen38-27b short: W has 1 distinct text(s); N 1/1 match; S 1/1 match; D 1/1 match; Dlow 1/1 match
- qwen4-35b long: W has 1 distinct text(s); N 0/1 match; S 1/1 match; D 1/1 match
- qwen4-35b short: W has 1 distinct text(s); N 1/1 match; S 1/1 match; D 1/1 match; Dlow 1/1 match

## Same prompt: does the answer equal the first answer of its own session?

- llama31-8b long S: 1/1
- llama31-8b long D: 1/1
- llama31-8b short S: 0/1
- llama31-8b short D: 1/1
- llama31-8b short Dlow: 0/1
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
