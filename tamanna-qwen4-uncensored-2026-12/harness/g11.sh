#!/bin/bash
# G11 steps 2-4 for one file: vet_gguf (prints the sha256 too) and per-tensor hashes. Usage: g11.sh TAG FILE
M=/mnt/models/qwen4-unc-2026-12; T=$1; F=$(readlink -f $2)
PYTHONPATH=$M/pylib-vet python3 $M/harness/vet_gguf.py "$F" > $M/vet/$T.txt 2>&1; echo "rc=$?" >> $M/vet/$T.txt
python3 $M/harness/tensor_hashes.py "$F" --out $M/lineage/$T.json > /dev/null 2>&1; echo "$T vet $(tail -1 $M/vet/$T.txt) tensors rc=$? $(date -Is)" >> $M/g11.log
