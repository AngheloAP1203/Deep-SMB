"""Salto inteligente: el jugador decide CUÁNDO saltar («arriba») y una red decide CÓMO.

La red mira un mapa local del nivel alrededor de Mario (bloques y enemigos, leídos de la RAM) y elige uno de
los saltos candidatos: cuántos cuadros mantener A y cuántos cuadros avanzar a la derecha. Se entrena en
Paso6_Salto_inteligente.ipynb con saltos probados en el emulador: desde estados reales de nuestras partidas
se prueban todos los candidatos y se mira cuáles terminan con Mario vivo y cuánto avanzó. Cada candidato
avanza solo sus cuadros en el aire. Al caer, si Mario venía caminando («sigue»), vuelve a caminar; si estaba
quieto, se queda donde aterrizó. Así el salto no corta el ritmo del jugador.
"""
import numpy as np
import torch
import torch.nn as nn

import intencion as I

# candidatos: (cuadros con A, cuadros avanzando a la derecha)
A_CUADROS = [6, 14, 22, 30]
AVANCE_CUADROS = [0, 10, 20, 30, 45]
CANDIDATOS = [(a, f) for a in A_CUADROS for f in AVANCE_CUADROS]
FIJO = CANDIDATOS.index((30, 45))           # el salto de siempre del juego (A 0.5 s, avanza 0.75 s)
VERTICAL = CANDIDATOS.index((30, 0))        # salta sin avanzar
HORIZONTE = 90                              # cuadros que se simulan después de empezar el salto (1.5 s)
DERECHA, BOTON_A = 128, 1

FILAS, COLS, COL_ATRAS = 13, 16, 2          # mapa: 13 filas × 16 columnas, desde 2 columnas detrás de Mario
N_ESCALARES = 5


def muerto(ram):
    return int(ram[I.ESTADO]) == 0x0B or int(ram[0xB5]) >= 2      # tocado por un enemigo o cayó al hueco


def posicion(ram):
    return int(ram[0x6D]) * 256 + int(ram[0x86]), int(ram[0xCE])


def en_suelo(ram):
    return int(ram[I.EN_AIRE]) == 0


def mapa(ram, caminando):
    """Devuelve (3, FILAS, COLS) con bloques, enemigos y hacia dónde van los enemigos, y 5 escalares."""
    x, y = posicion(ram)
    col0 = (x + 8) // 16 - COL_ATRAS
    m = np.zeros((3, FILAS, COLS), np.float32)
    for j in range(COLS):
        for f in range(FILAS):
            m[0, f, j] = I.bloque(ram, col0 + j, f)
    for k in range(5):
        if not ram[I.ENEM_ACTIVO + k]:
            continue
        ex = int(ram[I.ENEM_PAG + k]) * 256 + int(ram[I.ENEM_X + k])
        j, f = (ex + 8) // 16 - col0, int(ram[I.ENEM_Y + k]) // 16 - 1
        if 0 <= j < COLS and 0 <= f < FILAS:
            m[1, f, j] = 1.0
            m[2, f, j] = np.sign(I.firmado(ram[0x58 + k]))
    esc = np.array([I.firmado(ram[I.VEL_X]) / 40, I.firmado(ram[I.VEL_Y]) / 5, ((x + 8) % 16) / 16, y / 240,
                    float(caminando)], np.float32)
    return m, esc


class Plan:
    """Los botones de un salto cuadro a cuadro. El juego usa esta misma clase, así que juega igual que el simulador."""

    def __init__(self, a, f, caminando):
        self.a, self.f, self.caminando, self.t, self.despego, self.reanudo = a, f, caminando, 0, False, False

    def botones(self, en_suelo_ahora):
        """Botones de este cuadro. Devuelve None cuando el salto terminó (cayó y, si caminaba, ya retomó)."""
        t = self.t
        if not en_suelo_ahora:
            self.despego = True
        cayo = (self.despego and en_suelo_ahora) or (not self.despego and t > self.a)
        if t >= self.f and cayo:
            self.reanudo = True
        if self.reanudo and t >= self.a:
            return None
        self.t += 1
        derecha = t < self.f or (self.caminando and self.reanudo)
        return (BOTON_A if t < self.a else 0) | (DERECHA if derecha else 0)


def probar(env, caminando):
    """Desde el estado actual (ya guardado con env._backup()), prueba cada candidato. Devuelve, por candidato,
    si Mario sigue vivo al final del horizonte y cuántos píxeles avanzó."""
    vivo = np.zeros(len(CANDIDATOS), bool)
    avance = np.zeros(len(CANDIDATOS), np.float32)
    for c, (a, f) in enumerate(CANDIDATOS):
        env._restore()
        x0, _ = posicion(env.ram)
        ok = True
        plan = Plan(a, f, caminando)
        for t in range(HORIZONTE):
            b = plan.botones(en_suelo(env.ram)) if plan is not None else None
            if b is None:
                plan = None
                b = DERECHA if caminando else 0          # después del salto: sigue caminando o se queda quieto
            env.step(b)
            if muerto(env.ram):
                ok = False
                break
        vivo[c], avance[c] = ok, posicion(env.ram)[0] - x0
    env._restore()
    return vivo, avance


