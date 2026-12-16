# Run LatentSync 1.5 on ONE clip, log seconds + peak VRAM to runs\results.csv.
# Usage: powershell -ExecutionPolicy Bypass -File harness\windows\run_latentsync.ps1 -Video X.mp4 -Audio Y.wav -Name ls_s02 [-Steps 20] [-Guidance 1.5]
param([Parameter(Mandatory)][string]$Video, [Parameter(Mandatory)][string]$Audio, [Parameter(Mandatory)][string]$Name,
      [int]$Steps = 20, [double]$Guidance = 1.5)
$ErrorActionPreference = "Stop"
$work = Join-Path $env:USERPROFILE "ai-video-work"; $repo = Join-Path $work "LatentSync"
$out = Join-Path $work "runs\$Name"; New-Item -ItemType Directory -Force -Path $out | Out-Null
$conda = @(@("$env:USERPROFILE\anaconda3\Scripts\conda.exe","$env:USERPROFILE\miniconda3\Scripts\conda.exe") | Where-Object { Test-Path $_ })[0]
$Video = (Resolve-Path $Video).Path; $Audio = (Resolve-Path $Audio).Path
$env:PATH = (Join-Path (Split-Path (Split-Path $conda)) "envs\latentsync\Library\bin") + ";" + $env:PATH   # ffmpeg
Set-Location $repo
$vram = Join-Path $out "vram.csv"
$smi = Start-Process nvidia-smi -ArgumentList "--query-gpu=memory.used --format=csv,noheader,nounits -l 1" -RedirectStandardOutput $vram -PassThru -WindowStyle Hidden
$sw = [Diagnostics.Stopwatch]::StartNew()
& $conda run --no-capture-output -n latentsync python -m scripts.inference --unet_config_path configs/unet/stage2.yaml `
    --inference_ckpt_path checkpoints/latentsync_unet.pt --inference_steps $Steps --guidance_scale $Guidance `
    --video_path $Video --audio_path $Audio --video_out_path (Join-Path $out "out.mp4")
$code = $LASTEXITCODE; $sw.Stop(); Stop-Process -Id $smi.Id -Force
$peak = (Get-Content $vram | Where-Object { $_ -match '^\d+$' } | ForEach-Object { [int]$_ } | Measure-Object -Maximum).Maximum
$row = "$Name,latentsync15:steps=$Steps,$code,$([math]::Round($sw.Elapsed.TotalSeconds)),$peak"
$csv = Join-Path $work "runs\results.csv"; $row | Out-File -Append -Encoding ascii $csv
Write-Host "RESULT: $row"
