"""Paso 9: datos y prueba de la red de peligro con las partidas nuevas, todos los niveles y un horizonte más largo.

Lo usa Paso9_Peligro_horizonte.ipynb. Está en un módulo porque en Windows los procesos en paralelo necesitan
importar las funciones.
"""
import numpy as np
import torch

import asistencia as AS
import intencion as I
import salto as S

EXTRA = 50                     # cuadros que se mira después de los 70 del Paso 7
ANTES, DESPUES = 180, 120      # la prueba de las muertes: desde 3 s antes hasta 2 s después


def probar(env, caminando):
    """Las 4 políticas del Paso 7 desde el estado guardado. Devuelve dos etiquetas por política:
    corta: sigue vivo a los 70 cuadros (la del Paso 7);
    larga: además, desde ahí alguna reacción (seguir, saltar o frenar) lo deja vivo 50 cuadros más.
    «seguir» lleva siempre la corta: es la que dice si hay peligro ahora."""
    corta, larga = np.zeros(4, bool), np.zeros(4, bool)
    for k, pol in enumerate(AS.POLITICAS):
        for intento, despues in enumerate(['seguir', 'saltar', 'frenar']):
            env._restore()
            plan, plan2, vivo = None, None, True
            for t in range(AS.HORIZONTE + (EXTRA if k else 0)):
                if t < AS.HORIZONTE:
                    b, plan = AS.botones_politica(pol, caminando, t, plan, S.en_suelo(env.ram))
                else:
                    b, plan2 = AS.botones_politica(despues, caminando, t - AS.HORIZONTE, plan2, S.en_suelo(env.ram))
                env.step(b)
                if t == AS.HORIZONTE - 1:
                    corta[k] = not S.muerto(env.ram)
                if S.muerto(env.ram):
                    vivo = False
                    break
            if vivo:
                larga[k] = True
                break
            if k == 0 or not corta[k]:
                break                      # murió antes de los 70: las otras reacciones no cambian nada
    env._restore()
    return corta, larga


def recorrer(ruta, rom):
    """Vuelve a jugar una partida y entrega (índice, fila, emulador) antes de cada cuadro, mientras el emulador
    coincida con lo grabado. Es la misma reproducción del Paso 7, más la flor de fuego de las partidas nuevas."""
    from nes_py import NESEnv
    from demo_voz import dar_flor
    filas = I.leer_partida(ruta)
    e = NESEnv(str(rom)); e.reset()
    cero = lambda q: q['x'] == '0' and q['y'] == '0' and q['estado'] == '0'
    sinc, prev = True, None
    for i, r in enumerate(filas):
        if not sinc and cero(r) and prev is not None and not cero(prev):
            e.reset(); sinc = True
        if sinc:
            yield i, r, e, filas
            if r['vidas'] == '3' and int(e.ram[I.VIDAS]) < 2:
                e.ram[I.VIDAS] = 2
            if r.get('flor') == '1':
                dar_flor(e.ram, S.en_suelo(e.ram))
            e.step(int(r['botones'], 2))
            if S.posicion(e.ram) != (int(r['x']), int(r['y'])):
                sinc = False
        prev = r
    e.close()


def generar(args):
    ruta, rom, prob, semilla = args
    rng = np.random.default_rng(semilla)
    out = dict(mapa=[], esc=[], corta=[], larga=[], nivel=[])
    for i, r, e, _ in recorrer(ruta, rom):
        b = int(r['botones'], 2)
        if I.jugando(e.ram) and S.en_suelo(e.ram) and not b & AS.BOTON_B and rng.random() < prob:
            caminando = bool(b & S.DERECHA)
            m, esc = S.mapa(e.ram, caminando)
            e._backup()
            corta, larga = probar(e, caminando)
            for k, v in [('mapa', m), ('esc', esc), ('corta', corta), ('larga', larga),
                         ('nivel', int(e.ram[0x075F]) * 4 + int(e.ram[0x075C]))]:
                out[k].append(v)
    return {k: np.array(v) for k, v in out.items()}


def generar_corta(args):
    """Como `generar`, pero solo con la etiqueta corta: tarda mucho menos (Paso 10)."""
    ruta, rom, prob, semilla = args
    rng = np.random.default_rng(semilla)
    out = dict(mapa=[], esc=[], corta=[], nivel=[])
    for i, r, e, _ in recorrer(ruta, rom):
        b = int(r['botones'], 2)
        if I.jugando(e.ram) and S.en_suelo(e.ram) and not b & AS.BOTON_B and rng.random() < prob:
            caminando = bool(b & S.DERECHA)
            m, esc = S.mapa(e.ram, caminando)
            e._backup()
            for k, v in [('mapa', m), ('esc', esc), ('corta', AS.probar(e, caminando)),
                         ('nivel', int(e.ram[0x075F]) * 4 + int(e.ram[0x075C]))]:
                out[k].append(v)
    return {k: np.array(v) for k, v in out.items()}


