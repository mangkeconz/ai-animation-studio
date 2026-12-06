$pythonVenv = "C:\Users\Lenovo\Projects\animasi-ai-mang-kecon\.venv\Scripts\python.exe"
$tempDir = "C:\Users\Lenovo\Projects\animasi-ai-mang-kecon\render\temp"
$renderDir = "C:\Users\Lenovo\Projects\animasi-ai-mang-kecon\render"

if (Test-Path $tempDir) { Remove-Item -Path "$tempDir\*" -Force -Recurse }
New-Item -ItemType Directory -Force -Path $tempDir | Out-Null

Write-Host "[1/3] Membuat audio narasi & subtitle SRT dari naskah.txt..." -ForegroundColor Cyan
& $pythonVenv "scripts\generate_audio.py"

Write-Host "[2/3] Merakit animasi Mang Kecon + Kartu UI + Subtitle Karaoke..." -ForegroundColor Cyan
& $pythonVenv "scripts\render_storyboard_frames.py"

Write-Host "[3/3] Menggabungkan seluruh frame + audio menjadi 1 MP4 final..." -ForegroundColor Cyan
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$finalMp4 = "$renderDir\mang_kecon_$timestamp.mp4"
$ffmpegExe = & $pythonVenv -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"

& $ffmpegExe -y -framerate 30 -i "$tempDir\frame_%04d.jpg" -i "audio\narasi.mp3" -c:v libx264 -pix_fmt yuv420p -crf 20 -c:a aac -b:a 192k -shortest $finalMp4

Remove-Item -Path "$tempDir\*" -Force

if (Test-Path $finalMp4) {
    Write-Host "SELESAI! Video MP4 utuh (Aset Default Mang Kecon + Kartu UI + Subtitle Karaoke + Suara) siap di:" -ForegroundColor Green
    Write-Host $finalMp4 -ForegroundColor Yellow
} else {
    Write-Host "Gagal membuat video MP4." -ForegroundColor Red
}
