"""Explorador automático (Paso 8): genera datos de salto y de peligro en los 32 niveles sin que nadie juegue.

Un jugador simulado recorre cada nivel en el emulador moviéndose como se juega por voz: camina o se queda
quieto un rato, y salta con los mismos saltos que hace el juego (salto.Plan). Cuando muere, vuelve al último
punto seguro y prueba otra cosa, así llega lejos en el nivel. En cuadros al azar, con Mario en el suelo, se
prueban en el emulador los 20 saltos de salto.py y las 4 reacciones de asistencia.py desde ese mismo estado.
Las etiquetas (vive o muere, cuánto avanza) las pone el juego, no un jugador.
"""
import numpy as np

import asistencia as A
import intencion as I
import salto as S

START = 8
CON_INTRO = (1, 2, 4, 7)        # mundos cuyo nivel 2 empieza con la escena de la tubería (cuenta como un área más)


def tiempo(ram):
    return int(ram[0x7F8]) * 100 + int(ram[0x7F9]) * 10 + int(ram[0x7FA])


def nivel(ram):
    return int(ram[0x075F]) + 1, int(ram[0x075C]) + 1


def fijar(ram):
    """Vidas y tiempo fijos: el explorador no termina la partida ni muere por tiempo."""
    ram[I.VIDAS] = 2
    ram[I.PAUSA] = 0                  # al volver a un punto guardado el juego puede quedar en pausa
    if tiempo(ram) < 100:
        ram[0x7F8] = 3


def ir_a_nivel(e, mundo, num):
    """Con un emulador recién creado (si ya se guardó un estado, reset() vuelve a ese estado), desde el encendido entra directo al nivel pedido escribiendo mundo, nivel y área en la RAM antes de que
    el juego lo cargue (lo mismo que hace gym-super-mario-bros). Deja a Mario listo para jugar."""
    e.reset()
    area = num + (1 if (mundo in CON_INTRO and num >= 2) else 0)

    def escribir():
        e.ram[0x075F], e.ram[0x075C], e.ram[0x0760] = mundo - 1, num - 1, area - 1

    for _ in range(60):
        e.step(0)
    for b in [START] * 4 + [0] * 4:
        escribir(); e.step(b)
    k = 0
    while tiempo(e.ram) == 0 and k < 600:
        escribir(); e.step(0); k += 1
    while not I.jugando(e.ram) and k < 900:
        e.step(0); k += 1


def explorar(args):
    """Recorre un nivel y devuelve las muestras. args = (mundo, num, rom, semilla, max_muestras, max_cuadros).
    max_cuadros cuenta todos los cuadros jugados, también los que se repiten al volver atrás."""
    mundo, num, rom, semilla, max_muestras, max_cuadros = args
    from nes_py import NESEnv
    rng = np.random.default_rng(semilla)
    e = NESEnv(str(rom))
    ir_a_nivel(e, mundo, num)
    out = dict(mapa=[], esc=[], vivo_salto=[], avance=[], vivo_pol=[], caminando=[], x=[])
    log = []                       # botones desde el inicio del nivel: sirven para volver más atrás
    seguros = [0]                  # largo de log en cada punto seguro
    e._backup()
    caminando, cambio, plan, fallas, x_max, sin_avanzar = True, 0, None, 0, 0, 0
    muertes = llego_final = 0
    pasos = 0
    p_muestra = 0.06
    while pasos < max_cuadros and len(out['mapa']) < max_muestras:
        ram = e.ram
        if nivel(ram) != (mundo, num) or int(ram[I.ESTADO]) in (4, 5):     # bandera o cambio de nivel
            llego_final = 1
            break
        fijar(ram)
        suelo = S.en_suelo(ram)
        x, _ = S.posicion(ram)
        # muestra: Mario en el suelo, sin salto en curso
        if plan is None and suelo and I.jugando(ram) and rng.random() < p_muestra:
            m, esc = S.mapa(ram, caminando)
            e._backup()
            vs, av = S.probar(e, caminando)
            vp = A.probar(e, caminando)
            for k, v in [('mapa', m), ('esc', esc), ('vivo_salto', vs), ('avance', av), ('vivo_pol', vp),
                         ('caminando', caminando), ('x', x)]:
                out[k].append(v)
            seguros.append(len(log))                       # el emulador quedó guardado en este punto
            fallas = 0 if vs.any() else 99                 # si ningún salto sobrevive, no sirve: retroceder
        # política del jugador simulado (lo que se puede hacer con la voz)
        if plan is None and suelo:
            if cambio <= 0:
                caminando = rng.random() < 0.8                 # «sigue» o «alto»
                cambio = int(rng.integers(20, 120))
            cerca = I.jugando(ram) and min(I.rasgos(ram)[[4, 11, 12]]) < 0.8
            if (caminando and rng.random() < (0.12 if cerca else 0.015)) or sin_avanzar > 240:
                a, f = S.CANDIDATOS[int(rng.integers(len(S.CANDIDATOS)))]
                if sin_avanzar > 240:
                    a, f = 30, 45
                    sin_avanzar = 0
                plan = S.Plan(a, f, caminando)
        if plan is not None:
            b = plan.botones(suelo)
            if b is None:
                plan, b = None, (S.DERECHA if caminando else 0)
        else:
            b = S.DERECHA if caminando else 0
        cambio -= 1
        e.step(b); log.append(b); pasos += 1
        x2, _ = S.posicion(e.ram)
        if x2 > x_max and I.jugando(e.ram):
            x_max, sin_avanzar = x2, 0
        else:
            sin_avanzar += 1
        if S.muerto(e.ram):
            muertes += 1; fallas += 1; plan = None
            if fallas > 6 and len(seguros) > 1:          # este punto no tiene salida: retroceder 2 s o más
                tope = seguros[-1] - 120
                while len(seguros) > 1 and seguros[-1] > tope:
                    seguros.pop()
                fallas = 0
                e.close(); e = NESEnv(str(rom))           # emulador nuevo: reset() volvería al último punto guardado
                ir_a_nivel(e, mundo, num)
                for bb in log[:seguros[-1]]:
                    fijar(e.ram); e.step(bb)
                pasos += seguros[-1]
                e._backup()
            else:
                e._restore()
            del log[seguros[-1]:]
    e.close()
    res = {k: np.array(v) for k, v in out.items()}
    res['info'] = np.array([mundo, num, x_max, muertes, llego_final, pasos])
    return res
