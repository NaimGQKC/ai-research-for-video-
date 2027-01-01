#!/bin/bash
# What the whole video maker needs on Linux on top of setup_mouth.sh and setup_captions.sh: one Python for every step (Windows has two).
set -e
D=${1:-$HOME/videos-cloud}; export UV_PYTHON_INSTALL_DIR=$D/uv/python UV_CACHE_DIR=$D/uv/cache UV_HTTP_TIMEOUT=600
$D/uv/uv pip install --python $D/env-mouth/bin/python "setuptools<70" "mcp<2" boto3 onnxruntime==1.21.0   # librosa 0.10.1 still asks for pkg_resources, which newer setuptools no longer has; mcp 2 renamed what server.py imports
rm -rf $D/uv/cache
$D/env-mouth/bin/python -c "import librosa, transformers, mediapipe, mcp, boto3, cv2, scipy; print('engine ok', librosa.__version__, transformers.__version__)"
