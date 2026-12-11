"""Graba órdenes de voz propias con el mismo formato que el Dataset C.

Clips de 1 s, 16 kHz, mono, int16 (WAV). Sirven para probar el modelo de voz
con una voz y un micrófono que no vio nunca. Las grabaciones son datos
personales (Ley 29733): se guardan FUERA del repositorio y nunca van a GitHub.

Uso:
    python grabar_voces.py --probar           # elige el micrófono
    python grabar_voces.py --mic N            # graba (se puede cortar y retomar)

Teclas en cada clip:
    Enter = grabar   r = repetir el último   e = escuchar el último   q = salir
Si se repite un clip, el manifiesto guarda las dos filas: vale la última.
"""
import argparse
import csv
import datetime as dt
import random
import sys
import zipfile
from pathlib import Path

import numpy as np
import sounddevice as sd
import soundfile as sf

sys.stdout.reconfigure(encoding='utf-8')

SR = 16000
TOMA = 1.6           # segundos que se graban; luego se guarda el mejor segundo
DESTINO = Path.home() / 'Grabaciones_Grupo9'

ORDENES = ['alto', 'derecha', 'izquierda', 'arriba', 'espera', 'sigue']

# Cada ronda repite las 6 órdenes 5 veces, en orden al azar, en una forma de hablar.
RONDAS = [
    (1, 'Normal: tono de conversación, a unos 40 cm del micrófono.'),
    (2, 'Rápido y corto, como si estuvieras jugando y Mario se cae.'),
    (3, 'Fuerte, con urgencia (sin gritar).'),
    (4, 'Bajito, casi en voz baja, pero que se entienda.'),
    (5, 'Lejos (a 1 metro) o con ruido de fondo: tele, música o ventilador.'),
]
REPS_POR_RONDA = 5

# Otras palabras: el modelo debe responder «desconocido». Incluye cosas que uno
# dice jugando y palabras que se parecen un poco a las órdenes.
DESCONOCIDAS = ['hola', 'ya', 'vamos', 'no', 'casi', 'bien', 'mario', 'hongo',
                'salta', 'derecho', 'alta', 'arriesga', 'espejo', 'siete',
                'perdí', 'otra', 'cuidado', 'tortuga', 'moneda', 'nivel']
REPS_DESC = 2
N_SILENCIO = 20     # 10 en silencio total y 10 con el ruido de fondo de la casa


def nivel_dbfs(x):
    rms = np.sqrt(np.mean(x.astype(np.float64) ** 2)) + 1e-12
    return 20 * np.log10(rms)


def grabar(mic, seg):
    x = sd.rec(int(seg * SR), samplerate=SR, channels=1, dtype='float32', device=mic)
    sd.wait()
    return x[:, 0]


def mejor_segundo(x):
    """Ventana de 1 s con más energía: deja la palabra dentro del clip, como en el MSWC."""
    e = np.convolve(x ** 2, np.ones(SR), mode='valid')
    i = int(np.argmax(e))
    return x[i:i + SR]


def codigo_hablante():
    """Código anónimo de quien graba. Si ya hay grabaciones, se reutiliza el de ellas;
    si no, se crea uno al azar (V + 4 letras/números). No lleva el nombre de nadie."""
    manif = DESTINO / 'manifiesto.csv'
    if manif.exists():
        with open(manif, encoding='utf-8') as f:
            filas = list(csv.DictReader(f))
        if filas and filas[-1].get('hablante'):
            return filas[-1]['hablante']
    archivo = DESTINO / 'codigo.txt'
    if archivo.exists():
        return archivo.read_text(encoding='utf-8').strip()
    letras = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
    codigo = 'V' + ''.join(random.SystemRandom().choice(letras) for _ in range(4))
    DESTINO.mkdir(exist_ok=True)
    archivo.write_text(codigo, encoding='utf-8')
    return codigo


