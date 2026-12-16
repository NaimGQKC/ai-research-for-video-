# Run MuseTalk 1.5 on ONE clip (video + audio) and log seconds + peak VRAM to a CSV.
# Usage:
#   powershell -ExecutionPolicy Bypass -File harness\windows\run_musetalk.ps1 -Video X.mp4 -Audio Y.wav -Name clip01 [-BboxShift 0] [-NoFp16]
# Output video: %USERPROFILE%\ai-video-work\runs\<Name>\...   Log row appended to runs\results.csv
param(
    [Parameter(Mandatory)][string]$Video,
    [Parameter(Mandatory)][string]$Audio,
    [Parameter(Mandatory)][string]$Name,
    [int]$BboxShift = 0,
    [switch]$NoFp16,
    [string]$Unet = "models\musetalkV15\unet.pth",   # other weights, e.g. a fine-tuned one
    [string]$Extra = ""   # extra MuseTalk flags as ONE string, e.g. -Extra '--parsing_mode raw'
)
$ErrorActionPreference = "Stop"
$work = Join-Path $env:USERPROFILE "ai-video-work"
$repo = Join-Path $work "MuseTalk"
$runs = Join-Path $work "runs"
$out  = Join-Path $runs $Name
New-Item -ItemType Directory -Force -Path $out | Out-Null
$conda = @(@("$env:USERPROFILE\anaconda3\Scripts\conda.exe","$env:USERPROFILE\miniconda3\Scripts\conda.exe") | Where-Object { Test-Path $_ })[0]
$Video = (Resolve-Path $Video).Path; $Audio = (Resolve-Path $Audio).Path
Set-Location $repo

$cfg = Join-Path $out "task.yaml"
"task_0:`n video_path: `"$($Video -replace '\\','/')`"`n audio_path: `"$($Audio -replace '\\','/')`"`n bbox_shift: $BboxShift" | Set-Content -Encoding ascii $cfg

$ffbin = Join-Path (Split-Path (Split-Path $conda)) "envs\musetalk\Library\bin"
if (-not (Test-Path (Join-Path $ffbin "ffmpeg.exe"))) { throw "ffmpeg not found in $ffbin" }
$vramCsv = Join-Path $out "vram.csv"
$smi = Start-Process nvidia-smi -ArgumentList "--query-gpu=memory.used --format=csv,noheader,nounits -l 1" -RedirectStandardOutput $vramCsv -PassThru -WindowStyle Hidden
$flags = @($Extra -split "\s+" | Where-Object { $_ }); if (-not $NoFp16) { $flags += "--use_float16" }  # NB: PowerShell vars are case-insensitive, do not name this $extra
$sw = [Diagnostics.Stopwatch]::StartNew()
& $conda run --no-capture-output -n musetalk python -m scripts.inference `
    --inference_config $cfg --result_dir $out `
    --unet_model_path $Unet --unet_config models\musetalkV15\musetalk.json `
    --version v15 --ffmpeg_path $ffbin @flags
$code = $LASTEXITCODE
$sw.Stop()
Stop-Process -Id $smi.Id -Force
$peak = (Get-Content $vramCsv | Where-Object { $_ -match '^\d+$' } | ForEach-Object { [int]$_ } | Measure-Object -Maximum).Maximum
$mode = if ($NoFp16) { "fp32" } else { "fp16" }
if ($Extra) { $mode += ":" + ($Extra -replace "\s+","=") }
$row = "$Name,$mode,$code,$([math]::Round($sw.Elapsed.TotalSeconds)),$peak"
$csv = Join-Path $runs "results.csv"
if (-not (Test-Path $csv)) { "name,mode,exit_code,seconds,peak_vram_mib" | Out-File -Encoding ascii $csv }
$row | Out-File -Append -Encoding ascii $csv
Write-Host "RESULT: $row"
