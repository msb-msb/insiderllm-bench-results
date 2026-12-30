81 sessions ok, 0 faults

## Reuse: tokens reused / tokens the two prompts share

| Model | Prompt | Condition | New question: reused of shared | | Same prompt: reused of all | | Right answers |
|---|---|---|---|---|---|---|---|
| llama31-8b | long | N (n=3) | [0] of 15966 (0.0%) | baseline | - | - | 3/3 |
| llama31-8b | long | S (n=3) | [15966] of 15966 (100.0%) | WORKS | [15999] of 16000 (100.0%) | WORKS | 9/9 |
| llama31-8b | long | D (n=3) | [15966] of 15966 (100.0%) | WORKS | [15999] of 16000 (100.0%) | WORKS | 9/9 |
| llama31-8b | long | W (n=3) | [15966] of 15966 (100.0%) | WORKS | [15998] of 15999 (100.0%) | WORKS | 9/9 |
| llama31-8b | short | N (n=3) | [0] of 466 (0.0%) | baseline | - | - | 3/3 |
| llama31-8b | short | S (n=3) | [466] of 466 (100.0%) | WORKS | [499] of 500 (99.8%) | WORKS | 9/9 |
| llama31-8b | short | D (n=3) | [0] of 466 (0.0%) | FAILS | [0] of 500 (0.0%) | FAILS | 9/9 |
| llama31-8b | short | Dlow (n=3) | [466] of 466 (100.0%) | WORKS | [499] of 500 (99.8%) | WORKS | 9/9 |
| llama31-8b | short | W (n=3) | [466] of 466 (100.0%) | WORKS | [498] of 499 (99.8%) | WORKS | 9/9 |
| qwen38-27b | long | N (n=3) | [0] of 15962 (0.0%) | baseline | - | - | 3/3 |
| qwen38-27b | long | S (n=3) | [15484] of 15962 (97.0%) | WORKS | [15996] of 16000 (100.0%) | WORKS | 9/9 |
| qwen38-27b | long | D (n=3) | [15484] of 15962 (97.0%) | WORKS | [15996] of 16000 (100.0%) | WORKS | 9/9 |
| qwen38-27b | long | W (n=3) | [15484] of 15962 (97.0%) | WORKS | [15995] of 15999 (100.0%) | WORKS | 9/9 |
| qwen38-27b | short | N (n=3) | [0] of 461 (0.0%) | baseline | - | - | 3/3 |
| qwen38-27b | short | S (n=3) | [0] of 461 (0.0%) | FAILS | [495] of 499 (99.2%) | WORKS | 9/9 |
| qwen38-27b | short | D (n=3) | [0] of 461 (0.0%) | FAILS | [0] of 499 (0.0%) | FAILS | 9/9 |
| qwen38-27b | short | Dlow (n=3) | [0] of 461 (0.0%) | FAILS | [495] of 499 (99.2%) | WORKS | 9/9 |
| qwen38-27b | short | W (n=3) | [0] of 461 (0.0%) | FAILS | [494] of 498 (99.2%) | WORKS | 9/9 |
| qwen4-35b | long | N (n=3) | [0] of 15964 (0.0%) | baseline | - | - | 3/3 |
| qwen4-35b | long | S (n=3) | [15484] of 15964 (97.0%) | WORKS | [15996] of 16000 (100.0%) | WORKS | 9/9 |
| qwen4-35b | long | D (n=3) | [15484] of 15964 (97.0%) | WORKS | [15996] of 16000 (100.0%) | WORKS | 9/9 |
| qwen4-35b | long | W (n=3) | [15484] of 15964 (97.0%) | WORKS | [15995] of 15999 (100.0%) | WORKS | 9/9 |
| qwen4-35b | short | N (n=3) | [0] of 463 (0.0%) | baseline | - | - | 3/3 |
| qwen4-35b | short | S (n=3) | [13] of 463 (2.8%) | FAILS | [495] of 499 (99.2%) | WORKS | 9/9 |
| qwen4-35b | short | D (n=3) | [0] of 463 (0.0%) | FAILS | [0] of 499 (0.0%) | FAILS | 9/9 |
| qwen4-35b | short | Dlow (n=3) | [13] of 463 (2.8%) | FAILS | [495] of 499 (99.2%) | WORKS | 9/9 |
| qwen4-35b | short | W (n=3) | [13] of 463 (2.8%) | FAILS | [494] of 498 (99.2%) | WORKS | 9/9 |

## Long prompt, new question: time to first word (s), median (range)

