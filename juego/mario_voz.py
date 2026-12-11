"""Mario por voz — Grupo 9 (Deep Learning, UPAO 2026-20).

Escucha el micrófono, reconoce la orden con el modelo de voz del Paso 3f (el del Paso 3 con «fuego») y pulsa los botones
en un emulador de NES (nes-py). La ROM es la copia propia de cada uno: se indica con --rom y
nunca se sube al repositorio.

    python juego/mario_voz.py --rom "C:/ruta/a/tu/rom.nes"
    python juego/mario_voz.py --sin-juego        # solo el panel de voz, para probar el micrófono

Todo se maneja con la voz: «espera» pausa y abre un menú (velocidad, correr, práctica, micrófono, volver a empezar,
salir) que se recorre con derecha/izquierda y se elige con arriba. Para quien acompaña hay teclas: M = cambiar de micrófono · V = velocidad del juego · P = modo práctica · Enter = START · R = reiniciar el juego · F12 = captura · Esc = salir.
"""
import argparse
import csv
import queue
import sys
import threading
import time
from collections import deque
from datetime import datetime
from pathlib import Path

import collections
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

RAIZ = Path(__file__).resolve().parent.parent
MODELO = RAIZ / 'modelos' / 'voz' / 'modelo_voz_fuego.pt'      # con «fuego» (Paso 3f)
if not MODELO.exists():
    MODELO = RAIZ / 'modelos' / 'voz' / 'modelo_voz.pt'        # las seis órdenes del Paso 3
MODELO_INTENCION = RAIZ / 'modelos' / 'intencion' / 'modelo_intencion.pt'
MODELO_SALTO = RAIZ / 'modelos' / 'salto' / 'modelo_salto_paso8.pt'   # Paso 8 (el del Paso 6 sigue en modelo_salto.pt)
MODELO_PELIGRO = RAIZ / 'modelos' / 'asistencia' / 'modelo_peligro.pt'
ASISTENCIA_PAUSA = 15   # la asistencia no actúa si el jugador dio una orden hace menos de 15 cuadros
# Fusión con el modelo de intención (Paso 5): si el juego indica que el jugador va a saltar
# (intención >= BETA), «arriba» se acepta con p >= TAU_RAPIDO en una sola ventana.
BETA, TAU_RAPIDO = 0.7, 0.5
TAU_PASO3 = 0.8
REGISTROS = Path(__file__).resolve().parent / 'registros'

# Parámetros de la detección en vivo. El modelo, su umbral τ y el nivel a −20 dBFS son los del Paso 3/3b;
# lo demás es propio del juego y se puede cambiar por línea de comandos.
SALTO_S = 0.05         # cada cuánto se mira el último segundo de audio (0.05 s: dispara antes que con 0.1 o 0.2 s)
CONSECUTIVAS = 2       # la misma orden tiene que salir en tantas ventanas seguidas
BLOQUEO_S = 0.3        # la MISMA orden no se repite antes de este tiempo; otra orden distinta puede llegar enseguida
CORTE_S = 0.2          # tras disparar, el audio hasta 0.2 s después se pone en cero: la palabra ya usada no tapa a la siguiente
PUERTA_DBFS = -50.0    # tope de la puerta: una ventana más baja que la puerta se toma como silencio sin pasar por el modelo
SOBRE_PISO_DB = 6.0    # la puerta queda 6 dB sobre el ruido de fondo medido, para micrófonos que llegan bajos
PISO_MIN_DBFS = -75.0  # la puerta nunca baja de aquí
SALTO_CUADROS = 30     # «arriba» mantiene A pulsado 30 cuadros (0.5 s): salto alto
PEDIDO_CUADROS = 15    # un «arriba» dicho hasta 0.25 s antes de caer salta al tocar el suelo
PASO_CUADROS = 24      # una sola «derecha» o «izquierda»: 0.4 s, unos 2 bloques (medido con la ROM)
SEGUIR_CUADROS = 90    # cada repetición seguida suma 1.5 s: así repetir la orden lo mantiene caminando
REPETIR_S = 2.5        # una orden cuenta como repetición si llega a menos de esto de la anterior
FRENO_CUADROS = 6       # «alto»: 0.1 s hacia el lado contrario para no patinar
CAMINAR_SIEMPRE = 10 ** 9  # «sigue» mientras se juega: camina hasta que se diga «alto»
SALTO_ADELANTE_CUADROS = 45  # si Mario venía caminando, «arriba» lo hace avanzar al menos 0.75 s más
FUEGO_CUADROS = 6      # «fuego»: B pulsado 0.1 s lanza una bola (antes se suelta 2 cuadros, por si corría)
PODER, CON_FLOR = 0x0756, 2   # RAM: 0 = Mario chico, 1 = grande, 2 = con la flor
TAMANO, HERIDO = 0x0754, 0x079E   # RAM: 1 = Mario chico; cuadros que le quedan parpadeando tras un golpe
START_CUADROS = 6      # pulso de START para empezar en el título
VELOCIDADES = [1.0, 0.75, 0.5]   # V cambia la velocidad del juego: más lento da tiempo a la voz
VIDAS = 0x075A         # RAM: vidas que quedan menos una
MODO_JUEGO = 0x0770    # RAM de Super Mario Bros: 0 = título, 1 = jugando, 3 = fin del juego

BOTON = {'derecha': 0b10000000, 'izquierda': 0b01000000, 'abajo': 0b00100000, 'arriba': 0b00010000,
         'start': 0b00001000, 'select': 0b00000100, 'B': 0b00000010, 'A': 0b00000001}


# ----------------------------------------------------------------------------------------------
# Modelo de voz: la misma red y el mismo log-Mel del Paso 3
# ----------------------------------------------------------------------------------------------
class RedVoz(nn.Module):
    def __init__(self, n_clases, canales, p_drop):
        super().__init__()
        capas, c_in = [], 1
        for k, c in enumerate(canales):
            capas += [nn.Conv2d(c_in, c, 3, padding=1, bias=False), nn.BatchNorm2d(c), nn.ReLU(inplace=True),
                      nn.Conv2d(c, c, 3, padding=1, bias=False), nn.BatchNorm2d(c), nn.ReLU(inplace=True)]
            if k < len(canales) - 1:
                capas.append(nn.MaxPool2d(2))
            c_in = c
        self.cuerpo = nn.Sequential(*capas, nn.AdaptiveAvgPool2d(1), nn.Flatten())
        self.cabeza = nn.Sequential(nn.Dropout(p_drop), nn.Linear(c_in, n_clases))

    def forward(self, x):
        return self.cabeza(self.cuerpo(x))


class ModeloVoz:
    def __init__(self, ruta=MODELO):
        import librosa
        ck = torch.load(ruta, map_location='cpu', weights_only=True)
        self.cfg, self.clases, self.ordenes, self.tau = ck['cfg'], ck['clases'], ck['ordenes'], ck['umbral']
        self.tau_orden = {}
        if 'fuego' in self.ordenes:
            # el Paso 3f eligió 0.9, pero con las voces del grupo el juego perdía muchas órdenes; el 0.8 del
            # Paso 3 recupera «fuego» de 56 a 72 de 98 clips (Paso 3g)
            self.tau = TAU_PASO3
        self.red = RedVoz(len(self.clases), self.cfg['CANALES'], self.cfg['DROPOUT'])
        self.red.load_state_dict(ck['pesos'])
        self.red.eval()
        c = self.cfg
        self.banco = torch.tensor(librosa.filters.mel(sr=c['SR'], n_fft=c['N_FFT'], n_mels=c['N_MELS']), dtype=torch.float32)
        self.ventana = torch.hann_window(c['VENTANA'], periodic=True)
        self.mu = torch.tensor(ck['mu'], dtype=torch.float32)[:, None]
        self.sigma = torch.tensor(ck['sigma'], dtype=torch.float32)[:, None]
        self.n = c['N_MUESTRAS']
        self.sr = c['SR']
        self.i_ord = [self.clases.index(o) for o in self.ordenes]
        self.i_desc = self.clases.index('desconocido')

    def log_mel(self, x):
        c = self.cfg
        S = torch.stft(x, n_fft=c['N_FFT'], hop_length=c['SALTO'], win_length=c['VENTANA'], window=self.ventana,
                       center=True, pad_mode='constant', return_complex=True)
        return torch.log(self.banco @ S.abs() ** 2 + 1e-6)

    @staticmethod
    def a_menos_20(x):
        """Lleva el clip a −20 dBFS de nivel medio, con el pico como mucho en 0.99 (igual que en el Paso 3b)."""
        x = x.astype(np.float64)
        x = x * (10 ** (-20 / 20) / (np.sqrt((x ** 2).mean()) + 1e-12))
        return (x * min(1.0, 0.99 / (np.abs(x).max() + 1e-12))).astype(np.float32)

    def probabilidades(self, x):
        with torch.no_grad():
            z = (self.log_mel(torch.from_numpy(self.a_menos_20(x))[None]) - self.mu) / self.sigma
            return F.softmax(self.red(z[:, None]), 1)[0].numpy()

    def decidir(self, p):
        """Igual que en el Paso 3: si la clase más probable es una orden y no llega a τ, se toma como «desconocido»."""
        i = int(p.argmax())
        if i in self.i_ord and p[i] < self.tau_orden.get(self.clases[i], self.tau):
            i = self.i_desc
        return self.clases[i]


