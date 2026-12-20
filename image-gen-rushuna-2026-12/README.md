# Krea 2 Turbo, MOSS-Image and Qwen-Image-2.1-Turbo on Rushuna (RTX 3060 12 GB), 2026-12-18 PT

Pre-registration: `image-gen-rushuna-krea2-moss-qwenturbo-2026-12.md`, locked 2026-12-18 16:23 PT (`6aedd2e2`), with fill-ins
F1-F3 before the first arm. ComfyUI v0.46.0 (`a277b5bf`), ComfyUI-GGUF `6ea2651e`, torch 2.14.1+cu130, driver 580.196.07,
170 W. 1024x1024, batch 1, one prompt, three scored seeds per arm. Queue 01:21:32-01:46:53 UTC 2026-12-19, in the locked
order. Ollama stopped throughout. No arm was void and none was re-run.

| Arm | Model and settings | s/image (median) | Scored runs | First image, cold | Peak MiB | Predicted | Result |
|---|---|---:|---|---:|---:|---|---|
| Z | Z-Image-Turbo bf16, 8 steps (bridge) | 19.4 | 19.357, 19.369, 19.389 | 184.6 | 11,663 | 17.5-21.3 | hit |
| K-GG | Krea 2 Turbo Q4_K_M (byteshape 4.93 bpw), 8 steps, CFG 1 | 50.3 | 50.445, 50.259, 50.254 | 141.7 | 10,609 | 20-60 | hit |
| M | MOSS-Image-SFT int8, 25 steps, CFG 2.5 | 39.4 | 39.393, 39.446, 39.452 | 130.2 | 10,881 | 50-180 | **miss** (faster) |
| Q-GG | Qwen-Image-2.1-Turbo Q4_K_M, 8 steps, CFG 1 | 27.5 | 27.458, 27.505, 27.539 | 124.3 | 11,575 | 12-45 | hit |
| Q-PE | Q-GG plus the 9B prompt enhancer (w4a8) | 87.1 | 89.803, 85.509, 87.147 | 160.6 | 11,631 | Q-GG + 5-40 (32.5-67.5) | **miss** (slower: + 59.6) |

Scored swap-in 0 MiB (Q-PE 0.3), PCIe gen 3 x16 in every arm, widest spread 3.0% of the median (Q-PE).

- **Bridge:** Z is 19.369 s against 19.362 s on 2026-12-01, with the same mean pixel value on all four images. The PNG hashes
  differ; the files embed the workflow and filename prefix, which changed, and the pixels were not compared one by one.
- **Load:** K-GG's and Q-GG's transformers loaded completely (7,723 and 4,197 MB): both load predictions hit and **R-C3
  holds**. ComfyUI then moved about 0.9 GB of K-GG's transformer out for each VAE decode. M has no "completely" line (F2):
  5,162 MB staged, not scored.
- **Scored runs repeat the prompt** in Z, K-GG, M and Q-GG, so the text encoder's output is cached after the first image. A new
  prompt costs more than the median. Q-PE rewrites the prompt each run, so its figure includes the rewrite and the encoding.
- **Where Q-PE's time goes** (first scored run, 89.8 s, from its log): about 9 s generating 360 tokens, 25 s sampling, and the
  remaining 55 s or so (by subtraction) loading, unloading, encoding and decoding.
- **Template defaults:** Krea's and MOSS's templates also run a prompt rewriter by default. It was off here (F2).
- **By eye:** all 15 scored images show the prompt's subject with no broken output (`contact-sheet-scored.png`). Not a quality
  comparison: one prompt, three seeds.
- **Files:** 13 of 13 match the table before the first arm and after the last (`prep/rehash-before.jsonl`, `prep/rehash-after.jsonl`).

Images stay on Rushuna (`~/comfy-2026-11/ComfyUI/output/<arm>/`); sha256 in `rushuna-2026-12-18/outputs-sha256.txt`.
