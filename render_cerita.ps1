$ErrorActionPreference = "Stop"
$BASE_DIR = "C:\Users\Lenovo\Projects\animasi-ai-mang-kecon"
$REM_DIR = "$BASE_DIR\remotion-studio"
$TS = Get-Date -Format "yyyyMMdd_HHmmss"
$OUT_MP4 = "$BASE_DIR\render\mang_kecon_$TS.mp4"

Write-Host "[1/3] Menghasilkan suara narasi TTS & subtitle SRT dari narasi.txt..." -ForegroundColor Cyan
& "$BASE_DIR\.venv\Scripts\python.exe" "$BASE_DIR\scripts\generate_audio.py"
if ($LASTEXITCODE -ne 0) { throw "Gagal membuat audio narasi." }

Write-Host "[2/3] Menyinkronkan subtitle & pembagian topik ke Remotion..." -ForegroundColor Cyan
& "$BASE_DIR\.venv\Scripts\python.exe" "$BASE_DIR\scripts\sync_remotion_story.py"
if ($LASTEXITCODE -ne 0) { throw "Gagal menyinkronkan data cerita." }

Write-Host "[3/3] Merender video animasi smooth dengan Remotion..." -ForegroundColor Cyan
Push-Location $REM_DIR
npx remotion render src/index.ts MangKeconStory "$OUT_MP4"
if ($LASTEXITCODE -ne 0) { Pop-Location; throw "Gagal merender video Remotion." }
Pop-Location

Write-Host "`n[SELESAI] Video berhasil dibuat di: $OUT_MP4" -ForegroundColor Green