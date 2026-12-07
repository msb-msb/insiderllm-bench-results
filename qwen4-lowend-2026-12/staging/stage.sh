#!/bin/bash
# stage.sh HOST FILE... : rsync verified Miu copies to HOST:~/bench/qwen4-lowend/, then sha256 -c on HOST against the repo values
H=$1; shift; S=$HOME/bench-models/qwen4-lowend-2026-12
ssh $H 'mkdir -p ~/bench/qwen4-lowend'
echo "$(date -Is) $H start: $*"
for f in "$@"; do rsync -a --inplace "$S/$f" "$H:bench/qwen4-lowend/" || echo "RSYNC_FAIL $H $f"; done
grep -F -f <(printf '%s\n' "$@") $S/SHA256SUMS.repo | ssh $H 'cd ~/bench/qwen4-lowend && cat > SHA256SUMS.staged && ln -sf Qwen4-35B-A3B-UD-Q4_K_M-00002-of-00002.gguf Qwen4-35B-A3B-UD-IQ1_S-00002-of-00002.gguf && sha256sum -c SHA256SUMS.staged && echo STAGE_VERIFIED || echo STAGE_HASH_MISMATCH; df -h / | tail -1'
echo "$(date -Is) $H done"
