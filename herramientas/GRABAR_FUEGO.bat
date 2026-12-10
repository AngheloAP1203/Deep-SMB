@echo off
chcp 65001 >nul
title Grabar ordenes de voz - Grupo 9
cd /d "%~dp0"

set "PY="
py -3 --version >nul 2>nul && set "PY=py -3"
if not defined PY python --version >nul 2>nul && set "PY=python"
if not defined PY (
  echo.
  echo No encontre Python en esta computadora.
  echo Instalalo desde la pagina que se va a abrir. En el instalador marca
  echo "Add python.exe to PATH" y luego vuelve a abrir este archivo.
  start "" https://www.python.org/downloads/
  pause
  exit /b 1
)

echo Preparando lo necesario (solo tarda la primera vez)...
%PY% -m pip install --user --quiet --disable-pip-version-check sounddevice soundfile numpy
if errorlevel 1 (
  echo.
  echo No se pudieron instalar las librerias. Revisa tu conexion a Internet y vuelve a intentar.
  pause
  exit /b 1
)

echo Abriendo la ventana para grabar...
%PY% grabar_app.py --fuego
if errorlevel 1 pause
