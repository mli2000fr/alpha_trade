@echo off
title Lanceur Seppia - Qwen4-35B-A3B
set "MODEL_DIR=C:\Users\MLI-HP\.lmstudio\models\lmstudio-community\Qwen4-35B-A3B-GGUF"
set "SEPPIA_HOST_PIN_HEADROOM_MB=2048"

:menu
cls
echo =========================================================
echo               Choisir le profil a lancer
echo =========================================================
echo  1. Q4_K_M  (100k, 10gb VRAM, moe 24gb, mmap, port 8003)
echo  2. Q6_K    (100, 10gb VRAM, moe 24gb, mmap, port 8003)
echo  3. Quitter
echo =========================================================
set /p choice="Votre choix (1, 2 ou 3) : "

if "%choice%"=="1" (
    set "MODEL=Qwen4-35B-A3B-Q4_K_M.gguf"
    set "SERVER_ARGS=--ctx 98304 --quant kv=bf16 --vram-budget 10gb --moe-host-budget 26gb --kv-host-budget 18gb --no-embed-host --ple-io mmap --port 8003 --max-batch 1"
    set "TARGET_PORT=8003"
    goto start_server
)
if "%choice%"=="2" (
    set "MODEL=Qwen4-35B-A3B-Q6_K.gguf"
    set "SERVER_ARGS=--ctx 98304 --quant kv=bf16 --vram-budget 10gb --moe-host-budget 26gb --kv-host-budget 18gb --no-embed-host --ple-io mmap --port 8003 --max-batch 1"
    set "TARGET_PORT=8003"
    goto start_server
)
if "%choice%"=="3" exit /b
goto menu

:start_server
echo.
echo Demarrage de Seppia avec %MODEL% (SEPPIA_HOST_PIN_HEADROOM_MB=%SEPPIA_HOST_PIN_HEADROOM_MB%)...
start "Seppia Server" cmd /k "seppia serve "%MODEL_DIR%\%MODEL%" %SERVER_ARGS%"

echo En attente de l'ouverture de localhost:%TARGET_PORT%...
powershell -NoProfile -Command "$port = %TARGET_PORT%; while ($true) { try { $tcp = New-Object System.Net.Sockets.TcpClient('127.0.0.1', $port); $tcp.Close(); break } catch { Start-Sleep -Seconds 1 } }"

echo Serveur pret ! Ouverture du navigateur...
start "" "http://localhost:%TARGET_PORT%"