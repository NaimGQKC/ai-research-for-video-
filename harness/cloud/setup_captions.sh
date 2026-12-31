#!/bin/bash
# The headless browser that draws the captions and graphics, on Linux without root: Google's "chrome-headless-shell" and the three system libraries Ubuntu lacks.
set -e
D=${1:-$HOME/videos-cloud}/browser; mkdir -p $D/deb $D/libs; cd $D
if [ ! -x chrome-headless-shell-linux64/chrome-headless-shell ]; then
  url=$(curl -sSfL https://googlechromelabs.github.io/chrome-for-testing/last-known-good-versions-with-downloads.json | python3 -c "import json,sys; print(next(x['url'] for x in json.load(sys.stdin)['channels']['Stable']['downloads']['chrome-headless-shell'] if x['platform']=='linux64'))")
  curl -sSfL --retry 3 -o shell.zip "$url"; python3 -c "import zipfile; zipfile.ZipFile('shell.zip').extractall('.')"; chmod +x chrome-headless-shell-linux64/*; rm shell.zip
fi
missing=$(ldd chrome-headless-shell-linux64/chrome-headless-shell | grep -c "not found" || true)
if [ "$missing" != 0 ] && [ ! -e libs/usr ]; then
  # the package list, fetched into our own folder: updating the system's one needs root
  mkdir -p apt/lists/partial apt/cache; A="-o Dir::State::Lists=$D/apt/lists -o Dir::Cache=$D/apt/cache -o Debug::NoLocking=true"
  apt-get $A -qq update
  (cd deb && apt-get $A -qq download libnss3 libnspr4 libasound2t64)
  for f in deb/*.deb; do dpkg -x $f libs; done
fi
printf '#!/bin/sh\nLD_LIBRARY_PATH=%s exec %s "$@"\n' $D/libs/usr/lib/x86_64-linux-gnu $D/chrome-headless-shell-linux64/chrome-headless-shell > $D/browser.sh; chmod +x $D/browser.sh
$D/browser.sh --version

# ffmpeg and ffprobe: a ready-made build with the H.264 encoder (GPL; used on the server, not handed to anybody)
F=${1:-$HOME/videos-cloud}/ffmpeg
if [ ! -x $F/bin/ffprobe ]; then
  mkdir -p $F; cd $F; base=https://github.com/BtbN/FFmpeg-Builds/releases/download/latest; a=ffmpeg-n8.1-latest-linux64-gpl-8.1.tar.xz
  curl -sSfL --retry 3 -o $a $base/$a; curl -sSfL --retry 3 $base/checksums.sha256 | grep " $a\$" | sha256sum -c; tar -xJf $a --strip-components=1; rm $a
fi
$F/bin/ffprobe -version | head -1
