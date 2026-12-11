"""Une los 22 cuadernos ya ejecutados en uno solo, sin volver a ejecutarlos.

Copia cada celda tal como está (código, texto y salidas) y antepone a cada cuaderno una
línea que dice de qué archivo viene y dónde se ejecutó. Uso, desde la raíz del repositorio:

    python herramientas/unir_cuadernos.py
"""
import json
from pathlib import Path

import warnings

import nbformat

warnings.filterwarnings("ignore", message="Cell is missing an id")

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / 'cuadernos' / 'Proyecto_completo_Grupo9.ipynb'
K = 'https://www.kaggle.com/code/angheloap12/'

# Orden en que se ejecutaron (el mismo de cuadernos/README.md y del Anexo C del informe).
CUADERNOS = [
    ('1_datos/Paso1_Dataset_A.ipynb', 'Kaggle, CPU', 'paso-1-dataset-a-grupo-9', 'Conjunto A: botones, 84 × 84, limpieza y partición por nivel'),
    ('1_datos/Paso2_Dataset_C_voz.ipynb', 'Kaggle, CPU', 'paso-2-dataset-c-grupo-9', 'Conjunto C: limpieza, partición por hablante y log-Mel'),
    ('2_modelo_voz/Paso3_Modelo_voz.ipynb', 'Kaggle, GPU', 'paso-3-modelo-de-voz-grupo-9', 'CNN de voz: desde cero, FE y FT; umbral y prueba'),
    ('2_modelo_voz/Paso3b_Voz_propia.ipynb', 'laptop', 'paso-3b-voz-propia-grupo-9', 'Primera prueba con una voz propia'),
    ('3_modelo_juego/Paso4_Modelo_juego.ipynb', 'Kaggle, GPU', 'paso-4-modelo-de-juego-grupo-9', 'CNN + LSTM frente a la línea base'),
    ('2_modelo_voz/Paso3c_Voces_grupo.ipynb', 'laptop', 'paso-3c-voces-del-grupo-grupo-9', 'Cinco voces del grupo y ajuste LOSO'),
    ('2_modelo_voz/Paso3d_Modelo_voz_grupo.ipynb', 'laptop', 'paso-3d-modelo-con-voces-del-grupo-grupo-9', 'Ajuste con las cinco voces'),
    ('2_modelo_voz/Paso3e_Control_MSWC.ipynb', 'Kaggle, GPU', 'paso-3e-control-mswc-grupo-9', 'Decide conservar el modelo del Paso 3'),
    ('4_redes_de_ayuda/Paso5_Modelo_intencion.ipynb', 'laptop', None, 'MLP de intención'),
    ('4_redes_de_ayuda/Paso6_Salto_inteligente.ipynb', 'laptop', None, 'CNN de salto'),
    ('4_redes_de_ayuda/Paso7_Asistencia_compartida.ipynb', 'laptop', None, 'CNN de peligro que usa la versión final'),
    ('4_redes_de_ayuda/Paso8a_Datos_niveles.ipynb', 'laptop', None, 'Datos de 30 niveles con el emulador'),
    ('4_redes_de_ayuda/Paso8b_Preentrenamiento_Kaggle.ipynb', 'Kaggle, GPU', 'paso-8b-preentrenamiento-32-niveles-grupo-9', 'Experimento 1: preentrenamiento y FT'),
    ('4_redes_de_ayuda/Paso8b2_Regularizacion_Kaggle.ipynb', 'Kaggle, CPU', 'paso-8b2-regularizacion-grupo-9', 'Experimento 2: regularización'),
    ('4_redes_de_ayuda/Paso8b3_Salto_limpio_Kaggle.ipynb', 'Kaggle, CPU', 'paso-8b3-salto-limpio-grupo-9', 'Experimento 3: etiquetas corregidas'),
    ('4_redes_de_ayuda/Paso8c_Prueba_emulador.ipynb', 'laptop', None, 'Muertes reales con las redes nuevas'),
    ('2_modelo_voz/Paso3f_Orden_fuego.ipynb', 'Kaggle, GPU', 'paso-3f-orden-fuego-grupo-9', 'Orden «fuego» con transferencia'),
    ('2_modelo_voz/Paso3g_Fuego_voces_grupo.ipynb', 'laptop', None, '«Fuego» con las voces del grupo'),
    ('4_redes_de_ayuda/Paso9_Peligro_horizonte.ipynb', 'laptop', 'paso-9-examen-de-peligro-grupo-9', 'Datos con etiqueta larga y exámenes'),
    ('4_redes_de_ayuda/Paso9b_Entrenamiento_Kaggle.ipynb', 'Kaggle, GPU', 'paso-9b-peligro-en-todos-los-niveles-grupo-9', 'Entrena las redes del Paso 9'),
    ('4_redes_de_ayuda/Paso10_Peligro_mas_partidas.ipynb', 'laptop', 'paso-10-examen-de-peligro-grupo-9', 'Más partidas, exámenes y decisión'),
    ('4_redes_de_ayuda/Paso10b_Entrenamiento_Kaggle.ipynb', 'Kaggle, GPU', 'paso-10b-peligro-con-mas-partidas-grupo-9', 'Entrena las redes del Paso 10'),
]


