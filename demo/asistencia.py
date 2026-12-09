"""Asistencia compartida (Paso 7): una red de peligro corrige a Mario justo antes de que muera.

El jugador sigue mandando con la voz. En cada cuadro, una CNN mira el mapa local del nivel (el mismo de salto.py)
y estima, para 4 maneras de seguir, si Mario seguirá vivo dentro de 70 cuadros (1.2 s):

    seguir   — lo que hace ahora (caminar o quedarse quieto)
    saltar   — saltar ya (A 0.5 s) y seguir como iba
    esperar  — seguir 10 cuadros más y recién saltar
    frenar   — soltar la dirección

La asistencia actúa solo cuando «seguir» es peligroso y «saltar ya» lo salva, pero «esperar» ya no: es decir,
en el último momento seguro. Así no salta antes de tiempo (que es como murió el jugador en sus partidas).
Las etiquetas salen del emulador, desde estados reales de nuestras partidas.
"""
import numpy as np
import torch
import torch.nn as nn

import intencion as I
import salto as S

POLITICAS = ['seguir', 'saltar', 'esperar', 'frenar']
HORIZONTE = 70
ESPERA = 10
SALTO_A = 30
BOTON_B = 2
NIVELES = {'bajo': 0.85, 'alto': 0.6}      # umbral de p(muere si sigue) para intervenir


def botones_politica(politica, caminando, t, plan, en_suelo):
    """Botones del cuadro t para una política. plan es un salto.Plan (o None) que se crea al empezar el salto."""
    seguir = S.DERECHA if caminando else 0
    if politica == 'seguir':
        return seguir, plan
    if politica == 'frenar':
        return 0, plan
    if politica == 'esperar' and t < ESPERA:
        return seguir, plan
    if plan is None:
        plan = S.Plan(SALTO_A, 999 if caminando else 0, caminando)
    if plan is not False:
        b = plan.botones(en_suelo)
        if b is not None:
            return b, plan
        plan = False                                  # terminó el salto
    return seguir, plan


def probar(env, caminando):
    vivo = np.zeros(len(POLITICAS), bool)
    for k, pol in enumerate(POLITICAS):
        env._restore()
        plan, ok = None, True
        for t in range(HORIZONTE):
            b, plan = botones_politica(pol, caminando, t, plan, S.en_suelo(env.ram))
            env.step(b)
            if S.muerto(env.ram):
                ok = False
                break
        vivo[k] = ok
    env._restore()
    return vivo


def generar(args):
    """Vuelve a jugar una partida y en cuadros al azar (Mario en el suelo, sin correr) prueba las 4 políticas."""
    ruta, rom, prob, semilla = args
    from nes_py import NESEnv
    rng = np.random.default_rng(semilla)
    filas = I.leer_partida(ruta)
    e = NESEnv(str(rom)); e.reset()
    out = dict(mapa=[], esc=[], vivo=[], cuadro=[], caminando=[])
    sinc, prev = True, None
    cero = lambda q: q['x'] == '0' and q['y'] == '0' and q['estado'] == '0'
    for i, r in enumerate(filas):
        if not sinc and cero(r) and prev is not None and not cero(prev):
            e.reset(); sinc = True
        if sinc:
            if r['vidas'] == '3' and int(e.ram[I.VIDAS]) < 2:
                e.ram[I.VIDAS] = 2
            b = int(r['botones'], 2)
            e.step(b)
            if S.posicion(e.ram) != (int(r['x']), int(r['y'])):
                sinc = False
            elif I.jugando(e.ram) and S.en_suelo(e.ram) and not b & BOTON_B and rng.random() < prob:
                caminando = bool(b & S.DERECHA)
                m, esc = S.mapa(e.ram, caminando)
                e._backup()
                vivo = probar(e, caminando)
                for k, v in [('mapa', m), ('esc', esc), ('vivo', vivo), ('cuadro', i), ('caminando', caminando)]:
                    out[k].append(v)
        prev = r
    e.close()
    return {k: np.array(v) for k, v in out.items()}


class RedPeligro(nn.Module):
    """CNN sobre el mapa local + escalares → logit de «sigue vivo» para cada política."""

    def __init__(self, n=len(POLITICAS)):
        super().__init__()
        self.conv = nn.Sequential(nn.Conv2d(3, 16, 3, padding=1), nn.ReLU(),
                                  nn.Conv2d(16, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2))
        self.fc = nn.Sequential(nn.Linear(32 * (S.FILAS // 2) * (S.COLS // 2) + S.N_ESCALARES, 64), nn.ReLU(),
                                nn.Linear(64, n))

    def forward(self, m, esc):
        return self.fc(torch.cat([self.conv(m).flatten(1), esc], 1))


def decidir(p_vivo, umbral, margen=0.2):
    """p_vivo: probabilidades (seguir, saltar, esperar, frenar). Devuelve 'saltar', 'frenar' o None."""
    seguir, saltar, esperar, frenar = p_vivo
    if 1 - seguir < umbral:
        return None
    if saltar >= 0.5 and saltar - esperar >= margen:
        return 'saltar'                           # último momento seguro para saltar
    if saltar < 0.5 and frenar >= 0.5 and frenar - seguir >= margen:
        return 'frenar'
    return None


class Asistencia:
    """Uso en vivo en la demo."""

    def __init__(self, ruta):
        ck = torch.load(ruta, map_location='cpu', weights_only=True)
        self.red = RedPeligro(); self.red.load_state_dict(ck['pesos']); self.red.eval()
        self.margen = ck.get('margen', 0.2)

    def probabilidades(self, ram, caminando):
        m, esc = S.mapa(ram, caminando)
        with torch.no_grad():
            return torch.sigmoid(self.red(torch.from_numpy(m)[None], torch.from_numpy(esc)[None]))[0].numpy()
