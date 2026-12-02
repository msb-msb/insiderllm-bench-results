#!/bin/bash
# Getting-started page commands, run verbatim (2026-12-02). Logs every step with timestamps.
set -euo pipefail
cd ~/quickstart-2026-12-02
echo "== $(date -u +%FT%TZ) clone"
git clone https://github.com/Comfy-Org/ComfyUI.git
cd ComfyUI
git log -1 --format="commit %H %cI"
echo "== $(date -u +%FT%TZ) venv"
python3 -m venv venv
source venv/bin/activate
python --version
echo "== $(date -u +%FT%TZ) torch"
pip install torch torchvision torchaudio --extra-index-url https://download.pytorch.org/whl/cu130
echo "== $(date -u +%FT%TZ) requirements"
pip install -r requirements.txt
python -c "import torch;print(\"torch\",torch.__version__,\"cuda\",torch.version.cuda,torch.cuda.is_available(),torch.cuda.get_device_name(0))"
pip freeze > ../pip-freeze.txt
du -sh venv
echo "== $(date -u +%FT%TZ) done"
