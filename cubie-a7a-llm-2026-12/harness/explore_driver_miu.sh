#!/bin/bash
# EXPLORATORY, NOT PRE-REGISTERED. Driver on Miu: waits for chain.sh, frees card space (Mark OK 2026-12-22),
# copies + hashes the Qwen 4 UD-IQ1_S shards, runs explore_qwen4_iq1s.sh, then deletes the Qwen 4 copies.
set -uo pipefail
C=radxa@192.168.x.x; R=/media/minotaur/Storage_Disk_1/LLM_repo; LOG=${LOG:?}
log() { echo "$(date -Is) $*" >> $LOG; }
until ssh -o BatchMode=yes -o ConnectTimeout=10 $C 'grep -q CHAIN_DONE ~/bench/cells/chain.log 2>/dev/null'; do sleep 120; done; log "chain.sh done"
ssh -o BatchMode=yes $C 'cd ~/bench/models && rm -v google_gemma-4-E4B-it-Q3_K_M.gguf google_gemma-4-E4B-it-IQ3_M.gguf google_gemma-4-E4B-it-IQ3_XS.gguf google_gemma-4-E4B-it-IQ2_M.gguf; df -h / | tail -1' >> $LOG 2>&1
ssh -o BatchMode=yes $C 'mkdir -p ~/bench/models/qwen4'
scp -q $R/unsloth-Qwen4-35B-A3B-GGUF-400b9113/Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf $C:bench/models/qwen4/ && \
scp -q $R/unsloth-Qwen4-35B-A3B-GGUF/Qwen4-35B-A3B-UD-Q4_K_M-00002-of-00002.gguf $C:bench/models/qwen4/Qwen4-35B-A3B-UD-IQ1_S-00002-of-00002.gguf || { log "copy FAILED"; exit 1; }
log "copied"
ssh -o BatchMode=yes $C 'cd ~/bench/models/qwen4 && sha256sum *.gguf' >> $LOG 2>&1
ok=$(ssh -o BatchMode=yes $C 'cd ~/bench/models/qwen4 && sha256sum *.gguf' | awk '($1=="4356054864a5999aabbf931e13198f0c05bc3e9a65f95ab625caa412a2ce25ee"&&$2~/00001/)||($1=="419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4"&&$2~/00002/){n++}END{print n+0}')
if [ "$ok" = 2 ]; then log "hashes OK (both match README values)"; ssh -o BatchMode=yes $C 'cd ~/bench && ./explore_qwen4_iq1s.sh' >> $LOG 2>&1; log "run finished"
else log "HASH MISMATCH, run not started"; fi
ssh -o BatchMode=yes $C 'rm -v ~/bench/models/qwen4/*.gguf && rmdir ~/bench/models/qwen4; df -h / | tail -1' >> $LOG 2>&1; log "Qwen 4 copies deleted from the card"
log "DRIVER_DONE"
