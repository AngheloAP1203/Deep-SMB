"""Ventana para grabar las órdenes de voz. Doble clic en GRABAR.bat o: python grabar_app.py [--fuego]

Usa la misma lista de clips y el mismo formato que grabar_voces.py
(1 s, 16 kHz, mono). Los audios se guardan en ~/Grabaciones_Grupo9, fuera del repo.
Al terminar crea un ZIP en el Escritorio para enviarlo al grupo.
"""
import csv
import datetime as dt
import os
import shutil
import subprocess
import sys
import tkinter as tk
from tkinter import ttk

import numpy as np
import sounddevice as sd
import soundfile as sf

import grabar_voces as gv

WINDOWS = os.name == 'nt'
FONDO, VERDE, ROJO, GRIS = '#1e1e1e', '#3fb950', '#f85149', '#8b949e'

CONSENTIMIENTO = ('Acepto que el Grupo 9 (Deep Learning, UPAO 2026-20) use estas grabaciones de mi voz '
                  'diciendo palabras sueltas para probar un modelo de reconocimiento de órdenes. Se usan solo '
                  'en este curso, no se publican, se guardan en la computadora del grupo y en un dataset privado '
                  'de Kaggle, y se borran al terminar el ciclo. Puedo pedir que se borren en cualquier momento.')


def entradas():
    """Micrófonos: {índice: nombre}. En Windows, API MME sin el «Asignador»; en Linux, los que aceptan 16 kHz."""
    if not WINDOWS:
        mics = {}
        for i, d in enumerate(sd.query_devices()):
            if d['max_input_channels'] > 0:
                try:
                    sd.check_input_settings(device=i, channels=1, samplerate=gv.SR, dtype='float32')
                    mics[i] = d['name']
                except Exception:
                    pass
        # primero los del sistema: usan el micrófono elegido en Configuración → Sonido
        return dict(sorted(mics.items(), key=lambda m: m[1] not in ('default', 'pulse', 'pipewire')))
    return {i: d['name'] for i, d in enumerate(sd.query_devices())
            if d['max_input_channels'] > 0 and d['hostapi'] == 0 and 'Asignador' not in d['name']}


def refrescar_dispositivos():
    sd._terminate()
    sd._initialize()


