"""Modelo de intención: a partir del estado del juego, estima si el jugador está por decir «arriba».

Lo usan el cuaderno Paso5_Modelo_intencion.ipynb (para armar el dataset y entrenar) y el juego (en vivo).
Los rasgos salen de la RAM del juego, nunca de la imagen ni del audio.
"""
import numpy as np
import torch
import torch.nn as nn

# Direcciones de la RAM de Super Mario Bros
MODO_JUEGO, PAUSA, ESTADO = 0x0770, 0x0776, 0x000E
EN_AIRE, VEL_X, VEL_Y = 0x001D, 0x0057, 0x009F
ENEM_ACTIVO, ENEM_TIPO, ENEM_PAG, ENEM_X, ENEM_Y = 0x000F, 0x0016, 0x006E, 0x0087, 0x00CF
BLOQUES = 0x0500                      # 2 páginas de 13 filas × 16 columnas con los bloques del nivel
FILAS_SUELO = (11, 12)
MIRAR_COLUMNAS = 10                   # cuánto mira hacia adelante: 10 bloques = 160 px
SIN = 2.0                             # valor para «no hay nada cerca» (las distancias van en unidades de 100 px)

NOMBRES = ['vel_x', 'vel_y', 'en_aire', 'y',
           'e1_dx', 'e1_dy', 'e1_hay', 'e2_dx', 'e2_dy', 'e2_hay', 'atras_dx',
           'hueco_dx', 'muro_dx', 'muro_alto', 'velocidad_juego']
N_RASGOS = len(NOMBRES)


def firmado(v):
    v = int(v)
    return v - 256 if v > 127 else v


def jugando(ram):
    """Cuadros que sirven: partida en curso, sin pausa, Mario en estado normal."""
    return int(ram[MODO_JUEGO]) == 1 and int(ram[PAUSA]) == 0 and int(ram[ESTADO]) == 8


def bloque(ram, col, fila):
    c = col % 32
    return int(ram[BLOQUES + (c // 16) * 0xD0 + fila * 16 + (c % 16)]) != 0


def rasgos(ram, velocidad_juego=1.0):
    x = int(ram[0x6D]) * 256 + int(ram[0x86])
    y = int(ram[0xCE])
    # enemigos: los dos más cercanos por delante (hasta 2.5 pantallas de bloque) y el más cercano por detrás
    adelante, atras = [], SIN
    for k in range(5):
        if not ram[ENEM_ACTIVO + k]:
            continue
        ex = int(ram[ENEM_PAG + k]) * 256 + int(ram[ENEM_X + k])
        dx, dy = (ex - x) / 100, (int(ram[ENEM_Y + k]) - y) / 100
        if -0.32 <= dx <= SIN:
            if dx >= 0:
                adelante.append((dx, dy))
            else:
                atras = min(atras, -dx)
    adelante.sort()
    e = adelante + [(SIN, 0.0)] * 2
    # hueco y muro por delante, leyendo los bloques del nivel
    col = (x + 8) // 16
    fila_pies = max(0, min(10, y // 16 - 1))
    hueco, muro, alto = SIN, SIN, 0
    for d in range(1, MIRAR_COLUMNAS + 1):
        c = col + d
        if hueco == SIN and not any(bloque(ram, c, f) for f in FILAS_SUELO):
            hueco = d * 16 / 100
        if muro == SIN and bloque(ram, c, fila_pies):
            muro = d * 16 / 100
            f = fila_pies
            while f >= 0 and bloque(ram, c, f):
                alto += 1; f -= 1
    return np.array([firmado(ram[VEL_X]) / 40, firmado(ram[VEL_Y]) / 5, min(int(ram[EN_AIRE]), 2) / 2, y / 240,
                     e[0][0], e[0][1], float(e[0][0] < SIN), e[1][0], e[1][1], float(e[1][0] < SIN), atras,
                     hueco, muro, alto / 4, velocidad_juego], np.float32)


class RedIntencion(nn.Module):
    """MLP chica: rasgos del cuadro actual → probabilidad de que el jugador diga «arriba» en los próximos 0.5 s.
    En el Paso 5 una GRU con 12 cuadros de historia no la superó, así que queda la más simple."""

    def __init__(self, n=N_RASGOS, oculto=32):
        super().__init__()
        self.red = nn.Sequential(nn.Linear(n, oculto), nn.ReLU(), nn.Linear(oculto, 16), nn.ReLU(), nn.Linear(16, 1))

    def forward(self, x):                 # x: (lote, N_RASGOS)
        return self.red(x).squeeze(-1)


class Intencion:
    """Uso en vivo: se le da la RAM cada cuadro y devuelve la probabilidad."""

    def __init__(self, ruta):
        ck = torch.load(ruta, map_location='cpu', weights_only=True)
        self.red = RedIntencion(oculto=ck['oculto'])
        self.red.load_state_dict(ck['pesos']); self.red.eval()
        self.mu, self.sigma = np.array(ck['mu'], np.float32), np.array(ck['sigma'], np.float32)
        self.p = 0.0

    def cuadro(self, ram, velocidad_juego):
        if not jugando(ram):
            self.p = 0.0
            return self.p
        r = (rasgos(ram, velocidad_juego) - self.mu) / self.sigma
        with torch.no_grad():
            self.p = float(torch.sigmoid(self.red(torch.from_numpy(r)[None]))[0])
        return self.p


# ----------------------------------------------------------------------------------------------
# Reproducir una partida grabada por el juego (registros/partida_*.csv)
# ----------------------------------------------------------------------------------------------
VIDAS = 0x075A


def leer_partida(ruta):
    import csv
    return [r for r in csv.DictReader(open(ruta, encoding='utf-8')) if not r['orden'].startswith('MUERTE')]


def reproducir(ruta, rom, al_cuadro=None):
    """Vuelve a jugar una partida con los mismos botones, cuadro por cuadro. El emulador es determinista, así
    que el juego sale idéntico y se puede leer la RAM completa (enemigos, bloques) que el registro no guardó.
    Solo se usan los cuadros en que la posición de Mario coincide con la grabada; si deja de coincidir, se
    espera a un reinicio del juego (x = y = estado = 0) para volver a empezar igual que ella."""
    from nes_py import NESEnv
    filas = leer_partida(ruta)
    e = NESEnv(str(rom)); e.reset()
    ok = np.zeros(len(filas), bool); sinc, prev = True, None
    cero = lambda q: q['x'] == '0' and q['y'] == '0' and q['estado'] == '0'
    for i, r in enumerate(filas):
        if not sinc and cero(r) and prev is not None and not cero(prev):
            e.reset(); sinc = True
        if sinc:
            if r['vidas'] == '3' and int(e.ram[VIDAS]) < 2:
                e.ram[VIDAS] = 2                       # modo práctica del juego
            e.step(int(r['botones'], 2))
            x, y = int(e.ram[0x6D]) * 256 + int(e.ram[0x86]), int(e.ram[0xCE])
            if (x, y) != (int(r['x']), int(r['y'])):
                sinc = False
            else:
                ok[i] = True
                if al_cuadro:
                    al_cuadro(i, r, e.ram)
        prev = r
    e.close()
    return filas, ok
