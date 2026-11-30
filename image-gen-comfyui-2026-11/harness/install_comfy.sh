#!/bin/bash
# Install the image-gen lock's pinned stack (G4) under ~/comfy-2026-11/. Same script on both rigs.
set -euo pipefail
export PATH=$HOME/.local/bin:$PATH
R=~/comfy-2026-11
cd $R
PY=$R/python/python/bin/python3
[ -d ComfyUI ] || git clone -q https://github.com/comfyanonymous/ComfyUI.git
cd ComfyUI && git fetch -q --tags && git checkout -q a277b5bf213e8a44fa34817b7770b54f86ef4cea && git describe --tags --exact-match HEAD || true
git rev-parse HEAD
cd $R
[ -d venv ] || uv venv -q --python $PY venv
. venv/bin/activate
python -V
uv pip install -q torch==2.14.1+cu130 torchvision==0.29.1+cu130 --index-url https://download.pytorch.org/whl/cu130
uv pip install -q -r ComfyUI/requirements.txt
cd ComfyUI/custom_nodes
[ -d ComfyUI-GGUF ] || git clone -q https://github.com/city96/ComfyUI-GGUF.git
cd ComfyUI-GGUF && git checkout -q 6ea2651e7df66d7585f6ffee804b20e92fb38b8a && git rev-parse HEAD
uv pip install -q -r requirements.txt
cd $R
python -c "import torch;print('torch',torch.__version__,'cuda',torch.version.cuda,torch.cuda.is_available(),torch.cuda.get_device_name(0))"
uv pip freeze > $R/pip-freeze.txt
echo INSTALL-DONE
