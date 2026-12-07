#!/bin/bash
# Video-gen pre-reg, fill-in F1 rows 17 and 19-22: the five gated Lightricks/LTX-2.5 files.
# Run by MARK on Miu (a "!" command in the Claude session), after he has logged in on Tamanna (hf auth login).
# Step 1 runs on Tamanna under Mark's own HF login: hf download at the pinned commit into the staging dir on
#   /mnt/models, then sha256 of each file against F1. The token never leaves Tamanna and is never printed.
# Staging only (Mark, 2026-12-05): the five files stay on Tamanna until the ungated set has finished on Rushuna,
#   so the two never share Rushuna's 100 Mb/s link. Then, from Miu, no token involved:
#     python3 -I stream.py push-staged   (Tamanna staging -> Rushuna canonical, resumable, hashed on arrival + disk)
#     python3 -I stream.py mirror        (Rushuna canonical -> Miu mirror)
# hf download resumes on its own, so a rerun after an interruption picks up where it stopped.
set -euo pipefail
TAM=${TAMANNA_SSH:-tamanna}
HERE=$(cd "$(dirname "$0")" && pwd)

ssh -o ServerAliveInterval=30 "$TAM" 'bash -s' <<'REMOTE'
set -euo pipefail
REPO=Lightricks/LTX-2.5
REV=69ecadd4932572caf956135d41cbcdbd697aa442
STAGE=/mnt/models/video-gen-2026-12/staging/$REPO
HF=$(command -v hf || true)
[ -n "$HF" ] || { [ -x ~/comfy-2026-11/venv/bin/hf ] && HF=~/comfy-2026-11/venv/bin/hf; }
[ -n "$HF" ] || { echo "hf CLI not found on $(hostname) (PATH or ~/comfy-2026-11/venv/bin/hf)"; exit 2; }
"$HF" auth whoami >/dev/null 2>&1 || { echo "not logged in to HF on $(hostname): run  hf auth login  there first"; exit 2; }
mkdir -p "$STAGE"
"$HF" download "$REPO" --revision "$REV" --local-dir "$STAGE" \
  diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors \
  text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors \
  vae/ltx-2.5-video-vae-bf16.safetensors \
  vae/ltx-2.5-audio-vae-bf16.safetensors \
  latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors >/dev/null
cd "$STAGE"
sha256sum -c <<'SUMS'
c4279eeff115cbeaca494bd2183e7d768c38fe85a184dc6afbb7159157c44334  diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors
6ce688a0aa98a5fa36a9f1e6c3f42152a498cc2b53ee8c15674c64244f91487f  text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors
847e14ca7f3355debca0cea4eaa24ac0fbcdf0061da054ac89ca638a869ddba3  vae/ltx-2.5-video-vae-bf16.safetensors
c52733d37f6a7fb7949c3dc0fb468c6cb2169e4d836983a73babb9f0d54837a5  vae/ltx-2.5-audio-vae-bf16.safetensors
eb5a71fe4068ee87ccdb1c3aa635e547ca76bd2d30ae20ae889f2c325c0677e8  latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors
SUMS
echo "tamanna staging: 5/5 equal F1"
REMOTE

echo "Staged on Tamanna only. After the ungated set is done on Rushuna: python3 -I $HERE/stream.py push-staged"