def repetir_muerte(e, filas, desde, muerte, red, umbral):
    """Repite los botones del jugador y deja actuar a la asistencia con las reglas de la demo. Después del momento de
    la muerte ya no hay botones del jugador: Mario sigue caminando (o quieto) y solo actúa la asistencia."""
    plan, frenado, n_orden, n_asist, n_int, b0 = None, False, -999, -999, 0, 0
    for j in range(desde, muerte + DESPUES):
        if j < muerte:
            r = filas[j]
            b = int(r['botones'], 2); b0 = b & S.DERECHA
            if r['orden']:
                n_orden, plan, frenado = j, None, False
        else:
            b = b0
        if frenado:
            b &= ~S.DERECHA
        suelo = S.en_suelo(e.ram)
        if plan is not None:
            pb = plan.botones(suelo)
            if pb is None or (suelo and plan.t > plan.a):
                plan = None
            else:
                b = pb
        elif (red is not None and suelo and I.jugando(e.ram) and not b & AS.BOTON_B
              and j - n_orden > 15 and j - n_asist > 30):
            caminando = bool(b & S.DERECHA)
            a = AS.decidir(p_vivo(red, e.ram, caminando), umbral)
            if a == 'saltar':
                plan = S.Plan(AS.SALTO_A, 999 if caminando else 0, caminando); b = plan.botones(suelo)
            elif a == 'frenar':
                frenado = True; b &= ~S.DERECHA
            if a:
                n_asist, n_int = j, n_int + 1
        e.step(b)
        if S.muerto(e.ram):
            return False, n_int
    return True, n_int


def p_vivo(red, ram, caminando):
    m, esc = S.mapa(ram, caminando)
    with torch.no_grad():
        return torch.sigmoid(red(torch.from_numpy(m)[None], torch.from_numpy(esc)[None]))[0].numpy()


def evaluar(args):
    """Prueba varias redes en una partida que no vieron. redes: {nombre: (arquitectura, pesos)}. Devuelve las muertes repetidas y
    cuántas veces actuaría cada red en el juego normal."""
    ruta, rom, redes = args
    torch.set_num_threads(1)
    mods = {}
    for nombre, (arq, pesos) in redes.items():
        mods[nombre] = AS.RedPeligro(**arq); mods[nombre].load_state_dict(pesos); mods[nombre].eval()
    # primera pasada: en qué cuadros muere
    muertes, antes, jugados = [], False, 0
    for i, r, e, _ in recorrer(ruta, rom):
        ahora = S.muerto(e.ram) and int(e.ram[I.MODO_JUEGO]) == 1
        if ahora and not antes:
            muertes.append(i)
        antes = ahora
    inicio = {m - ANTES: m for m in muertes if m > ANTES}
    res, n_act, n_orden = [], {(n, v): 0 for n in mods for v in AS.NIVELES}, -999
    ult = {k: -999 for k in n_act}
    for i, r, e, filas in recorrer(ruta, rom):
        if r['orden']:
            n_orden = i
        if i in inicio:
            e._backup()
            casos = [('sin asistencia', '', None, None)] + [(n, v, red, u) for n, red in mods.items() for v, u in AS.NIVELES.items()]
            for n, nivel, red, umbral in casos:
                e._restore()
                vivo, n_int = repetir_muerte(e, filas, i, inicio[i], red, umbral)
                res.append(dict(red=n, nivel=nivel, cuadro=inicio[i], mundo=f"{r['mundo']}-{r['nivel']}", x=int(r['x']),
                                vivo=vivo, intervenciones=n_int))
            e._restore()
        if not I.jugando(e.ram):
            continue
        jugados += 1
        b = int(r['botones'], 2)
        if S.en_suelo(e.ram) and not b & AS.BOTON_B and i - n_orden > 15:
            caminando = bool(b & S.DERECHA)
            m, esc = (torch.from_numpy(t)[None] for t in S.mapa(e.ram, caminando))
            for n, red in mods.items():
                with torch.no_grad():
                    pv = torch.sigmoid(red(m, esc))[0].numpy()
                for nivel, umbral in AS.NIVELES.items():
                    if i - ult[n, nivel] > 30 and AS.decidir(pv, umbral):
                        ult[n, nivel] = i; n_act[n, nivel] += 1
    return res, [dict(red=n, nivel=v, veces=c, minutos=jugados / 3600) for (n, v), c in n_act.items()]


