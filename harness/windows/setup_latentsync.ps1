# Install LatentSync 1.5 (code pinned to the last 1.5 commit, 50c22f1) in its own conda env "latentsync".
# Run:  powershell -ExecutionPolicy Bypass -File harness\windows\setup_latentsync.ps1
$ErrorActionPreference = "Stop"
$work = Join-Path $env:USERPROFILE "ai-video-work"
$log = Join-Path $work "setup_latentsync.log"; Start-Transcript -Path $log -Append | Out-Null
$conda = @(@("$env:USERPROFILE\anaconda3\Scripts\conda.exe","$env:USERPROFILE\miniconda3\Scripts\conda.exe") | Where-Object { Test-Path $_ })[0]
function Check($what) { if ($LASTEXITCODE -ne 0) { Write-Host "FAILED: $what (exit $LASTEXITCODE)"; Stop-Transcript | Out-Null; exit 1 } }
$repo = Join-Path $work "LatentSync"
if (-not (Test-Path $repo)) { git clone https://github.com/bytedance/LatentSync.git $repo; Check "git clone" }
Set-Location $repo; git checkout -q 50c22f1; Check "git checkout 1.5"
if (-not ((& $conda env list) -match '(^|\s)latentsync(\s|$)')) {
    & $conda create -y -n latentsync -c conda-forge --override-channels python=3.10.13 ffmpeg; Check "conda create"
}
function InEnv { & $conda run --no-capture-output -n latentsync @args; Check ($args -join " ") }
# av 11.0.0 has no Windows wheel (needs a C++ compiler); 12.3.0 does.
# mediapipe 0.10.11 is gone from PyPI for Windows; 0.10.18 is the oldest left and still has the face-mesh API
(Get-Content requirements.txt) -replace 'mediapipe==0.10.11','mediapipe==0.10.18' -replace 'av==11.0.0','av==12.3.0' | Set-Content -Encoding ascii requirements.win.txt
InEnv pip install --no-cache-dir -r requirements.win.txt
InEnv pip install --no-cache-dir "numpy==1.26.4"      # keep numpy 1 after mediapipe
# Weights, one file at a time from the 1.5 repo
InEnv python -c "from huggingface_hub import list_repo_files; print('\n'.join(f for f in list_repo_files('ByteDance/LatentSync-1.5') if not f.startswith('.git') and f != 'README.md'))" | Out-File -Encoding ascii "$work\ls15_files.txt"
Get-Content "$work\ls15_files.txt"
foreach ($f in (Get-Content "$work\ls15_files.txt" | Where-Object { $_.Trim() })) {
    if (-not (Test-Path "checkpoints\$f")) { InEnv huggingface-cli download ByteDance/LatentSync-1.5 $f --local-dir checkpoints }
}
# Auxiliary models normally linked into the torch cache (symlinks need admin on Windows, so copy)
$hub = Join-Path $env:USERPROFILE ".cache\torch\hub\checkpoints"; New-Item -ItemType Directory -Force -Path $hub | Out-Null
foreach ($a in "2DFAN4-cd938726ad.zip","s3fd-619a316812.pth","vgg16-397923af.pth") { Copy-Item "checkpoints\auxiliary\$a" $hub -Force }
# LatentSync only uses fp16 on compute capability > 7; Turing (2080 Super) is 7.5 and fp16 works fine, so allow >= 7
(Get-Content scripts\inference.py) -replace "get_device_capability\(\)\[0\] > 7","get_device_capability()[0] >= 7" | Set-Content -Encoding utf8 scripts\inference.py
# The code locks attention to FlashAttention only (needs Ampere+). Allow the memory-efficient/math backends too (work on Turing).
foreach ($f in "latentsync\models\attention.py","latentsync\models\motion_module.py") {
    (Get-Content $f) -replace "sdpa_kernel\(SDPBackend\.FLASH_ATTENTION\)","sdpa_kernel([SDPBackend.FLASH_ATTENTION, SDPBackend.EFFICIENT_ATTENTION, SDPBackend.MATH])" | Set-Content -Encoding utf8 $f
}
InEnv python -c "import torch; print('cuda:', torch.cuda.is_available(), torch.cuda.get_device_name(0))"
Write-Host "SETUP DONE"
Stop-Transcript | Out-Null
