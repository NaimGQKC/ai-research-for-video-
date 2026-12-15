# Step 1 of the quality gate: install MuseTalk 1.5 on Windows and run its own demo once.
# UNTESTED by the author (no GPU or Windows where it was written). Commands come from the
# MuseTalk README. If a step fails, the log tells us where; send it back.
#
# Run:  powershell -ExecutionPolicy Bypass -File harness\windows\setup_musetalk.ps1
# Needs: ~15 GB free disk, internet, Windows 11, NVIDIA driver (nvidia-smi works).

$ErrorActionPreference = "Stop"
$work = Join-Path $env:USERPROFILE "ai-video-work"
New-Item -ItemType Directory -Force -Path $work | Out-Null
$log = Join-Path $work "setup_musetalk.log"
Start-Transcript -Path $log -Append | Out-Null

function Check($what) {
    if ($LASTEXITCODE -ne 0) { Write-Host "FAILED: $what (exit $LASTEXITCODE). Send me $log"; Stop-Transcript | Out-Null; exit 1 }
}

# --- 0. Pre-flight ---------------------------------------------------------
$freeGB = [math]::Round((Get-PSDrive C).Free / 1GB, 1)
Write-Host "Free disk on C: $freeGB GB"
if ($freeGB -lt 15) { Write-Host "Need at least 15 GB free. Free some space and rerun."; Stop-Transcript | Out-Null; exit 1 }
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv; Check "nvidia-smi"

# --- 1. Find (or install) conda ---------------------------------------------
function Find-Conda {
    $c = @("$env:USERPROFILE\miniconda3\Scripts\conda.exe", "$env:USERPROFILE\anaconda3\Scripts\conda.exe",
           "$env:LOCALAPPDATA\miniconda3\Scripts\conda.exe", "C:\ProgramData\miniconda3\Scripts\conda.exe",
           "C:\ProgramData\anaconda3\Scripts\conda.exe") | Where-Object { Test-Path $_ }
    if ($c) { return $c[0] }
    $g = Get-Command conda -ErrorAction SilentlyContinue
    if ($g) { return $g.Source }
    return $null
}
$conda = Find-Conda
if (-not $conda) {
    Write-Host "Installing Miniconda via winget..."
    winget install -e --id Anaconda.Miniconda3 --accept-source-agreements --accept-package-agreements
    $conda = Find-Conda
    if (-not $conda) { Write-Host "Miniconda installed but not found. Close PowerShell, reopen, rerun this script."; Stop-Transcript | Out-Null; exit 1 }
}
Write-Host "Using conda: $conda"

# --- 2. Get MuseTalk ----------------------------------------------------------
$repo = Join-Path $work "MuseTalk"
if (-not (Test-Path $repo)) { git clone https://github.com/TMElyralab/MuseTalk.git $repo; Check "git clone" }
Set-Location $repo

# --- 3. Python environment (conda-forge only, avoids the defaults-channel licence prompt)
& $conda create -y -n musetalk -c conda-forge --override-channels python=3.10 ffmpeg; Check "conda create"
function InEnv { & $conda run --no-capture-output -n musetalk @args; Check ($args -join " ") }

InEnv pip install torch==2.0.1 torchvision==0.15.2 torchaudio==2.0.2 --index-url https://download.pytorch.org/whl/cu118
InEnv pip install -r requirements.txt
InEnv pip install --no-cache-dir -U openmim
InEnv mim install mmengine
InEnv mim install "mmcv==2.0.1"        # most likely step to fail on Windows
InEnv mim install "mmdet==3.1.0"
InEnv mim install "mmpose==1.1.0"

# --- 4. Weights ---------------------------------------------------------------
cmd /c download_weights.bat; Check "download_weights.bat"

# --- 5. Check the GPU is visible to PyTorch ------------------------------------
InEnv python -c "import torch; print('cuda:', torch.cuda.is_available(), torch.cuda.get_device_name(0))"

# --- 6. Run MuseTalk's own demo once, timing it and recording peak VRAM ---------
$ffbin = & $conda run -n musetalk python -c "import os,sys; print(os.path.join(sys.prefix,'Library','bin'))"
$vramCsv = Join-Path $work "vram.csv"
$smi = Start-Process nvidia-smi -ArgumentList "--query-gpu=memory.used --format=csv,noheader,nounits -l 1" -RedirectStandardOutput $vramCsv -PassThru -WindowStyle Hidden
$sw = [Diagnostics.Stopwatch]::StartNew()
& $conda run --no-capture-output -n musetalk python -m scripts.inference `
    --inference_config configs\inference\test.yaml --result_dir results\test `
    --unet_model_path models\musetalkV15\unet.pth --unet_config models\musetalkV15\musetalk.json `
    --version v15 --ffmpeg_path "$ffbin"
$code = $LASTEXITCODE
$sw.Stop()
Stop-Process -Id $smi.Id -Force
$peak = (Get-Content $vramCsv | ForEach-Object { [int]$_ } | Measure-Object -Maximum).Maximum

$summary = "demo exit code: $code | seconds: $([math]::Round($sw.Elapsed.TotalSeconds)) | peak VRAM MiB: $peak"
Write-Host $summary
$summary | Out-File (Join-Path $work "musetalk_demo_result.txt")
Write-Host "Output video(s) are under: $repo\results\test"
Write-Host "Send me: the line above, and the file $log"
Stop-Transcript | Out-Null
