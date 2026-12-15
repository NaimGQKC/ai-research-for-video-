# Run MuseTalk on all 10 test sentences with one face clip. Skips clips already done.
# Usage: powershell -ExecutionPolicy Bypass -File harness\windows\run_testset.ps1 [-Face path] [-Tag mt15_fp16]
param([string]$Face = "$env:USERPROFILE\ai-video-work\testset\face.mp4", [string]$Tag = "mt15")
$work = Join-Path $env:USERPROFILE "ai-video-work"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
foreach ($wav in Get-ChildItem "$work\testset\audio\s*.wav" | Sort-Object Name) {
    $name = "$Tag`_$($wav.BaseName)"
    if (Get-ChildItem "$work\runs\$name" -Recurse -Filter *.mp4 -ErrorAction SilentlyContinue) { Write-Host "skip $name"; continue }
    & powershell -ExecutionPolicy Bypass -File "$here\run_musetalk.ps1" -Video $Face -Audio $wav.FullName -Name $name
}
