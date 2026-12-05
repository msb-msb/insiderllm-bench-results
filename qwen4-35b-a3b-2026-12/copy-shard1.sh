#!/bin/bash
# After dl3.sh verifies shard 1 on Tamanna: Tamanna -> Miu mirror (re-hash), then Miu -> Rushuna canonical LLM_repo with
# rsync --partial --append-verify (Rushuna's link is at 100 Mb/s), then re-hash on Rushuna. Runs on Miu.
set -uo pipefail
F=Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf; WANT=e726deb276e49404c7f4c9f9b095755f658504fc7a2debd81c23f50be45f7d76
M=/media/minotaur/Storage_Disk_1/LLM_repo/unsloth-Qwen4-35B-A3B-GGUF; R=/mnt/llmdata/LLM_repo/unsloth-Qwen4-35B-A3B-GGUF
until ssh tamanna 'grep -qE "ALL_DONE|MISMATCH|SHORT|GAVE UP" /mnt/models/qwen4-2026-12-04/dl3.log'; do sleep 30; done
ssh tamanna 'grep -q ALL_DONE /mnt/models/qwen4-2026-12-04/dl3.log' || { echo "dl3 FAILED; not copying"; exit 2; }
echo "tamanna->miu start $(date -Is)"
for t in 1 2 3 4 5; do rsync -a --partial --append-verify tamanna:/mnt/models/qwen4-2026-12-04/model/$F $M/ && break; sleep 30; done
got=$(sha256sum $M/$F | cut -d" " -f1); echo "miu $got"; [ "$got" = "$WANT" ] || { echo "MIU HASH MISMATCH"; exit 3; }
echo "miu->rushuna start $(date -Is)"
for t in $(seq 1 20); do rsync -a --partial --append-verify $M/$F rushuna:$R/ && break; echo "rsync retry $t $(date -Is)"; sleep 30; done
got=$(ssh rushuna "sha256sum $R/$F" | cut -d" " -f1); echo "rushuna $got"; [ "$got" = "$WANT" ] || { echo "RUSHUNA HASH MISMATCH"; exit 4; }
echo "COPY_DONE $(date -Is)"