| Model | Condition | First word | With restore call | % of N (with restore) | Ranges apart from N | Start to ready | Read from SSD vs file (MB) | Saved file in RAM before |
|---|---|---|---|---|---|---|---|---|
| llama31-8b | N | 9.413 (9.409..9.439) | 9.413 (9.409..9.439) | 100.0% | - | 3.85 (3.79..3.89) | - | - |
| llama31-8b | S | 0.077 (0.077..0.079) | 2.101 (1.952..2.282) | 22.3% | yes | 3.89 (3.85..3.89) | 2108..2108 vs 2108 | 0.0 MB: SSD |
| llama31-8b | D | 2.083 (2.080..2.100) | 2.083 (2.080..2.100) | 22.1% | yes | 4.05 (3.84..4.15) | 2107..2107 vs 2108 | 0.2 MB: SSD |
| llama31-8b | W | 0.059 (0.059..0.062) | 0.059 (0.059..0.062) | 0.6% | yes | 3.94 (3.85..4.09) | - | - |
| qwen38-27b | N | 27.347 (27.336..27.397) | 27.347 (27.336..27.397) | 100.0% | - | 8.29 (8.14..8.71) | - | - |
| qwen38-27b | S | 1.259 (1.256..1.263) | 2.700 (2.674..2.742) | 9.9% | yes | 8.34 (8.24..8.45) | 1525..1525 vs 1525 | 0.0 MB: SSD |
| qwen38-27b | D | 2.643 (2.625..2.671) | 2.643 (2.625..2.671) | 9.7% | yes | 8.24 (8.24..8.44) | 1524..1524 vs 1525 | 0.2 MB: SSD |
| qwen38-27b | W | 1.182 (1.178..1.183) | 1.182 (1.178..1.183) | 4.3% | yes | 8.20 (8.09..8.29) | - | - |
| qwen4-35b | N | 48.993 (48.358..49.004) | 48.993 (48.358..49.004) | 100.0% | - | 7.18 (6.93..7.34) | - | - |
| qwen4-35b | S | 7.632 (7.443..7.823) | 8.126 (7.978..8.484) | 16.6% | yes | 7.03 (6.93..7.18) | 677..677 vs 677 | 0.0 MB: SSD |
| qwen4-35b | D | 8.207 (8.029..8.438) | 8.207 (8.029..8.438) | 16.8% | yes | 6.98 (6.88..7.14) | 10749..10758 vs 677 | 0.2 MB: SSD |
| qwen4-35b | W | 1.424 (1.412..1.428) | 1.424 (1.412..1.428) | 2.9% | yes | 6.98 (6.88..6.98) | - | - |

## Saving

| Model | Prompt | Condition | File (MB) | Save call or stop (s) | Restore call (s) | Modes (dir, files) | Erase call leaves the file |
|---|---|---|---|---|---|---|---|
| llama31-8b | long | S | [2108] | 1.06 (1.05..1.06) | 2.02 (1.87..2.21) | [('0o775', '0o664')] | [True] |
| llama31-8b | long | D | [2108] | 1.87 (1.82..1.92) | - | [('0o775', '0o664')] | ['-'] |
| llama31-8b | short | S | [78] | 0.04 (0.04..0.05) | 0.02 (0.02..0.02) | [('0o775', '0o664')] | [True] |
| llama31-8b | short | D | [0] | 0.26 (0.26..0.26) | - | [('0o775', '0o664')] | ['-'] |
| llama31-8b | short | Dlow | [78] | 0.26 (0.26..0.31) | - | [('0o775', '0o664')] | ['-'] |
| qwen38-27b | long | S | [1525] | 0.75 (0.75..0.75) | 1.44 (1.42..1.49) | [('0o775', '0o664')] | [True] |
| qwen38-27b | long | D | [1525] | 1.32 (1.32..1.32) | - | [('0o775', '0o664')] | ['-'] |
| qwen38-27b | short | S | [351] | 0.16 (0.16..0.17) | 0.10 (0.10..0.10) | [('0o775', '0o664')] | [True] |
| qwen38-27b | short | D | [0] | 0.36 (0.36..0.36) | - | [('0o775', '0o664')] | ['-'] |
| qwen38-27b | short | Dlow | [351] | 0.52 (0.52..0.52) | - | [('0o775', '0o664')] | ['-'] |
| qwen4-35b | long | S | [677] | 0.33 (0.33..0.33) | 0.54 (0.49..0.66) | [('0o775', '0o664')] | [True] |
| qwen4-35b | long | D | [677] | 1.17 (1.17..1.72) | - | [('0o775', '0o664')] | ['-'] |
| qwen4-35b | short | S | [214] | 0.10 (0.09..0.10) | 0.07 (0.07..0.07) | [('0o775', '0o664')] | [True] |
| qwen4-35b | short | D | [0] | 0.67 (0.67..0.67) | - | [('0o775', '0o664')] | ['-'] |
| qwen4-35b | short | Dlow | [214] | 0.77 (0.77..0.77) | - | [('0o775', '0o664')] | ['-'] |

## Do the answers match? Distinct texts for the new question, and whether each equals a W text

- llama31-8b long: W has 1 distinct text(s); N 3/3 match; S 3/3 match; D 3/3 match
- llama31-8b short: W has 1 distinct text(s); N 0/3 match; S 3/3 match; D 0/3 match; Dlow 3/3 match
- qwen38-27b long: W has 1 distinct text(s); N 3/3 match; S 3/3 match; D 3/3 match
- qwen38-27b short: W has 1 distinct text(s); N 3/3 match; S 3/3 match; D 3/3 match; Dlow 3/3 match
- qwen4-35b long: W has 1 distinct text(s); N 0/3 match; S 3/3 match; D 3/3 match
- qwen4-35b short: W has 1 distinct text(s); N 3/3 match; S 3/3 match; D 3/3 match; Dlow 3/3 match

## Same prompt: does the answer equal the first answer of its own session?

- llama31-8b long S: 3/3
- llama31-8b long D: 3/3
- llama31-8b short S: 3/3
- llama31-8b short D: 3/3
- llama31-8b short Dlow: 3/3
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