class App:
    def __init__(self, r):
        self.r = r
        r.title('Grabar órdenes de voz · Grupo 9')
        r.configure(bg=FONDO)
        r.geometry('860x720')
        self.estilo = dict(bg=FONDO, fg='white')
        self.flujo = None
        self.nivel = 0.0
        self.mics = entradas()
        self.pantalla_microfono()

    # ---------- utilidades ----------
    def limpiar(self):
        for w in self.r.winfo_children():
            w.destroy()

    def etiqueta(self, texto, tam=14, color='white', **kw):
        l = tk.Label(self.r, text=texto, font=('Segoe UI', tam), bg=FONDO, fg=color,
                     wraplength=760, justify='center', **kw)
        l.pack(pady=6)
        return l

    def boton(self, texto, cmd, tam=14, color='#238636'):
        b = tk.Button(self.r, text=texto, command=cmd, font=('Segoe UI', tam, 'bold'), bg=color,
                      fg='white', activebackground=color, relief='flat', padx=18, pady=8)
        b.pack(pady=6)
        return b

    # ---------- pantalla 1: micrófono ----------
    def pantalla_microfono(self):
        self.limpiar()
        self.etiqueta('Paso 1 · Micrófono', 22)
        self.etiqueta(('Conecta tu micrófono ahora. Cuando lo conectes, aparece y se elige solo.\n' if WINDOWS else
                       'Conecta tu micrófono y elígelo en Configuración → Sonido. Aquí deja el que ya sale.\n') +
                      'Luego di «hola, uno, dos, tres»: la barra se debe mover hasta el verde.', 13, GRIS)
        self.combo = ttk.Combobox(self.r, state='readonly', width=70, font=('Segoe UI', 11))
        self.combo.pack(pady=8)
        self.combo.bind('<<ComboboxSelected>>', lambda e: self.abrir_medidor())
        self.aviso = self.etiqueta('', 13, VERDE)
        self.barra = tk.Canvas(self.r, width=600, height=34, bg='#30363d', highlightthickness=0)
        self.barra.pack(pady=10)
        self.txt_nivel = self.etiqueta('', 12, GRIS)
        f = tk.Frame(self.r, bg=FONDO); f.pack(pady=8)
        tk.Label(f, text='Género:', bg=FONDO, fg='white', font=('Segoe UI', 12)).pack(side='left')
        self.genero = ttk.Combobox(f, state='readonly', values=['M', 'F', 'otro', 'prefiero no decir'], width=16)
        self.genero.pack(side='left', padx=8)
        tk.Label(f, text='(sirve para medir si el modelo falla más con un grupo)', bg=FONDO, fg=GRIS,
                 font=('Segoe UI', 10)).pack(side='left')
        self.etiqueta(CONSENTIMIENTO, 10, GRIS)
        self.acepto = tk.BooleanVar(value=False)
        tk.Checkbutton(self.r, text='Acepto', variable=self.acepto, font=('Segoe UI', 12, 'bold'), bg=FONDO,
                       fg='white', selectcolor='#30363d', activebackground=FONDO,
                       activeforeground='white').pack()
        self.falta = self.etiqueta('', 12, ROJO)
        self.boton('Usar este micrófono  →', self.empezar)
        self.llenar_combo(self.mic_por_defecto())
        self.abrir_medidor()
        self.r.after(100, self.pintar_barra)
        if WINDOWS:
            self.r.after(2000, self.vigilar_conexiones)

    def mic_por_defecto(self):
        d = sd.default.device[0]
        if not WINDOWS:
            return next(iter(self.mics), None)
        return d if d in self.mics else next(iter(self.mics), None)

    def llenar_combo(self, elegido):
        self.ids = list(self.mics)
        self.combo['values'] = [f'[{i}] {n}' for i, n in self.mics.items()]
        if elegido in self.ids:
            self.combo.current(self.ids.index(elegido))

    def mic_elegido(self):
        k = self.combo.current()
        return self.ids[k] if k >= 0 else None

    def vigilar_conexiones(self):
        if not hasattr(self, 'combo') or not self.combo.winfo_exists():
            return
        self.cerrar_medidor()
        nombres_antes = set(self.mics.values())
        defecto_antes = self.mics.get(sd.default.device[0])
        try:
            refrescar_dispositivos()
            self.mics = entradas()
        except Exception:
            pass
        nuevos = [i for i, n in self.mics.items() if n not in nombres_antes]
        quitados = nombres_antes - set(self.mics.values())
        defecto = self.mics.get(sd.default.device[0])
        if not nuevos and defecto and defecto != defecto_antes:
            nuevos = [sd.default.device[0]]
        if nuevos:
            self.llenar_combo(nuevos[0])
            self.aviso.config(text=f'Detecté un micrófono nuevo: {self.mics[nuevos[0]]}', fg=VERDE)
        else:
            actual = self.combo.get()
            self.llenar_combo(None)
            if actual in self.combo['values']:
                self.combo.set(actual)
            else:
                self.combo.current(0) if self.ids else None
            if quitados:
                self.aviso.config(text=f'Se desconectó: {", ".join(quitados)}', fg=ROJO)
        self.abrir_medidor()
        self.r.after(2000, self.vigilar_conexiones)

    def abrir_medidor(self):
        self.cerrar_medidor()
        mic = self.mic_elegido()
        if mic is None:
            return

        def cb(x, *_):
            self.nivel = float(np.sqrt(np.mean(x ** 2)))
        try:
            self.flujo = sd.InputStream(device=mic, channels=1, samplerate=gv.SR, callback=cb)
            self.flujo.start()
        except Exception as e:
            self.aviso.config(text=f'No se pudo abrir ese micrófono: {e}', fg=ROJO)
            self.flujo = None

    def cerrar_medidor(self):
        if self.flujo is not None:
            try:
                self.flujo.stop(); self.flujo.close()
            except Exception:
                pass
            self.flujo = None
        self.nivel = 0.0

    def pintar_barra(self):
        if not hasattr(self, 'barra') or not self.barra.winfo_exists():
            return
        db = 20 * np.log10(self.nivel + 1e-9)
        frac = min(max((db + 60) / 60, 0), 1)       # -60 dBFS = vacío, 0 dBFS = lleno
        color = ROJO if db > -3 else VERDE if db > -35 else '#d29922'
        self.barra.delete('all')
        self.barra.create_rectangle(0, 0, 600 * frac, 34, fill=color, width=0)
        self.barra.create_line(600 * 25 / 60, 0, 600 * 25 / 60, 34, fill='white')   # -35 dBFS
        self.txt_nivel.config(text=f'{db:5.0f} dBFS   (amarillo = bajo · verde = bien · rojo = muy fuerte)')
        self.r.after(80, self.pintar_barra)

    def empezar(self):
        self.mic = self.mic_elegido()
        if self.mic is None:
            self.falta.config(text='Elige un micrófono.')
            return
        g = self.genero.get()
        if not g:
            self.falta.config(text='Elige una opción de género (puede ser «prefiero no decir»).')
            return
        if not self.acepto.get():
            self.falta.config(text='Para grabar hay que marcar «Acepto».')
            return
        self.cerrar_medidor()
        self.gen = '' if g == 'prefiero no decir' else g
        gv.DESTINO.mkdir(exist_ok=True)
        self.codigo = gv.codigo_hablante()
        with open(gv.DESTINO / 'consentimiento.txt', 'a', encoding='utf-8') as f:
            f.write(f'{dt.datetime.now().isoformat(timespec="seconds")} · código {self.codigo} · '
                    f'género {g} · aceptado:\n{CONSENTIMIENTO}\n\n')
        self.manif = gv.DESTINO / 'manifiesto.csv'
        if not self.manif.exists():
            with open(self.manif, 'w', newline='', encoding='utf-8') as f:
                csv.writer(f).writerow(['archivo', 'clase', 'dicho', 'ronda', 'forma', 'hablante', 'genero',
                                        'nivel_dbfs', 'pico', 'mic', 'fecha'])
        self.clips = gv.lista_fuego() if '--fuego' in sys.argv else gv.lista_de_clips()
        self.k = next((i for i, c in enumerate(self.clips)
                       if not (gv.DESTINO / c[0] / f'{c[4]}.wav').exists()), len(self.clips))
        self.ultimo = None
        self.grabando = False
        self.pantalla_grabar()

    # ---------- pantalla 2: grabar ----------
    def pantalla_grabar(self):
        self.limpiar()
        self.lbl_prog = self.etiqueta('', 12, GRIS)
        self.lbl_forma = self.etiqueta('', 16, '#58a6ff')
        self.etiqueta('Di esta palabra:', 13, GRIS)
        self.lbl_palabra = self.etiqueta('', 64)
        self.lbl_estado = self.etiqueta('', 18)
        self.btn = self.boton('●  GRABAR   (barra espaciadora)', self.grabar, 18, '#da3633')
        f = tk.Frame(self.r, bg=FONDO); f.pack(pady=4)
        for t, c in [('Repetir la anterior', self.repetir), ('Escuchar la anterior', self.escuchar)]:
            tk.Button(f, text=t, command=c, font=('Segoe UI', 12), bg='#30363d', fg='white',
                      relief='flat', padx=12, pady=6).pack(side='left', padx=8)
        self.etiqueta('Una sola palabra · dila justo cuando la pantalla diga «¡AHORA!» · natural, sin alargarla.\n'
                      'Puedes cerrar la ventana cuando quieras: al abrirla otra vez sigue donde quedaste.', 11, GRIS)
        self.r.bind('<space>', lambda e: self.grabar())
        self.mostrar()

    def mostrar(self):
        if self.k >= len(self.clips):
            self.lbl_prog.config(text=f'{len(self.clips)} / {len(self.clips)}')
            self.lbl_forma.config(text='')
            self.lbl_palabra.config(text='¡Terminaste!', fg=VERDE)
            self.lbl_estado.config(text='Ahora crea el ZIP y envíaselo a Anghelo por un chat privado.', fg='white')
            self.btn.config(text='Crear ZIP para enviar', command=self.empaquetar, bg='#238636',
                            activebackground='#238636', state='normal')
            self.r.unbind('<space>')
            return
        clase, dicho, ronda, forma, _ = self.clips[self.k]
        n_ronda = {'r1': 'Ronda 1 de 5', 'r2': 'Ronda 2 de 5', 'r3': 'Ronda 3 de 5', 'r4': 'Ronda 4 de 5',
                   'r5': 'Ronda 5 de 5', 'otras': 'Otras palabras', 'silencio': 'Silencio'}[ronda]
        self.lbl_prog.config(text=f'Clip {self.k + 1} de {len(self.clips)}  ·  {n_ronda}')
        self.lbl_forma.config(text=f'Cómo decirla: {forma}')
        self.lbl_palabra.config(text=dicho.upper() if clase != 'silencio' else '(no digas nada)', fg='white')

    def grabar(self):
        if self.grabando or self.k >= len(self.clips):
            return
        self.grabando = True
        self.btn.config(state='disabled')
        self.lbl_estado.config(text='Prepárate...', fg='#d29922')
        self.r.after(500, self._grabar)

    def _grabar(self):
        self.lbl_estado.config(text='● ¡AHORA!', fg=ROJO)
        self.r.update()
        try:
            x = gv.grabar(self.mic, gv.TOMA)
        except Exception as e:
            self.lbl_estado.config(text=f'Error con el micrófono: {e}', fg=ROJO)
            self.grabando = False; self.btn.config(state='normal'); return
        clase, dicho, ronda, forma, nombre = self.clips[self.k]
        y = x[:gv.SR] if clase == 'silencio' else gv.mejor_segundo(x)
        niv, pico = gv.nivel_dbfs(y), float(np.abs(y).max())
        (gv.DESTINO / clase).mkdir(exist_ok=True)
        sf.write(gv.DESTINO / clase / f'{nombre}.wav', (np.clip(y, -1, 1) * 32767).astype(np.int16),
                 gv.SR, subtype='PCM_16')
        with open(self.manif, 'a', newline='', encoding='utf-8') as f:
            csv.writer(f).writerow([f'{clase}/{nombre}.wav', clase, dicho, ronda, forma, self.codigo, self.gen,
                                    round(niv, 1), round(pico, 3), self.mic,
                                    dt.datetime.now().isoformat(timespec='seconds')])
        self.ultimo = y
        if pico >= 0.99:
            self.lbl_estado.config(text='Muy fuerte (saturado): aléjate un poco y pulsa «Repetir la anterior»', fg=ROJO)
        elif clase != 'silencio' and niv < -38:
            self.lbl_estado.config(text='Muy bajo: acércate o habla más fuerte y pulsa «Repetir la anterior»', fg='#d29922')
        else:
            self.lbl_estado.config(text=f'Guardado ({niv:.0f} dBFS)', fg=VERDE)
        self.k += 1
        self.grabando = False
        self.btn.config(state='normal')
        self.mostrar()

    def repetir(self):
        if self.k > 0 and not self.grabando:
            self.k -= 1
            self.lbl_estado.config(text='Repite esta:', fg='#d29922')
            self.mostrar()

    def empaquetar(self):
        try:
            z = gv.crear_zip(self.codigo, solo_fuego='--fuego' in sys.argv)
        except Exception as e:
            self.lbl_estado.config(text=f'No se pudo crear el ZIP: {e}', fg=ROJO)
            return
        self.lbl_estado.config(text=f'Listo: {z}\nEnvía ese archivo. No lo subas a redes ni a GitHub.', fg=VERDE)
        if os.name == 'nt':
            subprocess.Popen(['explorer', '/select,', str(z)])
        elif shutil.which('xdg-open'):
            subprocess.Popen(['xdg-open', str(z.parent)], stderr=subprocess.DEVNULL)

    def escuchar(self):
        if self.ultimo is not None:
            sd.play(self.ultimo, gv.SR)


if __name__ == '__main__':
    raiz = tk.Tk()
    App(raiz)
    raiz.mainloop()
