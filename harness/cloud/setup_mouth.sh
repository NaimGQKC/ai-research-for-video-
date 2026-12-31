#!/bin/bash
# Python for the mouth model on Linux with an NVIDIA card: the versions that run on Windows. No root needed (uv brings its own Python). Weights and LatentSync's code are not fetched here.
set -e
D=${1:-$HOME/videos-cloud}; mkdir -p $D/uv; cd $D/uv
if [ ! -x uv ]; then
  base=https://github.com/astral-sh/uv/releases/latest/download; a=uv-x86_64-unknown-linux-gnu.tar.gz
  curl -sSfL --retry 3 -o $a $base/$a; curl -sSfL --retry 3 -o $a.sha256 $base/$a.sha256; sha256sum -c $a.sha256; tar -xzf $a --strip-components=1
fi
export UV_PYTHON_INSTALL_DIR=$D/uv/python UV_CACHE_DIR=$D/uv/cache UV_HTTP_TIMEOUT=600   # NVIDIA's libraries are large and their server is slow
[ -x $D/env-mouth/bin/python ] || ./uv venv --python 3.10 $D/env-mouth
P=$D/env-mouth/bin/python
./uv pip install --python $P torch==2.4.1 torchvision==0.19.1 torchaudio==2.4.1 --index-url https://download.pytorch.org/whl/cu121
./uv pip install --python $P diffusers==0.32.2 transformers==4.48.0 mediapipe==0.10.18 numpy==1.26.4 opencv-python-headless==4.9.0.80 librosa==0.10.1 einops==0.7.0 omegaconf==2.3.0 decord==0.6.0 accelerate==0.26.1 safetensors==0.4.2 imageio==2.27.0 imageio-ffmpeg kornia==0.8.0 av==12.3.0 huggingface-hub==0.30.2 psutil ffmpeg-python==0.2.0 matplotlib==3.10.9 scipy==1.15.3 soundfile==0.14.0 packaging requests tqdm
ln -sf $($P -c "import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())") $D/env-mouth/bin/ffmpeg   # the model calls a program named ffmpeg
rm -rf $D/uv/cache
$P -c "import torch; print('torch', torch.__version__, 'card', torch.cuda.is_available())"
