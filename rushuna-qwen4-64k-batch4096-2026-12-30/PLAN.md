# Qwen 4 35B at 64K context with a 4096 batch, on the RTX 3060: plan, written before any run (2026-12-30)

**Question:** `-b 4096 -ub 4096` made this card read about 3x as fast at 32K context. Does it still fit at 64K, what `-ncmoe` does it need, and what does it do to speed?
Approved by Mark, 2026-12-30.

- **Machine and build:** Rushuna (RTX 3060 12 GB, 32 GB DDR4-2133), llama.cpp v1.2.0, the binary of the published runs. Model UD-Q4_K_M and its table, copied to NVMe, hashed.
- **Command, both setups:** `-c 65536 -np 1 -ngl 99 -ncmoe N -fa on --jinja`. **A** is the coding page's command: N = 27, default batch. **B** adds `-b 4096 -ub 4096`.
- **B's N:** the lowest from 27 upwards that loads, reads a 64,680-token prompt, writes 256 tokens, and grows swap by no more than 256 MiB.
- **Speed:** blocks A, B, B, A, each a new server. In each block: one 4,096-token request thrown away, then 4,096 twice, 16,384 twice, 64,680 once. 256 tokens written.
  Each request starts with a different number, so nothing is reused. We report medians and the range.
- **Tool call:** B has to answer one request with a valid tool call.
- **Prediction:** B needs N = 28 to 30, reads 4,096 and 16,384 tokens at least 2.5x as fast as A, and writes no more than 8% slower than A.
- **Not tested:** a coding agent on this card. One card, one pair of setups, no significance claim.