def dbfs(x):
    return float(20 * np.log10(np.sqrt((x.astype(np.float64) ** 2).mean()) + 1e-12))


# ----------------------------------------------------------------------------------------------
# Detector: mira el último segundo cada SALTO_S y dispara una orden si sale CONSECUTIVAS veces seguidas
# ----------------------------------------------------------------------------------------------
class Detector:
    def __init__(self, modelo, salto_s=SALTO_S, consecutivas=CONSECUTIVAS, bloqueo_s=BLOQUEO_S, puerta_dbfs=PUERTA_DBFS):
        self.m = modelo
        self.salto_s, self.consecutivas, self.bloqueo_s = salto_s, consecutivas, bloqueo_s
        self.puerta_max, self.puerta = puerta_dbfs, puerta_dbfs
        self.niveles = collections.deque(maxlen=int(10 / salto_s))   # los últimos 10 s, para medir el ruido de fondo
        self.previa, self.cuenta = None, 0
        self.ultima, self.t_ultima = None, -99.0   # la última orden disparada y cuándo
        self.t_corte = -99.0    # el audio anterior a este instante ya se usó: se pone en cero
        self.p_intencion = 0.0  # la pone el bucle del juego en cada cuadro (modelo de intención)
        self.ayuda = False      # fusión con el modelo de intención encendida
        self.rapida = False     # la última orden salió por la regla rápida
        # lo que muestra la pantalla
        self.nivel, self.probs, self.escucha, self.ms_modelo = -90.0, np.zeros(len(modelo.clases)), 'silencio', 0.0

    def procesar(self, x, t):
        """x: el último segundo de audio; t: el instante en que terminó. Devuelve una orden o None."""
        n = int(round((self.t_corte - (t - len(x) / self.m.sr)) * self.m.sr))
        if n > 0:
            # la orden que ya se disparó sigue dentro de la ventana de 1 s; se borra para que la siguiente
            # palabra se oiga sola, como en el entrenamiento (clips de una sola palabra)
            x = x.copy(); x[:min(n, len(x))] = 0
        self.nivel = dbfs(x)
        self.niveles.append(self.nivel)
        if len(self.niveles) >= 5:
            piso = float(np.percentile(self.niveles, 20))
            self.puerta = min(self.puerta_max, max(PISO_MIN_DBFS, piso + SOBRE_PISO_DB))
        if self.nivel < self.puerta:
            p = np.zeros(len(self.m.clases)); p[self.m.clases.index('silencio')] = 1.0
            self.ms_modelo = 0.0
        else:
            t0 = time.perf_counter()
            p = self.m.probabilidades(x)
            self.ms_modelo = (time.perf_counter() - t0) * 1000
        self.probs = p
        clase = self.m.decidir(p)
        self.escucha = clase
        if clase in self.m.ordenes:
            self.cuenta = self.cuenta + 1 if clase == self.previa else 1
        else:
            self.cuenta = 0
        self.previa = clase
        espera = self.bloqueo_s if clase == self.ultima else 0.0
        rapida = False
        if not (clase in self.m.ordenes and self.cuenta >= self.consecutivas):
            # regla rápida: el modelo de intención dice que va a saltar y la voz ya oye bastante de «arriba»
            a = self.m.clases.index('arriba')
            if self.ayuda and self.p_intencion >= BETA and p[a] >= TAU_RAPIDO:
                clase, rapida = 'arriba', True
                espera = self.bloqueo_s if clase == self.ultima else 0.0
        if (rapida or (clase in self.m.ordenes and self.cuenta >= self.consecutivas)) and t >= self.t_ultima + espera:
            self.cuenta, self.previa, self.ultima, self.t_ultima = 0, None, clase, t
            self.t_corte = t + CORTE_S
            self.rapida = rapida
            return dict(orden=clase, prob=float(p[self.m.clases.index(clase)]), t_ventana=t, ms_modelo=self.ms_modelo,
                        rapida=rapida, p_intencion=self.p_intencion)
        return None


def listar_microfonos(refrescar=False):
    """Micrófonos de Windows (API MME, que acepta 16 kHz). Con refrescar=True vuelve a buscar los que se conectaron."""
    import sounddevice as sd
    if refrescar:
        sd._terminate(); sd._initialize()
    mme = next(i for i, h in enumerate(sd.query_hostapis()) if h['name'] == 'MME')
    return [(i, d['name']) for i, d in enumerate(sd.query_devices())
            if d['hostapi'] == mme and d['max_input_channels'] > 0 and 'Asignador' not in d['name']]


class Microfono:
    """Guarda en un búfer circular los últimos segundos del micrófono (16 kHz, mono)."""

    def __init__(self, sr, segundos=2, dispositivo=None):
        import sounddevice as sd
        self.sr, self.buf, self.pos, self.lleno = sr, np.zeros(sr * segundos, np.float32), 0, 0
        self.lock = threading.Lock()
        self.t_ultimo = time.perf_counter()
        self.flujo = None
        self.abrir(dispositivo)

    def abrir(self, dispositivo):
        import sounddevice as sd
        if dispositivo is None:
            dispositivo = sd.default.device[0]
        flujo = sd.InputStream(device=dispositivo, channels=1, samplerate=self.sr, blocksize=self.sr // 50,
                               dtype='float32', latency='low', callback=self._cb)
        if self.flujo is not None:
            self.flujo.stop(); self.flujo.close()
        with self.lock:
            self.buf[:], self.pos, self.lleno = 0, 0, 0
        self.flujo, self.dispositivo = flujo, dispositivo
        self.nombre = sd.query_devices(dispositivo)['name']
        self.flujo.start()

    def siguiente(self):
        """Pasa al siguiente micrófono. Antes vuelve a buscar, así aparecen los que se conectaron después."""
        actual = self.nombre
        if self.flujo is not None:
            self.flujo.stop(); self.flujo.close(); self.flujo = None
        lista = listar_microfonos(refrescar=True)
        nombres = [n for _, n in lista]
        k = (nombres.index(actual) + 1) % len(lista) if actual in nombres else 0
        for j in range(len(lista)):
            cand, nombre = lista[(k + j) % len(lista)]
            try:
                self.abrir(cand)
                return f'Micrófono {(k + j) % len(lista) + 1} de {len(lista)}'
            except Exception:
                continue
        self.abrir(None)
        return 'No se pudo abrir otro micrófono; sigue el de Windows'

    def _cb(self, datos, n, tiempo, estado):
        x = datos[:, 0]
        with self.lock:
            i = np.arange(self.pos, self.pos + len(x)) % len(self.buf)
            self.buf[i] = x
            self.pos = (self.pos + len(x)) % len(self.buf)
            self.lleno = min(len(self.buf), self.lleno + len(x))
            self.t_ultimo = time.perf_counter()

    def ultimo(self, n):
        with self.lock:
            if self.lleno < n:
                return None, self.t_ultimo
            i = np.arange(self.pos - n, self.pos) % len(self.buf)
            return self.buf[i].copy(), self.t_ultimo

    def cerrar(self):
        self.flujo.stop(); self.flujo.close()


