#!/bin/bash
# Exploratory 2026-12-07: updated Qwen4 MTP weights (Qwen e45bb952 -> Unsloth re-quant, repo rev 400b9113).
# New Q8_0 head downloaded; shard 1 COPIES (Q4, IQ1_S) patched with Unsloth's graft_mtp.py (only blk.40 bytes); all hashed
# against the values Unsloth publishes at 400b9113. The 12-04 files in model/ and model-iq1s/ are not modified.
set -euo pipefail
B=/mnt/models/qwen4-2026-12-04; N=$B/model-mtp1207; REV=400b9113d44de8dfb8541a690aebbeaf8f597d3b
HF=https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/$REV
export TMPDIR=/mnt/models/tmp; mkdir -p $N $TMPDIR; cd $N
if [ ! -x $B/venv-hf/bin/python ]; then
  python3 -m venv --without-pip $B/venv-hf
  curl -fsSL https://bootstrap.pypa.io/get-pip.py -o $TMPDIR/get-pip.py && $B/venv-hf/bin/python $TMPDIR/get-pip.py -q
  $B/venv-hf/bin/pip install -q huggingface_hub
fi
$B/venv-hf/bin/pip freeze | grep -i huggingface
curl -fsSL "$HF/MTP/graft_mtp.py" -o graft_mtp.py
echo "20478a02640393983704d49d9c175120a9557f78  graft_mtp.py (git blob sha1)"; git hash-object graft_mtp.py
echo "$(date -Is) download head"
curl -fsSL --retry 5 -C - "$HF/MTP/mtp-Qwen4-35B-A3B-Q8_0.gguf" -o mtp-Qwen4-35B-A3B-Q8_0.gguf
echo "$(date -Is) copy shard 1s"
cp --reflink=auto $B/model/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf .
cp --reflink=auto $B/model-iq1s/Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf .
ln -sf ../model/Qwen4-35B-A3B-UD-Q4_K_M-00002-of-00002.gguf Qwen4-35B-A3B-UD-Q4_K_M-00002-of-00002.gguf
ln -sf ../model/Qwen4-35B-A3B-UD-Q4_K_M-00002-of-00002.gguf Qwen4-35B-A3B-UD-IQ1_S-00002-of-00002.gguf
cat > SHA256SUMS.old-check <<H
e726deb276e49404c7f4c9f9b095755f658504fc7a2debd81c23f50be45f7d76  Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf
83f6df72874c45d9340bb44a4de493a20484422035cb1c9b25cbf36d807a9a96  Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf
H
sha256sum -c SHA256SUMS.old-check
echo "$(date -Is) graft"
$B/venv-hf/bin/python graft_mtp.py Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf
cat > SHA256SUMS <<H
d37d19099ff3c2eebc58c0bea9e0919fb4a1a4697d61e6081660762489b5f433  Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf
4356054864a5999aabbf931e13198f0c05bc3e9a65f95ab625caa412a2ce25ee  Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf
09ee7bbed8eb6e8108c4d5eadbfb34f24e899a74ebae65a6675e7b0d660d7cf6  mtp-Qwen4-35B-A3B-Q8_0.gguf
419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4  Qwen4-35B-A3B-UD-Q4_K_M-00002-of-00002.gguf
H
sha256sum -c SHA256SUMS && echo PREP_VERIFIED
echo "$(date -Is) done"