def paso(ruta):
    return Path(ruta).stem.split('_')[0].replace('Paso', 'Paso ')


def md(texto):
    return nbformat.v4.new_markdown_cell(texto)


indice = '\n'.join(f'| {i} | {paso(r)} | {q} | {w} |' for i, (r, w, s, q) in enumerate(CUADERNOS, 1))
celdas = [
    md('# Control por voz en español de un emulador de NES — Proyecto completo — Grupo 9\n\n'
       'Deep Learning · Universidad Privada Antenor Orrego · ciclo 2026-20\n\n'
       'Informe y repositorio: https://github.com/AngheloAP1203/Deep-SMB'),
    md('## Cómo leer este cuaderno\n\n'
       f'Reúne los {len(CUADERNOS)} cuadernos del proyecto en el orden en que se ejecutaron, con su código, '
       'sus celdas de texto y sus salidas.\n\n'
       '- **No se volvió a ejecutar.** Cada salida es la de la ejecución original de su cuaderno. '
       'El encabezado de cada parte dice dónde se ejecutó: en Kaggle o en la laptop.\n'
       '- **No está pensado para *Run All*.** Cada parte corrió en su propio entorno: la GPU de Kaggle, '
       'la ROM del juego o las grabaciones del grupo, que no se publican.\n'
       '- Los cuadernos de la laptop empiezan con dos líneas que los ubican en la raíz del repositorio.\n'
       '- Los pasos 3f y 3g se hicieron después del Paso 8, pero se numeraron con el modelo de voz. '
       'El Paso 9 genera los datos en la laptop, el 9b entrena con ellos en Kaggle y el 9 termina con los '
       'exámenes; lo mismo ocurre con el 10 y el 10b.'),
    md('## Índice\n\n| Parte | Paso | Qué hace | Dónde se ejecutó |\n|---|---|---|---|\n' + indice),
]

for i, (ruta, donde, slug, _) in enumerate(CUADERNOS, 1):
    nb = nbformat.read(RAIZ / 'cuadernos' / ruta, as_version=4)
    enlace = f' · [versión en Kaggle]({K}{slug})' if slug else ''
    celdas.append(md(f'---\n**Parte {i} de {len(CUADERNOS)}** · archivo `cuadernos/{ruta}` · '
                     f'ejecutado en {donde}{enlace}'))
    celdas.extend(nb.cells)

for j, c in enumerate(celdas):
    c['id'] = f'celda-{j:04d}'

primero = nbformat.read(RAIZ / 'cuadernos' / CUADERNOS[0][0], as_version=4)
union = nbformat.v4.new_notebook(cells=celdas, metadata={
    'kernelspec': primero.metadata.get('kernelspec', {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}),
    'language_info': primero.metadata.get('language_info', {'name': 'python'}),
})
nbformat.validate(union)
nbformat.write(union, SALIDA)
codigo = sum(c.cell_type == 'code' for c in celdas)
print(f'{SALIDA.name}: {len(celdas)} celdas, {codigo} de código, '
      f'{sum(bool(c.get("outputs")) for c in celdas)} con salida, {SALIDA.stat().st_size / 1e6:.1f} MB')