class ArchivoComoMicrofono(Microfono):
    """Reproduce un .wav (16 kHz, mono) al ritmo real, como si fuera el micrófono. Sirve para probar sin hablar."""

    def __init__(self, ruta, sr, segundos=2):
        import soundfile as sf
        x, sr_a = sf.read(ruta, dtype='float32', always_2d=True)
        if sr_a != sr:
            sys.exit(f'El archivo tiene que estar a {sr} Hz (tiene {sr_a}).')
        self.x = x[:, 0]
        self.sr, self.buf, self.pos, self.lleno = sr, np.zeros(sr * segundos, np.float32), 0, 0
        self.lock = threading.Lock()
        self.t_ultimo = time.perf_counter()
        self.nombre = f'Archivo: {Path(ruta).name}'
        self._parar = threading.Event()
        threading.Thread(target=self._reproducir, daemon=True).start()

    def _reproducir(self):
        bloque, t0, i = self.sr // 50, time.perf_counter(), 0
        while not self._parar.is_set() and i < len(self.x):
            self._cb(self.x[i:i + bloque, None], bloque, None, None)
            i += bloque
            espera = t0 + i / self.sr - time.perf_counter()
            if espera > 0:
                time.sleep(espera)

    def cerrar(self):
        self._parar.set()


def hilo_detector(mic, detector, eventos, parar):
    sig = time.perf_counter()
    while not parar.is_set():
        sig += detector.salto_s
        espera = sig - time.perf_counter()
        if espera > 0:
            time.sleep(espera)
        else:
            sig = time.perf_counter()
        x, t = mic.ultimo(detector.m.n)
        if x is None:
            continue
        ev = detector.procesar(x, t)
        if ev is not None:
            ev['t_disparo'] = time.perf_counter()
            eventos.put(ev)


# ----------------------------------------------------------------------------------------------
# Mando: traduce las órdenes a los 8 botones de la NES
# ----------------------------------------------------------------------------------------------
class Mando:
    def __init__(self):
        self.direccion = None        # 'derecha', 'izquierda' o None
        self.mover = 0               # cuadros que falta caminar en esa dirección
        self.t_dir = -99.0           # cuándo llegó la última orden de dirección
        self.ultima_dir = None       # y cuál fue
        self.freno, self.freno_cuadros = None, 0   # al decir «alto», pulsa la dirección contraria un momento
        self.salto = 0               # cuadros que falta mantener A
        self.fuego = 0               # cuadros que falta para terminar de lanzar una bola de fuego
        self.start = 0               # cuadros que falta mantener START
        self.pausado = False
        self.correr = False          # B pulsado: corre más rápido, pero es más difícil de controlar con la voz
        self.en_titulo = True        # lo actualiza el bucle principal leyendo la RAM del juego
        self.empezar = False         # se pidió empezar: se pulsa START hasta que el juego arranque
        self.en_suelo = True         # lo actualiza el bucle principal (RAM 0x1D)
        self.plan = None             # salto inteligente en curso (salto.Plan)
        self.hasta_caer = False      # el salto en curso es de la asistencia: termina al caer
        self.pedido = 0              # cuadros que sigue pendiente un «arriba» dicho en el aire
        self.a_antes = False         # A estaba pulsado en el cuadro anterior
        self.tras_salto = (None, 0)  # dirección y cuadros de caminar que se retoman al terminar el salto

    def aplicar(self, orden):
        if orden == 'fuego' and not self.en_titulo:
            if not self.pausado:
                self.fuego = FUEGO_CUADROS + 2      # no interrumpe el salto ni la caminata en curso
            return
        if self.plan is not None and not self.pausado:
            # otra orden en medio del salto inteligente: se retoma lo de antes y se aplica la orden
            self.direccion, self.mover = self.tras_salto
            self.plan = None
        if self.en_titulo:                 # en el título cualquier orden empieza la partida
            self.empezar = True
            return
        if self.pausado and orden != 'sigue':    # en pausa las demás órdenes manejan el menú (ver MenuPausa)
            return
        if orden in ('derecha', 'izquierda'):
            ahora = time.perf_counter()
            if orden == self.ultima_dir and (self.mover > 0 or ahora - self.t_dir < REPETIR_S):
                self.direccion = orden
                self.mover += SEGUIR_CUADROS            # «derecha, derecha, derecha»: sigue caminando
            else:
                self.direccion, self.mover = orden, PASO_CUADROS   # una sola: un paso corto
            self.t_dir, self.ultima_dir = ahora, orden
        elif orden == 'arriba':
            self.salto = SALTO_CUADROS
            # dicho poco antes de caer (o con A ya pulsado) el juego no lo toma: queda pendiente para saltar al caer
            self.pedido = PEDIDO_CUADROS if self.a_antes or not self.en_suelo else 0
            if self.direccion and self.mover > 0:
                # venía caminando: salta hacia adelante y sigue avanzando mientras está en el aire
                self.mover = max(self.mover, SALTO_ADELANTE_CUADROS)
            # quieto: salta casi en vertical, para no pasarse de una orilla (primero «derecha» y luego «arriba»)
        elif orden == 'alto':
            # frena: unos cuadros hacia el lado contrario cortan el patinazo a la mitad (59 → 32 px, medido con la ROM)
            if self.direccion and self.mover > 0:
                self.freno = 'izquierda' if self.direccion == 'derecha' else 'derecha'
                self.freno_cuadros = FRENO_CUADROS
            self.direccion, self.mover, self.salto, self.ultima_dir = None, 0, 0, None
            self.pedido = 0
        elif orden == 'espera' and not self.pausado:
            self.pausado = True      # el bucle deja de avanzar el emulador: pausa siempre, aun en una pantalla de carga
        elif orden == 'sigue' and self.pausado:
            self.pausado = False
        elif orden == 'sigue':
            # jugando, «sigue» es caminar sin parar en la última dirección hasta «alto»
            self.direccion = self.direccion or self.ultima_dir or 'derecha'
            self.ultima_dir, self.mover = self.direccion, CAMINAR_SIEMPRE

    def caminando(self):
        return self.direccion == 'derecha' and self.mover > 0

    def asistir(self, accion):
        """Asistencia compartida (Paso 7): «saltar» salta ya y sigue como iba; «frenar» suelta la dirección.
        Usa los mismos botones que el simulador con el que se entrenó la red de peligro."""
        from salto import Plan
        caminando = self.caminando()
        if accion == 'frenar':
            self.direccion, self.mover = None, 0
            return
        self.tras_salto = (self.direccion, self.mover) if caminando else (None, 0)
        self.plan = Plan(SALTO_CUADROS, 999 if caminando else 0, caminando)
        self.hasta_caer = True
        self.direccion, self.mover, self.salto = None, 0, 0

    def salto_elegido(self, cuadros_a, cuadros_avance):
        """Salto inteligente (Paso 6): la red eligió cuánto mantener A y cuánto avanzar a la derecha en el aire.
        Al caer, si Mario venía caminando sigue caminando; si estaba quieto se queda donde cae."""
        from salto import Plan
        caminando = self.caminando()
        self.tras_salto = (self.direccion, self.mover) if caminando else (None, 0)
        self.plan = Plan(cuadros_a, cuadros_avance, caminando)
        self.hasta_caer = False
        self.direccion, self.mover, self.salto = None, 0, 0

    def pulsar_start(self):
        if self.en_titulo:
            self.empezar = True
        else:
            self.pausado = not self.pausado

    def byte(self):
        b = self._botones()
        if self.fuego > 0 and not (self.pausado or self.en_titulo or b & BOTON['start']):
            b = b & ~BOTON['B'] if self.fuego > FUEGO_CUADROS else b | BOTON['B']
        self.a_antes = bool(b & BOTON['A'])
        return b

    def _botones(self):
        if self.start > 0:
            # START va solo: con B pulsado el juego no lo toma en el título (probado con la ROM)
            return BOTON['start']
        if self.en_titulo:
            return 0
        b = BOTON['B'] if self.correr else 0             # B = correr; se prende o apaga en el menú de la pausa
        if self.pedido > 0 and self.plan is None and self.en_suelo and not self.pausado:
            if self.a_antes:
                self.salto = 0                           # suelta A un cuadro y salta en el siguiente
            else:
                self.pedido = 0
                self.aplicar('arriba')
        if self.plan is not None and not self.pausado:
            if self.plan.t == 0 and self.a_antes:
                # A venía pulsado de otro salto: hay que soltarlo un cuadro o el juego no vuelve a saltar
                return b | (BOTON['derecha'] if self.plan.caminando else 0)
            if self.hasta_caer and self.en_suelo and self.plan.t > self.plan.a:
                # el avance de la asistencia (999 cuadros) dura solo hasta caer; si no, la dejaba apagada 16 s
                pb = None
            else:
                pb = self.plan.botones(self.en_suelo)
            if pb is not None:
                return b | pb
            self.plan = None                             # terminó el salto: retoma lo que hacía antes
            self.direccion, self.mover = self.tras_salto
        if self.direccion and self.mover > 0 and not self.pausado:
            b |= BOTON[self.direccion]
        elif self.freno_cuadros > 0 and not self.pausado:
            b |= BOTON[self.freno]
        if self.salto > 0 and not self.pausado:
            b |= BOTON['A']
        if self.start > 0:
            b |= BOTON['start']
        return b

    def avanzar(self):
        if self.pausado:
            return
        if not self.en_titulo:
            self.mover = max(0, self.mover - 1)
            if self.mover == 0:
                self.direccion = None
        self.salto = max(0, self.salto - 1)
        self.fuego = max(0, self.fuego - 1)
        self.pedido = max(0, self.pedido - 1)
        self.freno_cuadros = max(0, self.freno_cuadros - 1)
        self.start = max(0, self.start - 1)


