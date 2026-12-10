@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Mario por voz - Grupo 9

where python >nul 2>nul
if errorlevel 1 (
  echo No se encuentra Python. Instalalo desde python.org marcando "Add python.exe to PATH".
  pause
  exit /b 1
)

python -c "import pygame, nes_py, torch, librosa, sounddevice" 2>nul
if errorlevel 1 (
  echo Instalando lo necesario, solo la primera vez...
  python -m pip install --user pygame-ce nes-py torch librosa sounddevice soundfile numpy
)

set ROM=
for %%f in (*.nes) do if not defined ROM set "ROM=%%f"

if defined ROM (
  echo Jugando con la ROM: %ROM%
  python mario_voz.py --rom "%ROM%"
) else (
  echo No hay ninguna ROM .nes en esta carpeta: se abre solo la prueba de voz.
  echo Para jugar, copia aqui tu propia ROM de Super Mario Bros y vuelve a abrir JUGAR.bat.
  python mario_voz.py --sin-juego
)
if errorlevel 1 pause