def generar(args):
    """Vuelve a jugar una partida y, en los cuadros elegidos, prueba todos los saltos. Para multiprocessing."""
    ruta, rom, elegir, semilla = args
    from nes_py import NESEnv
    rng = np.random.default_rng(semilla)
    filas = I.leer_partida(ruta)
    arriba = np.array(['arriba' in r['orden'] for r in filas])
    pronto = np.zeros(len(filas), bool)              # dirá «arriba» en los próximos 10 cuadros
    for i in np.where(arriba)[0]:
        pronto[max(0, i - 10):i + 1] = True
    e = NESEnv(str(rom)); e.reset()
    out = dict(mapa=[], esc=[], vivo=[], avance=[], cuadro=[], pronto=[], caminando=[])
    sinc, prev = True, None
    cero = lambda q: q['x'] == '0' and q['y'] == '0' and q['estado'] == '0'
    for i, r in enumerate(filas):
        if not sinc and cero(r) and prev is not None and not cero(prev):
            e.reset(); sinc = True
        if sinc:
            if r['vidas'] == '3' and int(e.ram[I.VIDAS]) < 2:
                e.ram[I.VIDAS] = 2
            e.step(int(r['botones'], 2))
            if posicion(e.ram) != (int(r['x']), int(r['y'])):
                sinc = False
            elif I.jugando(e.ram) and en_suelo(e.ram):
                ras = I.rasgos(e.ram)
                cerca = min(ras[4], ras[11], ras[12]) < 1.6        # enemigo, hueco o muro a menos de 160 px
                if (pronto[i] and rng.random() < elegir['pronto']) or (cerca and rng.random() < elegir['cerca']):
                    caminando = bool(int(r['botones'], 2) & DERECHA)   # lo que hacía el jugador en ese cuadro
                    m, esc = mapa(e.ram, caminando)
                    e._backup()
                    vivo, avance = probar(e, caminando)
                    for k, v in [('mapa', m), ('esc', esc), ('vivo', vivo), ('avance', avance), ('cuadro', i),
                                 ('pronto', pronto[i]), ('caminando', caminando)]:
                        out[k].append(v)
        prev = r
    e.close()
    return {k: np.array(v) for k, v in out.items()}


def convs(bn=False):
    """Dos convoluciones 3×3 (16 y 32 filtros) y max-pooling. Con bn=True lleva batch normalization tras cada una
    (Paso 8, regularización); sin ella las capas quedan igual que en los Pasos 6 y 7."""
    capas = []
    for c_in, c_out in [(3, 16), (16, 32)]:
        capas += [nn.Conv2d(c_in, c_out, 3, padding=1)] + ([nn.BatchNorm2d(c_out)] if bn else []) + [nn.ReLU()]
    return nn.Sequential(*capas, nn.MaxPool2d(2))


class RedSalto(nn.Module):
    """CNN chica sobre el mapa local + escalares → por candidato: probabilidad de seguir vivo y avance esperado."""

    def __init__(self, n=len(CANDIDATOS), bn=False, dropout=0.0):
        super().__init__()
        self.conv = convs(bn)
        self.fc = nn.Sequential(nn.Linear(32 * (FILAS // 2) * (COLS // 2) + N_ESCALARES, 64), nn.ReLU(),
                                *([nn.Dropout(dropout)] if dropout else []))
        self.vivo = nn.Linear(64, n)
        self.avance = nn.Linear(64, n)

    def forward(self, m, esc):
        h = self.fc(torch.cat([self.conv(m).flatten(1), esc], 1))
        return self.vivo(h), self.avance(h)


def elegir_salto(logit_vivo, avance, castigo=2.0):
    """Utilidad = p(vivo) · avance − (1 − p(vivo)) · castigo  (avance en unidades de 100 px)."""
    p = torch.sigmoid(logit_vivo)
    return torch.argmax(p * avance - (1 - p) * castigo, -1)


class Salto:
    """Uso en vivo en el juego."""

    def __init__(self, ruta):
        ck = torch.load(ruta, map_location='cpu', weights_only=True)
        self.red = RedSalto(**ck.get('arquitectura', {})); self.red.load_state_dict(ck['pesos']); self.red.eval()
        self.castigo = ck.get('castigo', 2.0)

    def elegir(self, ram, caminando, probados=()):
        """El salto de mayor utilidad. «probados»: los que ya se intentaron en este lugar sin avanzar."""
        m, esc = mapa(ram, caminando)
        with torch.no_grad():
            lv, av = self.red(torch.from_numpy(m)[None], torch.from_numpy(esc)[None])
        p = torch.sigmoid(lv[0])
        u = p * av[0] - (1 - p) * self.castigo            # lo mismo que elegir_salto
        quedan = [k for k in range(len(CANDIDATOS)) if tuple(CANDIDATOS[k]) not in probados] or range(len(CANDIDATOS))
        return CANDIDATOS[max(quedan, key=lambda k: float(u[k]))]