class MenuPausa:
    """Menú de la pausa. Se maneja solo con la voz y sin cursor: cada opción muestra la palabra que la cambia.
    «arriba», «derecha» e «izquierda» cambian las tres opciones de la página, «espera» muestra más opciones,
    «alto» vuelve (o responde que no), «fuego» da o quita la flor y «sigue» regresa al juego."""
    OPCIONES = ['salto', 'asistencia', 'velocidad', 'ayuda', 'correr', 'practica', 'microfono', 'reiniciar', 'salir']
    PALABRAS = ['arriba', 'derecha', 'izquierda']
    NIVELES_ASISTENCIA = ['no', 'bajo', 'alto']
    REPITE_S = 1.0       # la misma palabra otra vez antes de esto es un eco: si no, prendería y apagaría

    def __init__(self, velocidad, practica, nombre_mic, con_mic=True, correr=False, ayuda=None, salto=None,
                 asistencia=None, flor=None):
        self.flor = flor               # None: el modelo no conoce «fuego»
        self.velocidad, self.practica, self.nombre_mic, self.correr = velocidad, practica, nombre_mic, correr
        self.ayuda = ayuda             # None: no hay modelo de intención
        self.salto = salto             # None: no hay modelo de salto
        self.asistencia = asistencia   # None: no hay modelo de peligro; si no, 'no', 'bajo' o 'alto'
        ops = [o for o in self.OPCIONES if (con_mic or o != 'microfono') and (ayuda is not None or o != 'ayuda')
               and (salto is not None or o != 'salto') and (asistencia is not None or o != 'asistencia')]
        self.paginas = [ops[k:k + 3] for k in range(0, len(ops), 3)]
        self.abrir()

    def abrir(self):
        self.pag, self.confirma, self.aviso = 0, None, ''
        # la «espera» que abrió el menú puede oírse dos veces: no debe pasar de página
        self.ultima, self.t_ultima = 'espera', time.perf_counter()

    def filas(self):
        """Las opciones de la página: (palabra, nombre, valor, qué hace)."""
        nombre = self.nombre_mic if len(self.nombre_mic) <= 24 else self.nombre_mic[:23] + '…'
        texto = {'salto': ('Salto inteligente', 'SÍ' if self.salto else 'NO', 'al decir «arriba», la red elige cómo saltar'),
                 'asistencia': ('Asistencia', {'bajo': 'BAJA', 'alto': 'ALTA'}.get(self.asistencia, 'NO'),
                                'Mario salta o frena solo ante un peligro'),
                 'velocidad': ('Velocidad', f'{self.velocidad:.0%}', 'más lento da más tiempo para hablar'),
                 'ayuda': ('Ayuda para saltar', 'SÍ' if self.ayuda else 'NO', 'reconoce «arriba» un poco antes'),
                 'correr': ('Correr', 'SÍ' if self.correr else 'NO', 'Mario va más rápido (botón B)'),
                 'practica': ('Práctica', 'SÍ' if self.practica else 'NO', 'las vidas no se acaban'),
                 'microfono': ('Cambiar micrófono', '', nombre),
                 'reiniciar': ('Volver a empezar', '', 'desde el mundo 1-1; pregunta antes'),
                 'salir': ('Salir del juego', '', 'cierra el programa; pregunta antes')}
        return [(w, *texto[o]) for w, o in zip(self.PALABRAS, self.paginas[self.pag])]

    def orden(self, o, t=None):
        """Aplica una orden al menú. Devuelve lo que debe hacer el bucle principal o None."""
        t = time.perf_counter() if t is None else t
        eco = o == self.ultima and t - self.t_ultima < self.REPITE_S
        self.ultima, self.t_ultima = o, t
        if eco:
            return None
        if self.confirma:
            # las acciones que no se deshacen se confirman con otra palabra
            op, self.confirma = self.confirma, None
            if o == 'arriba':
                return op
            self.aviso = 'Cancelado'
            return None
        if o == 'fuego' and self.flor is not None:
            self.flor = not self.flor
            self.aviso = f"Te oí «fuego» · Flor de fuego: {'SÍ' if self.flor else 'NO'}"
            return None
        if o == 'espera':
            self.pag, self.aviso = (self.pag + 1) % len(self.paginas), ''
            return None
        if o == 'alto':
            self.pag, self.aviso = max(0, self.pag - 1), ''
            return None
        if o not in self.PALABRAS or self.PALABRAS.index(o) >= len(self.paginas[self.pag]):
            return None
        op = self.paginas[self.pag][self.PALABRAS.index(o)]
        if op in ('reiniciar', 'salir'):
            self.confirma, self.aviso = op, ''
            return None
        if op == 'microfono':
            return op
        if op == 'velocidad':
            self.velocidad = VELOCIDADES[(VELOCIDADES.index(self.velocidad) + 1) % len(VELOCIDADES)]
        elif op == 'asistencia':
            n_ = self.NIVELES_ASISTENCIA
            self.asistencia = n_[(n_.index(self.asistencia) + 1) % len(n_)]
        else:
            setattr(self, op, not getattr(self, op))     # salto, ayuda, correr y practica: sí o no
        _, nombre, valor, _ = self.filas()[self.PALABRAS.index(o)]
        self.aviso = f'Te oí «{o}» · {nombre}: {valor}'
        return None


class Suelo:
    """Si Mario está en el suelo. A veces el juego deja el estado en «cayendo» (2) aunque Mario ya camine por el
    suelo; si la altura no cambia en varios cuadros y no tiene velocidad vertical, también cuenta como suelo."""
    def __init__(self):
        self.y, self.iguales = None, 0

    def cuadro(self, ram):
        estado, y = int(ram[0x1D]), int(ram[0xCE])
        quieta = estado == 2 and int(ram[0x9F]) == 0 and y == self.y
        self.iguales, self.y = (self.iguales + 1 if quieta else 0), y
        return estado == 0 or self.iguales >= 5


def dar_flor(ram, en_suelo):
    """Le pone a Mario la flor de fuego escribiendo en la RAM del juego (opción «Flor de fuego» del menú).
    Solo mientras se juega, con Mario en el suelo y sin parpadear por un golpe. Devuelve True si se la dio."""
    if int(ram[MODO_JUEGO]) != 1 or int(ram[0x0E]) != 8 or not en_suelo or int(ram[HERIDO]) > 0:
        return False
    if int(ram[PODER]) == CON_FLOR and int(ram[TAMANO]) == 0:
        return False
    ini = int(ram[0x0300])                # cola de escrituras a la pantalla: ahí va la paleta blanca y roja
    if int(ram[0x0773]) != 0 or ini > 40:
        return False                      # ocupada: se intenta en el cuadro siguiente
    for k, v in enumerate([0x3F, 0x11, 0x03, 0x37, 0x27, 0x16, 0x00]):
        ram[0x0301 + ini + k] = v
    ram[0x0300] = ini + 6
    ram[PODER], ram[TAMANO] = CON_FLOR, 0
    return True