# ---------- todos los niveles ----------
def explorar(args):
    """El explorador del Paso 8 (explorar.py), con dos cambios: en cada estado prueba solo las 4 políticas con las dos
    etiquetas, y guarda sus muertes (los botones desde el inicio del nivel) para repetirlas después con la asistencia."""
    import explorar as X
    from nes_py import NESEnv
    mundo, num, rom, semilla, max_muestras, max_cuadros, max_muertes = args
    rng = np.random.default_rng(semilla)
    e = NESEnv(str(rom)); X.ir_a_nivel(e, mundo, num)
    out = dict(mapa=[], esc=[], corta=[], larga=[], x=[])
    log, ordenes, seguros, muertes = [], [], [0], []
    e._backup()
    caminando, cambio, plan, fallas, x_max, sin_avanzar, pasos, meta, n_muertes = True, 0, None, 0, 0, 0, 0, 0, 0
    while pasos < max_cuadros and len(out['x']) < max_muestras:
        ram = e.ram
        if X.nivel(ram) != (mundo, num) or int(ram[I.ESTADO]) in (4, 5):
            meta = 1
            break
        X.fijar(ram)
        suelo, orden = S.en_suelo(ram), ''
        if plan is None and suelo and I.jugando(ram) and rng.random() < 0.03:
            m, esc = S.mapa(ram, caminando)
            e._backup()
            corta, larga = probar(e, caminando)
            for k, v in [('mapa', m), ('esc', esc), ('corta', corta), ('larga', larga), ('x', S.posicion(ram)[0])]:
                out[k].append(v)
            seguros.append(len(log)); fallas = 0 if corta.any() else 99
        if plan is None and suelo:
            if cambio <= 0:
                caminando, cambio = rng.random() < 0.8, int(rng.integers(20, 120))
            cerca = I.jugando(ram) and min(I.rasgos(ram)[[4, 11, 12]]) < 0.8
            if (caminando and rng.random() < (0.12 if cerca else 0.015)) or sin_avanzar > 240:
                a, f = S.CANDIDATOS[int(rng.integers(len(S.CANDIDATOS)))]
                if sin_avanzar > 240:
                    (a, f), sin_avanzar = (30, 45), 0
                plan, orden = S.Plan(a, f, caminando), 'arriba'
        b = plan.botones(suelo) if plan is not None else None
        if b is None:
            plan, b = None, (S.DERECHA if caminando else 0)
        cambio -= 1
        e.step(b); log.append(b); ordenes.append(orden); pasos += 1
        x2 = S.posicion(e.ram)[0]
        if x2 > x_max and I.jugando(e.ram):
            x_max, sin_avanzar = x2, 0
        else:
            sin_avanzar += 1
        if S.muerto(e.ram):
            n_muertes += 1; fallas += 1; plan = None
            # se guardan muertes repartidas por el nivel: una por cada tramo de 100 px
            if len(log) > ANTES + 30 and len(muertes) < max_muertes and all(abs(x2 - mm[2]) >= 100 for mm in muertes):
                muertes.append((list(log), list(ordenes), x2))
            if fallas > 6 and len(seguros) > 1:
                tope = seguros[-1] - 120
                while len(seguros) > 1 and seguros[-1] > tope:
                    seguros.pop()
                fallas = 0
                e.close(); e = NESEnv(str(rom)); X.ir_a_nivel(e, mundo, num)
                for bb in log[:seguros[-1]]:
                    X.fijar(e.ram); e.step(bb)
                pasos += seguros[-1]; e._backup()
            else:
                e._restore()
            del log[seguros[-1]:]; del ordenes[seguros[-1]:]
    e.close()
    res = {k: np.array(v) for k, v in out.items()}
    return res, muertes, (mundo, num, x_max, n_muertes, meta, pasos)


def evaluar_nivel(args):
    """Repite las muertes del explorador en un nivel: 3 s antes de cada una entra la asistencia, como en `evaluar`."""
    import explorar as X
    from nes_py import NESEnv
    mundo, num, rom, muertes, redes = args
    torch.set_num_threads(1)
    mods = {}
    for nombre, (arq, pesos) in redes.items():
        mods[nombre] = AS.RedPeligro(**arq); mods[nombre].load_state_dict(pesos); mods[nombre].eval()
    res = []
    for log, ordenes, x in muertes:
        e = NESEnv(str(rom)); X.ir_a_nivel(e, mundo, num)
        filas = [dict(botones=format(b, '08b'), orden=o) for b, o in zip(log, ordenes)]
        desde = len(log) - ANTES
        for b in log[:desde]:
            X.fijar(e.ram); e.step(b)
        e._backup()
        casos = [('sin asistencia', '', None, None)] + [(n, v, r, u) for n, r in mods.items() for v, u in AS.NIVELES.items()]
        for n, nivel, red, umbral in casos:
            e._restore()
            vivo, n_int = repetir_muerte(e, filas, desde, len(log), red, umbral)
            res.append(dict(red=n, nivel=nivel, juego=f'{mundo}-{num}', x=x, vivo=vivo, intervenciones=n_int))
        e.close()
    return res
