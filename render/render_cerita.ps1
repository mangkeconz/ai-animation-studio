$blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$pythonBlender = "C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe"

Write-Host "[1/3] Membuat audio narasi dan subtitle SRT dari naskah.txt..." -ForegroundColor Cyan
& $pythonBlender "scripts\generate_audio.py"

Write-Host "[2/3] Menyinkronkan Lip-Sync dan memasang Subtitle ke Blender..." -ForegroundColor Cyan
& $blender --background --python "scripts\auto_lipsync.py"

Write-Host "[3/3] Merender video MP4 hasil akhir..." -ForegroundColor Cyan
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
& $blender --background "assets\mang_kecon_ready.blend" -o "//..\render\mang_kecon_$timestamp.mp4" -a

Write-Host "Selesai! Cek video hasil render di folder render\" -ForegroundColor Green
