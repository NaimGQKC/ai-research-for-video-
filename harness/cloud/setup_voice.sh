#!/bin/bash
# The voice program for Linux with an NVIDIA card: the same version as on Windows (audio.cpp 0.9.8, ready-made), into ~/videos-cloud/audio. No root needed.
set -e
D=${1:-$HOME/videos-cloud}; mkdir -p $D/audio/dl; cd $D/audio/dl
base=https://github.com/0xShug0/audio.cpp/releases/download/v0.9.8
A=audio-v0.9.8-bin-ubuntu-x64-cuda12.8-colab.tar.gz; B=audio-v0.9.8-cudart-ubuntu-x64-cuda12.8.tar.gz
for f in $A $B; do [ -f $f ] || curl -sSfL --retry 3 -o $f $base/$f; done
printf '%s  %s\n' 412fd386ad79e722378edd07d6227682bcff096834e11aefa9227c11c75fac6d $A 56dd1dbc08d0da2b6455234c5940bf422fda0b107bcc9e2978d840507b37d158 $B | sha256sum -c
for f in $A $B; do tar -xzf $f -C ..; done
# one library is in neither archive: NVIDIA's libnccl, taken from NVIDIA's own package on PyPI, checksum checked
python3 - $D/audio <<'PY'
import hashlib, io, json, os, sys, urllib.request, zipfile
os.chdir(sys.argv[1])
if not os.path.exists("libnccl.so.2"):
    J = json.load(urllib.request.urlopen("https://pypi.org/pypi/nvidia-nccl-cu12/2.27.7/json", timeout=60)); f = next(u for u in J["urls"] if "x86_64" in u["filename"])
    b = urllib.request.urlopen(f["url"], timeout=900).read(); assert hashlib.sha256(b).hexdigest() == f["digests"]["sha256"], "checksum"
    z = zipfile.ZipFile(io.BytesIO(b)); n = next(x for x in z.namelist() if x.endswith("libnccl.so.2")); open("libnccl.so.2", "wb").write(z.read(n))
PY
echo "voice program ready in $D/audio (start it with LD_LIBRARY_PATH=$D/audio)"