# ----------------------------------------------------------------------------------------------
# Interfaz
# ----------------------------------------------------------------------------------------------
FONDO, PANEL, BORDE = (14, 17, 30), (24, 28, 46), (44, 50, 78)
TEXTO, TENUE = (236, 239, 248), (140, 148, 178)
COLOR = {'derecha': (64, 201, 120), 'izquierda': (80, 156, 255), 'arriba': (255, 184, 64), 'alto': (255, 92, 92),
         'espera': (178, 124, 255), 'fuego': (255, 128, 72), 'sigue': (54, 211, 204), 'desconocido': (120, 128, 156), 'silencio': (84, 92, 120)}
ICONO = {'derecha': '→', 'izquierda': '←', 'arriba': '↑', 'alto': '■', 'espera': '❚❚', 'sigue': '▶', 'fuego': '●'}
QUE_HACE = {'derecha': 'camina a la derecha', 'izquierda': 'camina a la izquierda', 'arriba': 'salta',
            'alto': 'se detiene', 'espera': 'pausa', 'sigue': 'reanuda', 'fuego': 'lanza una bola de fuego'}


class Pantalla:
    ANCHO, ALTO = 1280, 752

    def __init__(self, pygame, titulo_mic, hay_juego):
        self.pg = pygame
        self.win = pygame.display.set_mode((self.ANCHO, self.ALTO))
        pygame.display.set_caption('Mario por voz · Grupo 9')
        f = lambda s, b=False: pygame.font.SysFont('segoeui,arial', s, bold=b)
        self.f_titulo, self.f_sub, self.f_txt, self.f_peq = f(28, True), f(15), f(18), f(14)
        self.f_orden, self.f_mono = f(54, True), pygame.font.SysFont('consolas,couriernew', 15)
        self.f_simb = pygame.font.SysFont('segoeuisymbol,segoeui,arial', 34, bold=True)
        self.titulo_mic, self.hay_juego = titulo_mic, hay_juego
        self.juego = pygame.Rect(24, 84, 666, 624)       # 256×240 escalado ×2.6

    def caja(self, r, titulo=None):
        pg = self.pg
        pg.draw.rect(self.win, PANEL, r, border_radius=14)
        pg.draw.rect(self.win, BORDE, r, 1, border_radius=14)
        if titulo:
            self.texto(titulo.upper(), (r.x + 18, r.y + 12), self.f_peq, TENUE)

    def texto(self, s, pos, fuente, color=TEXTO, centro=False, derecha=False):
        img = fuente.render(s, True, color)
        r = img.get_rect()
        if centro:
            r.center = pos
        elif derecha:
            r.topright = pos
        else:
            r.topleft = pos
        self.win.blit(img, r)
        return r

    def palabra(self, o, r):
        """La palabra que hay que decir, en una etiqueta del color de su orden."""
        self.pg.draw.rect(self.win, COLOR[o], r, border_radius=10)
        self.texto(o, r.center, self.f_titulo if r.h > 40 else self.f_txt, FONDO, centro=True)

    def dibujar_menu(self, menu, aviso):
        pg, w, j = self.pg, self.win, self.juego
        velo = pg.Surface(j.size, pg.SRCALPHA); velo.fill((10, 12, 24, 248))
        w.blit(velo, j)
        if menu.confirma:
            pregunta = '¿Salir del juego?' if menu.confirma == 'salir' else '¿Volver a empezar desde 1-1?'
            self.texto(pregunta, (j.centerx, j.y + 150), self.f_titulo, TEXTO, centro=True)
            for k, (o, que) in enumerate([('arriba', 'Sí'), ('alto', 'No')]):
                fila = pg.Rect(j.x + 110, j.y + 220 + 120 * k, j.w - 220, 100)
                pg.draw.rect(w, (30, 35, 56), fila, border_radius=14)
                self.palabra(o, pg.Rect(fila.x + 18, fila.y + 20, 190, 60))
                self.texto(que, (fila.x + 240, fila.centery - 20), self.f_titulo)
            return
        self.texto('EN PAUSA', (j.centerx, j.y + 34), self.f_titulo, COLOR['espera'], centro=True)
        self.texto(f'Di la palabra de color para cambiar esa opción · página {menu.pag + 1} de {len(menu.paginas)}',
                   (j.centerx, j.y + 66), self.f_txt, TENUE, centro=True)
        for k, (o, nombre, valor, que) in enumerate(menu.filas()):
            fila = pg.Rect(j.x + 24, j.y + 92 + 112 * k, j.w - 48, 100)
            pg.draw.rect(w, (30, 35, 56), fila, border_radius=14)
            self.palabra(o, pg.Rect(fila.x + 16, fila.y + 22, 172, 56))
            self.texto(nombre, (fila.x + 208, fila.y + 14), self.f_titulo)
            self.texto(que, (fila.x + 208, fila.y + 58), self.f_txt, TENUE)
            if valor:
                self.texto(valor, (fila.right - 20, fila.y + 14), self.f_titulo,
                           TENUE if valor == 'NO' else COLOR['sigue'], derecha=True)
        abajo = [('sigue', 'jugar'), ('espera', 'más opciones')] + ([('alto', 'volver')] if menu.pag else [])
        x = j.x + 24
        for o, que in abajo:
            self.palabra(o, pg.Rect(x, j.y + 440, 84, 36))
            r = self.texto(que, (x + 94, j.y + 446), self.f_txt)
            x = r.right + 26
        if menu.flor is not None:
            self.palabra('fuego', pg.Rect(j.x + 24, j.y + 486, 84, 36))
            r = self.texto('Mario siempre con la flor de fuego:', (j.x + 118, j.y + 492), self.f_txt)
            self.texto('SÍ' if menu.flor else 'NO', (r.right + 10, j.y + 492), self.f_txt, COLOR['sigue'] if menu.flor else TENUE)
        if aviso:
            img = self.f_txt.render(aviso, True, COLOR['sigue'])
            caja = img.get_rect(center=(j.centerx, j.bottom - 70)).inflate(36, 22)
            pg.draw.rect(w, FONDO, caja, border_radius=caja.h // 2)
            w.blit(img, img.get_rect(center=caja.center))

    def dibujar(self, cuadro, det, mando, ultima, historial, clases, tau, fps):
        pg, w = self.pg, self.win
        w.fill(FONDO)
        # encabezado
        self.texto('Mario por voz', (24, 18), self.f_titulo)
        self.texto('Control por voz en español de un emulador NES · Grupo 9 · Deep Learning UPAO', (26, 54), self.f_sub, TENUE)
        viva = det.nivel > det.puerta
        pg.draw.circle(w, (64, 201, 120) if viva else (90, 98, 128), (1000, 36), 6)
        self.texto('Escuchando' if viva else 'En silencio', (1014, 24), self.f_txt, TEXTO if viva else TENUE)
        nombre = self.titulo_mic if len(self.titulo_mic) <= 40 else self.titulo_mic[:39] + '…'
        self.texto(nombre, (1256, 52), self.f_peq, TENUE, derecha=True)

        # juego
        if cuadro is not None:
            img = pg.surfarray.make_surface(np.ascontiguousarray(cuadro.swapaxes(0, 1)))
            w.blit(pg.transform.scale(img, self.juego.size), self.juego)
            pg.draw.rect(w, BORDE, self.juego, 2, border_radius=4)
            if mando.en_titulo and not mando.empezar:
                img = self.f_titulo.render('Di una orden para empezar', True, (14, 17, 30))
                caja = img.get_rect(center=(self.juego.centerx, self.juego.bottom - 44)).inflate(36, 16)
                pg.draw.rect(w, COLOR['sigue'], caja, border_radius=caja.h // 2)
                w.blit(img, img.get_rect(center=caja.center))
            if mando.pausado and getattr(self, 'menu', None):
                i = int(np.argmax(det.probs))
                no_entendi = det.probs[i] >= 0.5 and clases[i] == 'desconocido'
                self.dibujar_menu(self.menu, 'No entendí: di una de las palabras de color' if no_entendi else self.menu.aviso)
        else:
            self.caja(self.juego, 'Prueba de voz · sin juego')
            j = self.juego
            self.texto('Las órdenes', (j.x + 40, j.y + 56), self.f_titulo)
            self.texto('Di una palabra sola, natural, a unos 40 cm del micrófono.', (j.x + 40, j.y + 96), self.f_txt, TENUE)
            y = j.y + 136
            for o in [x for x in ['derecha', 'izquierda', 'arriba', 'alto', 'espera', 'sigue', 'fuego'] if x in clases]:
                on = ultima is not None and ultima['orden'] == o and time.perf_counter() - ultima['t_aplicado'] < 2.5
                fila = pg.Rect(j.x + 40, y, j.w - 80, 56)
                pg.draw.rect(w, COLOR[o] if on else (30, 35, 56), fila, border_radius=12)
                self.texto(ICONO[o], (fila.x + 36, fila.centery), self.f_simb, (14, 17, 30) if on else COLOR[o], centro=True)
                self.texto(o, (fila.x + 76, fila.y + 12), self.f_titulo, (14, 17, 30) if on else TEXTO)
                self.texto(f'Mario {QUE_HACE[o]}', (fila.right - 20, fila.y + 18), self.f_txt, (14, 17, 30) if on else TENUE, derecha=True)
                y += 62
            self.texto('Para jugar: python juego/mario_voz.py --rom "ruta/a/tu/rom.nes"', (j.centerx, j.bottom - 30), self.f_mono, TENUE, centro=True)

        x0, ancho = 716, 540
        # última orden
        r = pg.Rect(x0, 84, ancho, 150); self.caja(r, 'Última orden')
        if ultima and time.perf_counter() - ultima['t_aplicado'] < 2.5:
            c = COLOR[ultima['orden']]
            pg.draw.rect(w, c, (r.x + 18, r.y + 44, 6, 84), border_radius=3)
            self.texto(ICONO[ultima['orden']], (r.x + 72, r.y + 86), self.f_simb, c, centro=True)
            self.texto(ultima['orden'].upper(), (r.x + 110, r.y + 40), self.f_orden, c)
            self.texto(f"{ultima.get('que') or 'Mario ' + QUE_HACE[ultima['orden']]}{' · con ayuda del juego' if ultima.get('rapida') else ''}{' · ' + ultima['salto_txt'] if ultima.get('salto_txt') else ''} {'' if ultima.get('asistida') else f" · confianza {ultima['prob']:.0%} · {ultima['ms_total']:.0f} ms"}",
                       (r.x + 112, r.y + 108), self.f_txt, TENUE)
        else:
            self.texto('Di una orden…', (r.x + 36, r.y + 62), self.f_orden, BORDE)

        # micrófono
        r = pg.Rect(x0, 246, ancho, 78); self.caja(r, 'Micrófono')
        barra = pg.Rect(r.x + 18, r.y + 40, ancho - 130, 18)
        pg.draw.rect(w, (34, 39, 62), barra, border_radius=9)
        frac = np.clip((det.nivel + 80) / 80, 0, 1)
        col = (64, 201, 120) if det.nivel < -6 else (255, 92, 92)
        if frac > 0:
            pg.draw.rect(w, col, (barra.x, barra.y, max(18, int(barra.w * frac)), barra.h), border_radius=9)
        xp = barra.x + int(barra.w * (det.puerta + 80) / 80)
        pg.draw.line(w, TENUE, (xp, barra.y - 4), (xp, barra.bottom + 4), 2)
        self.texto(f'{det.nivel:5.1f} dBFS', (r.right - 18, r.y + 37), self.f_mono, TEXTO, derecha=True)

        # lo que escucha el modelo
        r = pg.Rect(x0, 336, ancho, 222); self.caja(r, 'Lo que escucha el modelo')
        if getattr(self, 'menu', None) is not None and self.menu.ayuda is not None:
            if self.menu.ayuda:
                pi = det.p_intencion
                self.texto(f'juego: salto {pi:.0%}', (r.x + 230, r.y + 12), self.f_peq, COLOR['arriba'] if pi >= BETA else TENUE)
            else:
                self.texto('ayuda del juego: no', (r.x + 230, r.y + 12), self.f_peq, TENUE)
        y, alto_fila = r.y + 40, 22 if len(clases) <= 8 else 20
        top = int(np.argmax(det.probs)) if det.probs.sum() > 0 else -1
        for i, cl in enumerate(clases):
            p = float(det.probs[i]) if det.probs.sum() > 0 else 0.0
            self.texto(cl, (r.x + 18, y - 2), self.f_peq, TEXTO if i == top else TENUE)
            b = pg.Rect(r.x + 120, y + 2, ancho - 200, 12)
            pg.draw.rect(w, (34, 39, 62), b, border_radius=6)
            if p > 0.005:
                pg.draw.rect(w, COLOR[cl] if i == top else (70, 78, 110), (b.x, b.y, max(12, int(b.w * p)), b.h), border_radius=6)
            self.texto(f'{p:4.0%}', (r.right - 18, y - 2), self.f_mono, TEXTO if i == top else TENUE, derecha=True)
            y += alto_fila
        xt = r.x + 120 + int((ancho - 200) * tau)
        pg.draw.line(w, (255, 255, 255), (xt, r.y + 36), (xt, r.y + 40 + alto_fila * len(clases) - 6), 1)
        self.texto(f'τ = {tau}', (xt - 18, r.y + 12), self.f_peq, TENUE)

        # mando
        r = pg.Rect(x0, 570, 250, 138); self.caja(r, 'Mando')
        quieto = mando.pausado or mando.mover == 0
        botones = [('←', 'izquierda', mando.direccion == 'izquierda' and not quieto), ('→', 'derecha', mando.direccion == 'derecha' and not quieto),
                   ('A', 'arriba', mando.salto > 0), ('B', None, mando.correr), ('START', None, mando.start > 0)]
        bx, by = r.x + 18, r.y + 44
        for k, (et, cl, on) in enumerate(botones):
            bw = 92 if et == 'START' else 40
            if k == 3:
                bx, by = r.x + 18, r.y + 90
            br = pg.Rect(bx, by, bw, 34)
            c = COLOR.get(cl, (54, 211, 204)) if on else (34, 39, 62)
            pg.draw.rect(w, c, br, border_radius=8)
            self.texto(et, br.center, self.f_txt, (14, 17, 30) if on else TENUE, centro=True)
            bx += bw + 10
        if mando.pausado:
            self.texto('pausa', (r.right - 18, r.y + 12), self.f_peq, COLOR['espera'], derecha=True)

        # historial
        r = pg.Rect(x0 + 262, 570, ancho - 262, 138); self.caja(r, 'Historial')
        y = r.y + 38
        for h in list(historial)[-4:][::-1]:
            self.texto(h['hora'], (r.x + 18, y), self.f_mono, TENUE)
            self.texto(h['orden'] + (' · asistencia' if h.get('asistida') else ''), (r.x + 98, y - 2), self.f_txt, COLOR[h['orden']])
            self.texto(f"{h['ms_total']:.0f} ms", (r.right - 18, y), self.f_mono, TENUE, derecha=True)
            y += 24
        if not historial:
            self.texto('Aún no hay órdenes', (r.x + 18, y), self.f_txt, BORDE)

        self.texto('Di «espera» para abrir el menú.   Teclas para quien acompaña: M V P F Enter R F12 Esc', (24, 722), self.f_peq, TENUE)
        self.texto(f'{fps:4.0f} fps', (1256, 4), self.f_peq, BORDE, derecha=True)
        if getattr(self, 'extra', ''):
            self.texto(self.extra, (1256, 722), self.f_peq, TEXTO, derecha=True)



# ----------------------------------------------------------------------------------------------
# Grabador: deja un registro de la partida para revisarla después (sin audio)
# ----------------------------------------------------------------------------------------------
class Grabador:
    """Guarda cada cuadro del juego en un CSV (posición, estado, vidas, botones y la orden que llegó) y,
    cuando Mario muere, una tira con las últimas imágenes para ver qué pasó."""
    ESTADO_MUERE = 0x0B                  # RAM 0x000E: Mario muriendo

    def __init__(self, sello, pygame):
        self.pg, self.sello, self.n_muertes = pygame, sello, 0
        self.f = open(REGISTROS / f'partida_{sello}.csv', 'w', newline='', encoding='utf-8')
        self.w = csv.writer(self.f)
        self.w.writerow(['cuadro', 'seg', 'mundo', 'nivel', 'x', 'y', 'estado', 'vidas', 'botones', 'orden', 'velocidad',
                         'p_intencion', 'p_arriba_voz', 'ayuda', 'rapida', 'salto',
                         'asistencia', 'p_muere', 'asistio', 'flor'])
        self.imagenes = deque(maxlen=36)  # una imagen cada 5 cuadros: los últimos 3 s
        self.muerto = False
        self.t0 = time.perf_counter()

    def cuadro(self, n, env, botones, ordenes, velocidad, p_intencion=0.0, p_arriba=0.0, ayuda=False, rapida=False,
               salto='', asistencia='', p_muere=0.0, asistio='', flor=False):
        ram = env.ram
        fila = dict(mundo=int(ram[0x075F]) + 1, nivel=int(ram[0x075C]) + 1, x=int(ram[0x6D]) * 256 + int(ram[0x86]),
                    y=int(ram[0xCE]), estado=int(ram[0x0E]), vidas=int(ram[VIDAS]) + 1)
        self.w.writerow([n, round(time.perf_counter() - self.t0, 3), fila['mundo'], fila['nivel'], fila['x'], fila['y'],
                         fila['estado'], fila['vidas'], format(botones, '08b'), '+'.join(ordenes), velocidad,
                         round(p_intencion, 3), round(p_arriba, 3), int(bool(ayuda)), int(bool(rapida)), salto,
                         asistencia or '', round(p_muere, 3), asistio, int(bool(flor))])
        if n % 5 == 0:
            self.imagenes.append(env.screen.copy())
        # lo tocó un enemigo, o cayó a un hueco (la parte alta de su altura, 0xB5, pasa de 1)
        muerto = int(ram[MODO_JUEGO]) == 1 and (fila['estado'] == self.ESTADO_MUERE or int(ram[0xB5]) >= 2)
        if muerto and not self.muerto:
            self.n_muertes += 1
            fotos = list(self.imagenes)[-36::6]   # 6 imágenes en los últimos 3 s
            tira = np.concatenate(fotos, axis=1)
            sup = self.pg.surfarray.make_surface(np.ascontiguousarray(tira.transpose(1, 0, 2)))
            self.pg.image.save(sup, str(REGISTROS / f'muerte_{self.sello}_{self.n_muertes:02d}_x{fila["x"]}.png'))
            self.w.writerow([n, '', '', '', '', '', '', '', '', f'MUERTE {self.n_muertes}', '', '', '', '', '', '', '', '', '', ''])
        self.f.flush() if n % 60 == 0 else None
        self.muerto = muerto

    def cerrar(self):
        self.f.close()

# ----------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description='Mario por voz · Grupo 9')
    ap.add_argument('--rom', help='ruta a tu copia de Super Mario Bros (.nes); no se sube a ningún lado')
    ap.add_argument('--sin-juego', action='store_true', help='solo el panel de voz')
    ap.add_argument('--mic', type=int, default=None, help='número del micrófono (ver --listar-mics)')
    ap.add_argument('--listar-mics', action='store_true')
    ap.add_argument('--wav', help='usar un archivo .wav (16 kHz, mono) en lugar del micrófono')
    ap.add_argument('--modelo', default=str(MODELO))
    ap.add_argument('--salto', type=float, default=SALTO_S)
    ap.add_argument('--consecutivas', type=int, default=CONSECUTIVAS)
    ap.add_argument('--puerta', type=float, default=PUERTA_DBFS)
    ap.add_argument('--velocidad', type=float, default=1.0, choices=VELOCIDADES, help='1, 0.75 o 0.5 de la velocidad normal')
    ap.add_argument('--practica', action='store_true', help='las vidas no bajan de 3')
    ap.add_argument('--flor', action='store_true', help='Mario siempre con la flor de fuego')
    ap.add_argument('--correr', action='store_true', help='B siempre pulsado: Mario corre')
    ap.add_argument('--asistencia', choices=['no', 'bajo', 'alto'], default='bajo',
                    help='asistencia compartida (Paso 7): la red de peligro salta o frena justo antes de morir')
    ap.add_argument('--salto-inteligente', action='store_true', help='prende el salto que elige la red (Pasos 6 y 8); viene apagado')
    ap.add_argument('--sin-ayuda', action='store_true', help='apaga la ayuda del modelo de intención (Paso 5)')
    ap.add_argument('--captura', help='guardar una captura en esta ruta tras --cuadros cuadros y salir (para pruebas)')
    ap.add_argument('--cuadros', type=int, default=120)
    a = ap.parse_args()

    if a.listar_mics:
        import sounddevice as sd
        for i, nombre in listar_microfonos():
            print(i, nombre, '(por defecto)' if i == sd.default.device[0] else '')
        return

    torch.set_num_threads(1)
    modelo = ModeloVoz(a.modelo)
    det = Detector(modelo, a.salto, a.consecutivas, BLOQUEO_S, a.puerta)

    env = None
    if a.rom and not a.sin_juego:
        rom = Path(a.rom)
        if not rom.exists():
            sys.exit(f'No encuentro la ROM: {rom}')
        from nes_py import NESEnv
        env = NESEnv(str(rom))
        env.reset()
    elif not a.sin_juego:
        print('Sin --rom: se abre solo el panel de voz. Para jugar: python juego/mario_voz.py --rom "ruta/a/tu/rom.nes"')

    mic = ArchivoComoMicrofono(a.wav, modelo.sr) if a.wav else Microfono(modelo.sr, dispositivo=a.mic)
    eventos, parar = queue.Queue(), threading.Event()
    hilo = threading.Thread(target=hilo_detector, args=(mic, det, eventos, parar), daemon=True)
    hilo.start()

    import pygame
    pygame.init()
    pan = Pantalla(pygame, mic.nombre, env is not None)
    reloj = pygame.time.Clock()
    mando, historial, ultima = Mando(), deque(maxlen=50), None
    REGISTROS.mkdir(exist_ok=True)
    sello = datetime.now().strftime('%Y%m%d_%H%M%S')
    f_csv = open(REGISTROS / f'latencias_{sello}.csv', 'w', newline='', encoding='utf-8')
    csv_w = csv.writer(f_csv)
    csv_w.writerow(['hora', 'orden', 'confianza', 'ms_modelo', 'ms_ventana_a_disparo', 'ms_disparo_a_boton', 'ms_total',
                    'p_intencion', 'rapida', 'en_menu'])
    intencion = None
    if env is not None and MODELO_INTENCION.exists():
        from intencion import Intencion
        intencion = Intencion(MODELO_INTENCION)
    salto_red = None
    if env is not None and MODELO_SALTO.exists():
        from salto import Salto
        salto_red = Salto(MODELO_SALTO)
    asist = None
    if env is not None and MODELO_PELIGRO.exists():
        from asistencia import Asistencia, NIVELES, decidir
        asist = Asistencia(MODELO_PELIGRO)
    suelo = Suelo()
    n_orden, n_asistio, p_muere = -999, -999, 0.0
    menu = MenuPausa(a.velocidad, a.practica, mic.nombre, con_mic=not a.wav, correr=a.correr,
                     asistencia=None if asist is None else a.asistencia,
                     ayuda=None if intencion is None else not a.sin_ayuda,
                     salto=None if salto_red is None else a.salto_inteligente,
                     flor=a.flor if 'fuego' in modelo.ordenes else None)
    pan.menu = menu
    reinicio = False
    lugar, probados = None, []   # dónde fue el último salto inteligente y cuáles ya se probaron ahí
    prueba_mic = None       # (micrófono anterior, hora): si el nuevo no oye nada, se vuelve al anterior
    cuadro = env.screen.copy() if env is not None else None
    grab = Grabador(sello, pygame) if env is not None else None
    n = 0
    try:
        corriendo = True
        while corriendo:
            for e in pygame.event.get():
                if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                    corriendo = False
                elif e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN:
                    mando.pulsar_start()
                    menu.abrir()
                elif e.type == pygame.KEYDOWN and e.key == pygame.K_v:
                    menu.velocidad = VELOCIDADES[(VELOCIDADES.index(menu.velocidad) + 1) % len(VELOCIDADES)]
                elif e.type == pygame.KEYDOWN and e.key == pygame.K_p:
                    menu.practica = not menu.practica
                elif e.type == pygame.KEYDOWN and e.key == pygame.K_f and menu.flor is not None:
                    menu.flor = not menu.flor
                elif e.type == pygame.KEYDOWN and e.key == pygame.K_r and env is not None:
                    env.reset(); mando = Mando()
                elif e.type == pygame.KEYDOWN and e.key == pygame.K_m and not a.wav:
                    aviso = mic.siguiente()
                    det.niveles.clear(); det.puerta = det.puerta_max
                    pan.titulo_mic = menu.nombre_mic = mic.nombre
                    print(aviso + ':', mic.nombre)
                elif e.type == pygame.KEYDOWN and e.key == pygame.K_F12:
                    pygame.image.save(pan.win, str(REGISTROS / f'captura_{datetime.now():%H%M%S}.png'))
            ordenes_cuadro, rapidas_cuadro, salto_cuadro, asistio = [], False, '', ''
            while not eventos.empty():
                ev = eventos.get()
                en_menu = mando.pausado
                ordenes_cuadro.append(ev['orden'])
                n_orden = n
                rapidas_cuadro = rapidas_cuadro or ev.get('rapida', False)
                mic_ok, prueba_mic = prueba_mic is not None, None
                if mando.pausado and ev['orden'] != 'sigue':
                    accion = menu.orden(ev['orden'])
                    ev['que'] = 'en el menú'
                    if accion == 'microfono':
                        anterior = mic.dispositivo
                        print(mic.siguiente() + ':', mic.nombre)
                        det.niveles.clear(); det.puerta = det.puerta_max
                        pan.titulo_mic = menu.nombre_mic = mic.nombre
                        menu.aviso = 'Di una orden con este micrófono (si no oigo nada en 10 s, vuelvo al de antes)'
                        prueba_mic = (anterior, time.perf_counter())
                    elif accion == 'reiniciar' and env is not None:
                        env.reset(); mando = Mando(); reinicio = True   # al volver al título arranca solo
                    elif accion == 'salir':
                        corriendo = False
                    if mic_ok:
                        menu.aviso = 'Micrófono listo: te escucho bien'
                else:
                    pausado_antes = mando.pausado
                    if (ev['orden'] == 'arriba' and salto_red is not None and menu.salto and not mando.en_titulo
                            and not mando.pausado and not menu.correr and mando.plan is None
                            and int(env.ram[0x0E]) == 8 and mando.en_suelo and mando.ultima_dir != 'izquierda'):
                        # salto inteligente: Mario está en el suelo mirando a la derecha; la red elige el salto
                        aqui = (int(env.ram[0x075F]), int(env.ram[0x075C]), int(env.ram[0x6D]) * 256 + int(env.ram[0x86]))
                        if lugar is None or aqui[:2] != lugar[:2] or abs(aqui[2] - lugar[2]) > 8:
                            lugar, probados = aqui, []
                        # si el salto anterior lo dejó en el mismo lugar, la red elige otro
                        a_cuadros, f_cuadros = salto_red.elegir(env.ram, mando.caminando(), probados)
                        probados.append((a_cuadros, f_cuadros))
                        mando.salto_elegido(a_cuadros, f_cuadros)
                        alto = 'bajo' if a_cuadros <= 6 else 'medio' if a_cuadros <= 14 else 'alto'
                        lejos = 'sin avanzar' if f_cuadros == 0 else 'avanza poco' if f_cuadros <= 20 else 'avanza mucho'
                        ev['salto_txt'] = f'salto {alto}, {lejos}'
                        salto_cuadro = f'{a_cuadros}/{f_cuadros}'
                    else:
                        mando.aplicar(ev['orden'])
                        if ev['orden'] == 'fuego' and env is not None and not mando.pausado and int(env.ram[PODER]) != CON_FLOR:
                            ev['que'] = 'sin flor: di «espera» y «fuego»'
                    if mando.pausado and not pausado_antes:
                        menu.abrir()
                ev['t_aplicado'] = time.perf_counter()
                ev['ms_total'] = (ev['t_aplicado'] - ev['t_ventana']) * 1000
                ev['hora'] = datetime.now().strftime('%H:%M:%S')
                ultima = ev
                historial.append(ev)
                csv_w.writerow([ev['hora'], ev['orden'], round(ev['prob'], 3), round(ev['ms_modelo'], 1),
                                round((ev['t_disparo'] - ev['t_ventana']) * 1000, 1),
                                round((ev['t_aplicado'] - ev['t_disparo']) * 1000, 1), round(ev['ms_total'], 1),
                                round(ev.get('p_intencion', 0.0), 3), int(ev.get('rapida', False)), int(en_menu)])
                f_csv.flush()
            if prueba_mic is not None and time.perf_counter() - prueba_mic[1] > 10:
                try:
                    mic.abrir(prueba_mic[0])
                    menu.aviso = 'No oí nada: volví al micrófono de antes'
                except Exception:
                    mic.abrir(None)
                    menu.aviso = 'No oí nada: volví al micrófono de Windows'
                det.niveles.clear(); det.puerta = det.puerta_max
                pan.titulo_mic = menu.nombre_mic = mic.nombre
                prueba_mic = None
            if env is not None and mando.pausado:
                det.p_intencion = p_muere = 0.0       # en el menú, «arriba» no lleva la ayuda del juego
            elif env is not None:
                # en el título, con el modo demostración, a veces hace falta más de un START
                mando.en_titulo = int(env.ram[MODO_JUEGO]) == 0
                if mando.en_titulo:
                    mando.pausado = False
                    if reinicio:
                        mando.empezar, reinicio = True, False
                    if mando.empezar and mando.start == 0 and n % 20 == 0:
                        mando.start = START_CUADROS
                else:
                    mando.empezar = False
                if menu.practica and int(env.ram[VIDAS]) < 2:
                    env.ram[VIDAS] = 2          # el contador empieza en 0: 2 = tres vidas
                en_suelo = suelo.cuadro(env.ram)
                if int(env.ram[0x0E]) != 8:
                    lugar = None                # murió o cambió de nivel: se olvidan los saltos probados
                if menu.flor:
                    dar_flor(env.ram, en_suelo)
                mando.correr = menu.correr
                mando.en_suelo = en_suelo
                p_muere = 0.0
                if (asist is not None and menu.asistencia in NIVELES and not mando.en_titulo and not mando.pausado
                        and not menu.correr and mando.plan is None and mando.salto == 0 and mando.en_suelo
                        and int(env.ram[0x0E]) == 8 and mando.ultima_dir != 'izquierda'):
                    p_vivo = asist.probabilidades(env.ram, mando.caminando())
                    p_muere = float(1 - p_vivo[0])
                    accion = decidir(p_vivo, NIVELES[menu.asistencia], asist.margen)
                    if accion and n - n_orden > ASISTENCIA_PAUSA and n - n_asistio > 30:
                        mando.asistir(accion)
                        n_asistio, asistio = n, accion
                        ahora = time.perf_counter()
                        ev = dict(orden='arriba' if accion == 'saltar' else 'alto', prob=p_muere, ms_modelo=0.0,
                                  t_ventana=ahora, t_disparo=ahora, t_aplicado=ahora, ms_total=0.0, asistida=True,
                                  hora=datetime.now().strftime('%H:%M:%S'),
                                  que=f"la asistencia {'saltó' if accion == 'saltar' else 'frenó'}: peligro {p_muere:.0%}")
                        ultima = ev
                        historial.append(ev)
                det.ayuda = bool(menu.ayuda)
                botones = mando.byte()
                env.step(botones)
                cuadro = env.screen
                det.p_intencion = intencion.cuadro(env.ram, menu.velocidad) if (intencion is not None and menu.ayuda) else 0.0
                grab.cuadro(n, env, botones, ordenes_cuadro, menu.velocidad, det.p_intencion,
                            float(det.probs[modelo.clases.index('arriba')]), menu.ayuda, rapidas_cuadro, salto_cuadro,
                            menu.asistencia if asist is not None else '', p_muere, asistio, menu.flor)
            mando.avanzar()
            pan.dibujar(cuadro, det, mando, ultima, historial, modelo.clases, modelo.tau, reloj.get_fps())
            pygame.display.flip()
            pan.extra = ' · '.join(([f"salto inteligente: {'sí' if menu.salto else 'no'}"] if menu.salto is not None else [])
                                   + ([f"asistencia: {({'bajo': 'baja', 'alto': 'alta'}).get(menu.asistencia, 'no')}"] if menu.asistencia is not None else [])
                                   + [f'velocidad {menu.velocidad:.0%}'] + (['práctica'] if menu.practica else []) + (['con flor'] if menu.flor else []))
            reloj.tick(60 * menu.velocidad)
            n += 1
            if a.captura and n >= a.cuadros:
                pygame.image.save(pan.win, a.captura)
                corriendo = False
    finally:
        parar.set()
        mic.cerrar()
        f_csv.close()
        if grab is not None:
            grab.cerrar()
        pygame.quit()
        if env is not None:
            env.close()


if __name__ == '__main__':
    main()
