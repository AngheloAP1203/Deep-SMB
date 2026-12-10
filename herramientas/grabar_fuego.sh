#!/usr/bin/env bash
# Grabar la orden «fuego» en Linux · Grupo 9.   Uso, desde una terminal:  bash grabar_fuego.sh
cd "$(dirname "$0")" || exit 1
ENTORNO="$HOME/.local/share/grupo9_grabador"

instalar_sistema() {
  if   command -v apt-get >/dev/null; then set -- apt-get install -y python3 python3-venv python3-tk libportaudio2 libasound2-plugins
  elif command -v dnf     >/dev/null; then set -- dnf install -y python3 python3-pip python3-tkinter portaudio
  elif command -v pacman  >/dev/null; then set -- pacman -S --needed --noconfirm python tk portaudio
  elif command -v zypper  >/dev/null; then set -- zypper --non-interactive install python3 python3-pip python3-tk libportaudio2
  else
    echo "No reconozco tu distribución. Instala Python 3, tkinter y PortAudio, y vuelve a abrir este archivo."
    exit 1
  fi
  echo; echo "Faltan programas del sistema. Voy a ejecutar:"
  if [ "$(id -u)" -eq 0 ]; then echo "  $*"; else echo "  sudo $*   (te pedirá tu contraseña)"; set -- sudo "$@"; fi
  if command -v apt-get >/dev/null; then
    if [ "$(id -u)" -eq 0 ]; then apt-get update -qq; else sudo apt-get update -qq; fi
  fi
  "$@" || { echo "No se pudo instalar. Copia este mensaje y envíaselo a Anghelo."; exit 1; }
}

tiene_portaudio() {
  python3 -c 'import ctypes; ctypes.CDLL("libportaudio.so.2")' 2>/dev/null
}

python3 -c 'import tkinter, venv, ensurepip' 2>/dev/null && tiene_portaudio || instalar_sistema

if ! "$ENTORNO/bin/python" -c 'import numpy, sounddevice, soundfile, tkinter' 2>/dev/null; then
  echo "Preparando lo necesario (solo tarda la primera vez)..."
  rm -rf "$ENTORNO"
  python3 -m venv "$ENTORNO" &&
    "$ENTORNO/bin/python" -m pip install --quiet --disable-pip-version-check sounddevice soundfile numpy ||
    { echo "No se pudo preparar. Revisa tu conexión a Internet y vuelve a intentar."; exit 1; }
fi

echo "Abriendo la ventana para grabar..."
"$ENTORNO/bin/python" grabar_app.py --fuego 2> >(grep -v '^ALSA lib\|^Cannot connect\|jack server' >&2)