def crear_zip(codigo, solo_fuego=False):
    """Empaqueta todo lo grabado en un ZIP en el Escritorio (o en la carpeta de usuario)."""
    escritorio = next((d for d in [Path.home() / 'Desktop', Path.home() / 'OneDrive' / 'Desktop',
                                   Path.home() / 'OneDrive' / 'Escritorio', Path.home() / 'Escritorio']
                       if d.is_dir()), Path.home())
    nombre = f"Grupo9_{'fuego' if solo_fuego else 'voces'}_{codigo}"
    destino = escritorio / f'{nombre}.zip'
    nuevos = {f'{c[0]}/{c[4]}.wav' for c in lista_fuego()}
    with zipfile.ZipFile(destino, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(DESTINO.rglob('*')):
            ruta = f.relative_to(DESTINO)
            if f.is_file() and (not solo_fuego or ruta.suffix != '.wav' or ruta.as_posix() in nuevos):
                z.write(f, Path(nombre) / ruta)
    return destino


def probar():
    entradas = [i for i, d in enumerate(sd.query_devices())
                if d['max_input_channels'] > 0 and d['hostapi'] == 0]
    print('Di «hola, uno, dos, tres» en voz normal cada vez que diga GRABANDO.\n')
    for i in entradas:
        nombre = sd.query_devices(i)['name']
        input(f'[{i}] {nombre} — Enter para probar...')
        try:
            print('   GRABANDO...')
            x = grabar(i, 2.5)
        except Exception as e:
            print(f'   no se pudo abrir: {e}\n')
            continue
        pico = np.abs(x).max()
        print(f'   nivel {nivel_dbfs(x):6.1f} dBFS · pico {pico:.2f}\n')
    print('Usa el que tenga MAYOR nivel con pico menor a 0.99:')
    print('   python grabar_voces.py --mic N')


def lista_fuego():
    """Solo la orden nueva: 25 «fuego» (5 por forma de hablar) y 10 palabras que suenan parecido."""
    clips = [('fuego', 'fuego', f'r{r}', forma, f'fuego_r{r}_{k:02d}')
             for r, forma in RONDAS for k in range(1, REPS_POR_RONDA + 1)]
    for w in ['juego', 'luego']:
        clips += [('desconocido', w, 'otras', RONDAS[0][1], f'desconocido_{w}_{k}') for k in range(1, 6)]
    return clips


def lista_de_clips():
    """Todos los clips en un orden fijo (semilla), para poder cortar y retomar."""
    rnd = random.Random(9)
    clips = []
    for ronda, forma in RONDAS:
        bloque = [o for o in ORDENES for _ in range(REPS_POR_RONDA)]
        rnd.shuffle(bloque)
        cuenta = {}
        for o in bloque:
            cuenta[o] = cuenta.get(o, 0) + 1
            clips.append((o, o, f'r{ronda}', forma, f'{o}_r{ronda}_{cuenta[o]:02d}'))
    desc = [w for w in DESCONOCIDAS for _ in range(REPS_DESC)]
    rnd.shuffle(desc)
    for k, w in enumerate(desc, 1):
        clips.append(('desconocido', w, 'otras', 'Normal, como hablas jugando.', f'desconocido_{w}_{k:02d}'))
    for k in range(1, N_SILENCIO + 1):
        forma = ('No hables. Cuarto en silencio.' if k <= N_SILENCIO // 2
                 else 'No hables. Deja el ruido de la casa (tele, ventilador).')
        clips.append(('silencio', '(no digas nada)', 'silencio', forma, f'silencio_{k:02d}'))
    return clips


def sesion(mic, hablante, genero):
    DESTINO.mkdir(exist_ok=True)
    manif = DESTINO / 'manifiesto.csv'
    nuevo = not manif.exists()
    f = open(manif, 'a', newline='', encoding='utf-8')
    w = csv.writer(f)
    if nuevo:
        w.writerow(['archivo', 'clase', 'dicho', 'ronda', 'forma', 'hablante', 'genero',
                    'nivel_dbfs', 'pico', 'mic', 'fecha'])
    clips = lista_de_clips()
    faltan = [c for c in clips if not (DESTINO / c[0] / f'{c[4]}.wav').exists()]
    print(f'\nClips en total: {len(clips)} · ya grabados: {len(clips) - len(faltan)} · '
          f'faltan: {len(faltan)}\nSe guardan en {DESTINO}\n')

    forma_actual, ultimo = None, None
    k = 0
    while k < len(faltan):
        clase, dicho, ronda, forma, nombre = faltan[k]
        if forma != forma_actual:
            print('\n' + '=' * 60 + f'\n{forma}\n' + '=' * 60)
            forma_actual = forma
        t = input(f'[{len(clips) - len(faltan) + k + 1}/{len(clips)}]  Di:  {dicho.upper():<16} '
                  '(Enter graba · r repite · e escucha · q sale) ').strip().lower()
        if t == 'q':
            break
        if t == 'e' and ultimo is not None:
            sd.play(ultimo, SR, device=None); sd.wait(); continue
        if t == 'r' and k > 0:
            k -= 1
            clase, dicho, ronda, forma, nombre = faltan[k]
            print(f'   repitiendo «{dicho}»')
        print('   ● GRABANDO... ', end='', flush=True)
        x = grabar(mic, TOMA)
        y = x[:SR] if clase == 'silencio' else mejor_segundo(x)
        niv, pico = nivel_dbfs(y), float(np.abs(y).max())
        aviso = ''
        if pico >= 0.99:
            aviso = '  ⚠ saturado: aléjate un poco y repite con r'
        elif clase != 'silencio' and niv < -38:
            aviso = '  ⚠ muy bajo: habla más fuerte o acércate y repite con r'
        print(f'ok  ({niv:.0f} dBFS){aviso}')
        (DESTINO / clase).mkdir(exist_ok=True)
        sf.write(DESTINO / clase / f'{nombre}.wav', (np.clip(y, -1, 1) * 32767).astype(np.int16), SR,
                 subtype='PCM_16')
        w.writerow([f'{clase}/{nombre}.wav', clase, dicho, ronda, forma, hablante, genero,
                    round(niv, 1), round(pico, 3), mic, dt.datetime.now().isoformat(timespec='seconds')])
        f.flush()
        ultimo = y
        k += 1
    f.close()
    hechos = sum((DESTINO / c[0] / f'{c[4]}.wav').exists() for c in clips)
    print(f'\nGrabados {hechos} de {len(clips)}. Para seguir otro día, vuelve a correr el mismo comando.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--probar', action='store_true')
    ap.add_argument('--mic', type=int)
    ap.add_argument('--hablante', default='H01')
    ap.add_argument('--genero', default='', help='F, M u otro; vacío si no se quiere decir')
    a = ap.parse_args()
    if a.probar or a.mic is None:
        probar()
    else:
        sesion(a.mic, a.hablante, a.genero)
