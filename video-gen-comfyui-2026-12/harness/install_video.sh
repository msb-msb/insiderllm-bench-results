#!/bin/bash
# Video-gen pre-reg G4 install under ~/video-2026-12/. Same script on both rigs.
#   Tamanna: ~/video-2026-12 is a symlink to /mnt/models/video-2026-12 (G3: nothing is written to Tamanna's /).
#   Rushuna: ~/video-2026-12 on / (G4: venv on /, about 7 GB); the uv cache goes on the HDD.
# Python: CPython 3.13.18, the python-build-standalone 20261110 build the image-gen lock checked against the
# release's SHA256SUMS, already unpacked at ~/comfy-2026-11/python on both rigs (version checked below).
set -euo pipefail
export PATH=$HOME/.local/bin:$PATH
host=$(hostname)
case "$host" in
  Tamanna) mkdir -p /mnt/models/video-2026-12; [ -e ~/video-2026-12 ] || ln -s /mnt/models/video-2026-12 ~/video-2026-12
           export UV_CACHE_DIR=/mnt/models/video-2026-12/.uv-cache ;;
  rushuna) mkdir -p ~/video-2026-12; export UV_CACHE_DIR=/mnt/llmdata/transfer/uv-cache ;;
  *) echo "unknown host $host"; exit 2 ;;
esac
R=~/video-2026-12
PY=~/comfy-2026-11/python/python/bin/python3
"$PY" -c 'import sys; assert sys.version_info[:3] == (3, 13, 18), sys.version; print("python", sys.version.split()[0])'
cd $R
[ -d ComfyUI ] || git clone -q https://github.com/comfyanonymous/ComfyUI.git
cd ComfyUI && git fetch -q --tags && git checkout -q 4ff9e8438fef74e5953a852e9ce22b738f0c837a
echo "ComfyUI $(git rev-parse HEAD) $(git describe --tags --exact-match HEAD 2>/dev/null || echo no-tag)"
cd $R
[ -d venv ] || uv venv -q --python "$PY" venv
. venv/bin/activate
# diffusers: FramePackWrapper (a0eeaa69) imports diffusers.models.normalization.LayerNorm, which diffusers 0.43.0
# (2026-11-12, what an unpinned install pulls) removed. 0.42.1 is the newest release that still has it and accepts
# huggingface-hub <3.0; 0.36.0-0.39.0 need hub <2.0, which breaks v0.47.0's transformers 5.27 (needs hub >=2.4).
printf 'torch==2.14.1+cu130\ntorchvision==0.29.1+cu130\ndiffusers==0.42.1\n' > $R/constraints.txt
uv pip install -q torch==2.14.1+cu130 torchvision==0.29.1+cu130 --index-url https://download.pytorch.org/whl/cu130
uv pip install -q -r ComfyUI/requirements.txt -c $R/constraints.txt
cd ComfyUI/custom_nodes
[ -d ComfyUI-GGUF ] || git clone -q https://github.com/city96/ComfyUI-GGUF.git
(cd ComfyUI-GGUF && git checkout -q 6ea2651e7df66d7585f6ffee804b20e92fb38b8a && echo "ComfyUI-GGUF $(git rev-parse HEAD)")
uv pip install -q -r ComfyUI-GGUF/requirements.txt -c $R/constraints.txt
[ -d ComfyUI-FramePackWrapper ] || git clone -q https://github.com/kijai/ComfyUI-FramePackWrapper.git
(cd ComfyUI-FramePackWrapper && git checkout -q a0eeaa6993e835e158062cfa1c436a19ab332b2c && echo "FramePackWrapper $(git rev-parse HEAD)")
uv pip install -q -r ComfyUI-FramePackWrapper/requirements.txt -c $R/constraints.txt
uv pip install -q diffusers==0.42.1 "huggingface-hub>=2.4,<3.0" -c $R/constraints.txt
cd $R
python -c "import torch;print('torch',torch.__version__,'cuda',torch.version.cuda,torch.cuda.is_available(),torch.cuda.get_device_name(0))"
python -c "import gguf; print('gguf', gguf.__version__ if hasattr(gguf,'__version__') else 'present')" || true
python -c "from diffusers.models.normalization import LayerNorm; import diffusers, huggingface_hub, transformers; print('diffusers', diffusers.__version__, 'hub', huggingface_hub.__version__, 'transformers', transformers.__version__)"
uv pip freeze > $R/pip-freeze.txt
grep -iE '^(comfyui-workflow-templates|comfyui-frontend-package|torch|torchvision|gguf|av|diffusers|huggingface-hub|transformers)==' $R/pip-freeze.txt
du -sh $R/venv
echo INSTALL-DONE
