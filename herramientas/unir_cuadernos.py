"""Une los 22 cuadernos ya ejecutados, el de evidencia y el del código del juego en uno solo, sin volver a ejecutarlos.

Copia cada celda tal como está (código, texto y salidas) y antepone a cada cuaderno una
línea que dice de qué archivo viene y dónde se ejecutó, y un resumen breve cuyas cifras
salen de las salidas de ese mismo cuaderno. Uso, desde la raíz del repositorio:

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
    ('2_modelo_voz/Paso3b_Voz_propia.ipynb', 'máquina local', 'paso-3b-voz-propia-grupo-9', 'Primera prueba con una voz propia'),
    ('3_modelo_juego/Paso4_Modelo_juego.ipynb', 'Kaggle, GPU', 'paso-4-modelo-de-juego-grupo-9', 'CNN + LSTM frente a la línea base'),
    ('2_modelo_voz/Paso3c_Voces_grupo.ipynb', 'máquina local', 'paso-3c-voces-del-grupo-grupo-9', 'Cinco voces del grupo y ajuste LOSO'),
    ('2_modelo_voz/Paso3d_Modelo_voz_grupo.ipynb', 'máquina local', 'paso-3d-modelo-con-voces-del-grupo-grupo-9', 'Ajuste con las cinco voces'),
    ('2_modelo_voz/Paso3e_Control_MSWC.ipynb', 'Kaggle, GPU', 'paso-3e-control-mswc-grupo-9', 'Decide conservar el modelo del Paso 3'),
    ('4_redes_de_ayuda/Paso5_Modelo_intencion.ipynb', 'máquina local', None, 'MLP de intención'),
    ('4_redes_de_ayuda/Paso6_Salto_inteligente.ipynb', 'máquina local', None, 'CNN de salto'),
    ('4_redes_de_ayuda/Paso7_Asistencia_compartida.ipynb', 'máquina local', None, 'CNN de peligro que usa la versión final'),
    ('4_redes_de_ayuda/Paso8a_Datos_niveles.ipynb', 'máquina local', None, 'Datos de 30 niveles con el emulador'),
    ('4_redes_de_ayuda/Paso8b_Preentrenamiento_Kaggle.ipynb', 'Kaggle, GPU', 'paso-8b-preentrenamiento-32-niveles-grupo-9', 'Experimento 1: preentrenamiento y FT'),
    ('4_redes_de_ayuda/Paso8b2_Regularizacion_Kaggle.ipynb', 'Kaggle, CPU', 'paso-8b2-regularizacion-grupo-9', 'Experimento 2: regularización'),
    ('4_redes_de_ayuda/Paso8b3_Salto_limpio_Kaggle.ipynb', 'Kaggle, CPU', 'paso-8b3-salto-limpio-grupo-9', 'Experimento 3: etiquetas corregidas'),
    ('4_redes_de_ayuda/Paso8c_Prueba_emulador.ipynb', 'máquina local', None, 'Muertes reales con las redes nuevas'),
    ('2_modelo_voz/Paso3f_Orden_fuego.ipynb', 'Kaggle, GPU', 'paso-3f-orden-fuego-grupo-9', 'Orden «fuego» con transferencia'),
    ('2_modelo_voz/Paso3g_Fuego_voces_grupo.ipynb', 'máquina local', None, '«Fuego» con las voces del grupo'),
    ('4_redes_de_ayuda/Paso9_Peligro_horizonte.ipynb', 'máquina local', 'paso-9-examen-de-peligro-grupo-9', 'Datos con etiqueta larga y exámenes'),
    ('4_redes_de_ayuda/Paso9b_Entrenamiento_Kaggle.ipynb', 'Kaggle, GPU', 'paso-9b-peligro-en-todos-los-niveles-grupo-9', 'Entrena las redes del Paso 9'),
    ('4_redes_de_ayuda/Paso10_Peligro_mas_partidas.ipynb', 'máquina local', 'paso-10-examen-de-peligro-grupo-9', 'Más partidas, exámenes y decisión'),
    ('4_redes_de_ayuda/Paso10b_Entrenamiento_Kaggle.ipynb', 'Kaggle, GPU', 'paso-10b-peligro-con-mas-partidas-grupo-9', 'Entrena las redes del Paso 10'),
    ('5_evidencia/Evidencia_maquina_local.ipynb', 'máquina local, al armar este cuaderno', None, 'Cifras calculadas en la máquina local fuera de los cuadernos'),
    ('6_codigo_del_juego/Codigo_del_juego.ipynb', 'máquina local, al armar este cuaderno', None, 'Código del juego y de las herramientas; carga las cuatro redes'),
]

# Resumen de cada parte. Cada cifra sale de las salidas de ese mismo cuaderno.
RESUMEN = {
'1_datos/Paso1_Dataset_A.ipynb':
 'Armamos el Dataset A con las partidas de smbdataset: 737,134 fotogramas de 280 episodios en 32 niveles, con los '
 'botones de cada fotograma decodificados. También respondimos la observación del profesor sobre los filtros: con la '
 'energía de bordes del fondo, el suavizado deja la textura en 0.59 a 0.61 de lo que era. Las secuencias se cortan en '
 'ventanas de 16 pasos y se separan por nivel, para probar con niveles que la red nunca vio.',
'1_datos/Paso2_Dataset_C_voz.ipynb':
 'Armamos el Dataset C con el MSWC en español y el ruido de MUSAN: clips de 1 s de seis órdenes, de las 100 palabras '
 'más frecuentes (para el pre-entrenamiento), de otras palabras y de silencio, separados por hablante. La limpieza '
 'quitó 801 clips de palabras frecuentes y 93 de órdenes, casi todos por silenciosos. Las órdenes tienen entre 113 '
 '(«espera») y 432 clips («sigue») y más voces de hombres que de mujeres; lo compensamos con pesos en la pérdida y '
 'muestreo por género.',
'2_modelo_voz/Paso3_Modelo_voz.ipynb':
 'Entrenamos una CNN de 583,336 parámetros sobre el log-Mel y comparamos tres formas: desde cero, extracción de '
 'características (FE) y fine-tuning (FT) desde un pre-entrenamiento con 100 palabras. En test ganó FT: F1 macro 0.927 '
 'sin ruido y 0.895 con ruido a 0 dB, frente a 0.849 y 0.645 desde cero. Con τ = 0.8 sus falsas alarmas en test son '
 '0.040 y tarda 7.1 ms por clip en CPU. Es la base de los pasos siguientes; el Paso 3f le agrega «fuego».',
'2_modelo_voz/Paso3b_Voz_propia.ipynb':
 'Probamos el modelo del Paso 3, sin cambiarlo, con 150 órdenes y 60 clips sin orden grabados por una persona del grupo '
 'en su máquina local. El F1 macro bajó a 0.800: se perdieron 39 de las 150 órdenes, ninguna se confundió con otra orden y '
 'hubo 2 falsas alarmas. Llevar el nivel a −20 dBFS bajó las órdenes perdidas de 51 a 39, así que la demo lo hace con '
 'cada clip. En esta máquina local el modelo tarda 5.6 ms por clip.',
'3_modelo_juego/Paso4_Modelo_juego.ipynb':
 'Entrenamos una CNN + LSTM de 1,073,576 parámetros que mira 16 pantallas de 84 × 84 y predice los botones del paso '
 'siguiente. En validación la LSTM le ganó a la GRU (AP macro 0.528 contra 0.508). En niveles no vistos no supera a '
 'repetir el último botón (F1 macro 0.575 frente a 0.880); con la partición por episodio la AP de validación sube a '
 '0.672, señal de que aprende el decorado de cada nivel. 7 de los 32 filtros de la primera capa se parecen a Sobel.',
'2_modelo_voz/Paso3c_Voces_grupo.ipynb':
 'Cinco personas del grupo grabaron 210 clips cada una, con su propio micrófono y con consentimiento. El modelo del '
 'Paso 3 perdió 229 de 750 órdenes (0.305) y casi nunca confundió una orden con otra. Con leave-one-speaker-out, '
 'ajustarlo con cuatro personas bajó las órdenes perdidas de la quinta a 124 de 750 (0.165) y subió el F1 macro de '
 '0.753 a 0.859. Con una sola mujer en el grupo no se puede concluir nada por género.',
'2_modelo_voz/Paso3d_Modelo_voz_grupo.ipynb':
 'Con la receta del Paso 3c entrenamos el modelo ajustado con las cinco personas: 1050 clips, 15 épocas y 128 s en '
 'CPU. La exactitud de 0.967 es sobre los mismos clips de entrenamiento y solo comprueba que aprendió; la prueba con '
 'personas nuevas es la del Paso 3c. El modelo no se publica porque se entrenó con nuestras voces.',
'2_modelo_voz/Paso3e_Control_MSWC.ipynb':
 'Comparamos en el MSWC el modelo del Paso 3 con el ajustado con las voces del grupo, con una regla fijada antes de '
 'ver los resultados. Sin ruido, el ajustado pierde menos órdenes (falso rechazo de 0.064 a 0.036), pero sus falsas '
 'alarmas en validación son 0.028, por encima del límite de 0.02. Por la regla, la demo se queda con el modelo del '
 'Paso 3. En test el ajustado también sube las falsas alarmas, de 0.040 a 0.057.',
'4_redes_de_ayuda/Paso5_Modelo_intencion.ipynb':
 'Entrenamos una MLP de 1057 parámetros que mira el estado del juego y estima si el jugador va a decir «arriba» en el '
 'próximo medio segundo. Con partidas no vistas tiene ROC-AUC 0.881, frente a 0.653 de una regla a mano. Unida a la '
 'voz, «arriba» llega en promedio 92 ms antes y se reconocen 101.2 de 125 en vez de 97, a cambio de pasar de 5 a 10 '
 'falsos en 925 clips.',
'4_redes_de_ayuda/Paso6_Salto_inteligente.ipynb':
 'Entrenamos una CNN que elige cómo saltar entre 20 saltos posibles, con 1408 estados de 6 partidas. Con partidas no '
 'vistas deja vivo a Mario en el 81.3 % de los estados, frente al 72.0 % del salto fijo. En los momentos en que el '
 'jugador dijo «arriba» la ventaja casi desaparece (83.4 % frente a 81.5 %), así que en la demo viene apagado y se '
 'prende desde el menú.',
'4_redes_de_ayuda/Paso7_Asistencia_compartida.ipynb':
 'Entrenamos una CNN de peligro que estima si Mario seguirá vivo con cuatro reacciones. Con partidas no vistas predice '
 '«muere si sigue» con ROC-AUC 0.967, frente a 0.755 de una regla a mano. Al repetir en el emulador 39 muertes '
 'reales, la asistencia salvó 24 en nivel bajo y 25 en alto, con 230 y 238 intervenciones en 25.4 minutos de juego. '
 'Es la red que usa la demo; el Paso 9 repite la prueba sumando las caídas a huecos.',
'4_redes_de_ayuda/Paso8a_Datos_niveles.ipynb':
 'Con un explorador automático en el emulador generamos 4682 estados en 30 de los 32 niveles (los dos bajo el agua '
 'quedan fuera), en 67.7 minutos. Si Mario sigue como iba, muere dentro de 1.2 s en el 22.3 % de los estados, y en el '
 '86.2 % al menos un salto lo deja vivo. A Kaggle solo se suben mapas de 13 × 16 bloques y etiquetas, sin imágenes '
 'ni ROM.',
'4_redes_de_ayuda/Paso8b_Preentrenamiento_Kaggle.ipynb':
 'Preentrenamos las redes de salto y de peligro con los niveles generados y las ajustamos con partidas reales. La red '
 'entrenada solo con niveles generados falla en nuestras partidas (ROC-AUC 0.429 en «seguir»), y ninguna variante '
 'supera a la entrenada solo con partidas reales (0.970). Las curvas muestran sobreajuste a los niveles de '
 'entrenamiento, y eso lleva al experimento 2.',
'4_redes_de_ayuda/Paso8b2_Regularizacion_Kaggle.ipynb':
 'Probamos regularización (batch normalization, dropout y parada temprana) y entrenamiento conjunto. La red solo '
 'generada mejora en nuestras partidas (ROC-AUC 0.713 en «seguir»), pero ninguna variante supera a la red del Paso 7 '
 '(0.962), que se queda en la demo. Las curvas mostraron etiquetas de avance imposibles en tres castillos.',
'4_redes_de_ayuda/Paso8b3_Salto_limpio_Kaggle.ipynb':
 'Repetimos el salto sin las 636 etiquetas imposibles de 93640, con una pérdida enmascarada. Las curvas se volvieron '
 'interpretables y mostraron sobreajuste, con o sin regularización. La mejor variante sobrevive 84.5 % en los momentos '
 'de «arriba» contra 82.6 % de la demo, pero avanza menos; por la regla, el salto inteligente sigue apagado por '
 'defecto y usa esta red cuando se prende.',
'4_redes_de_ayuda/Paso8c_Prueba_emulador.ipynb':
 'Repetimos en el emulador 41 muertes reales con las redes del experimento 2. La red del Paso 7 salvó 25 en nivel bajo '
 'y 24 en alto, igual o más que las regularizadas. Por las reglas fijadas antes, la red de peligro del Paso 7 se queda '
 'y el salto inteligente sigue apagado por defecto.',
'2_modelo_voz/Paso3f_Orden_fuego.ipynb':
 'Enseñamos la orden «fuego» por transferencia, ampliando la última capa de 8 a 9 salidas, y comparamos tres formas '
 'con tres semillas. Ganó el fine-tuning desde el pre-entrenamiento (F1 macro 0.927 en validación, media de las tres semillas). En test reconoce '
 '17 de 18 «fuego» y las clases de antes no empeoran (F1 0.953), aunque toma por «fuego» el 9.6 % de las palabras parecidas.',
'2_modelo_voz/Paso3g_Fuego_voces_grupo.ipynb':
 'Probamos «fuego» con 98 clips de cuatro personas del grupo. Bajar su umbral de 0.9 a 0.8 sube los aciertos de 0.571 '
 'a 0.735 sin cambiar las otras órdenes ni las falsas alarmas. El fine-tuning con las voces del grupo empeoró «fuego» '
 '(0.459), así que no se usa. La demo usa τ = 0.8 para todas las órdenes.',
'4_redes_de_ayuda/Paso9_Peligro_horizonte.ipynb':
 'Sacamos del emulador 8449 estados de 11 partidas y 3238 de los niveles del juego, y probamos cuatro redes de peligro '
 '(entrenadas en el Paso 9b) en dos exámenes. La red C predice mejor, pero en el emulador la red de la demo (A) salva '
 'más: 58 de 113 muertes en asistencia alta, contra 37 a 51 de las nuevas. Se queda la red del Paso 7: un ROC-AUC '
 'más alto no significa un mejor juego.',
'4_redes_de_ayuda/Paso9b_Entrenamiento_Kaggle.ipynb':
 'Entrenamos en Kaggle, con GPU, las cuatro redes de peligro del Paso 9 con tres semillas. La red C, con nuestras '
 'partidas y los niveles del juego, sube el ROC-AUC en «seguir» de 0.703 a 0.823 en niveles no vistos y de 0.932 a '
 '0.975 en partidas no vistas. Predecir mejor no es salvar a Mario: eso se prueba en el Paso 9.',
'4_redes_de_ayuda/Paso10_Peligro_mas_partidas.ipynb':
 'Volvimos a la etiqueta de siempre, sumamos tres partidas nuevas y cambiamos una sola cosa por red. La red F salva '
 'un poco más que la A en asistencia alta e interrumpe menos (7.8 contra 17.4 veces por minuto), pero falla una de '
 'las cuatro condiciones por muy poco: en asistencia baja salva 57.3 muertes de media contra 57.7 de la A. Por la '
 'regla fijada antes, la demo sigue con la red A.',
'4_redes_de_ayuda/Paso10b_Entrenamiento_Kaggle.ipynb':
 'Entrenamos en Kaggle las redes E, F y G del Paso 10. En niveles no vistos, el ROC-AUC en «seguir» sube de 0.703 (A) '
 'a 0.752 con más partidas (E) y a 0.804 al sumar los niveles del juego (F); batch normalization y dropout (G) casi no '
 'agregan.',
'5_evidencia/Evidencia_maquina_local.ipynb':
 'Recalculamos, sin entrenar nada, las cifras que se habían sacado en la máquina local fuera de los cuadernos. Jugando, la '
 'orden llega al botón con una mediana de 28 ms en 744 órdenes. También están los parámetros por capa (197,632 en la '
 'LSTM), los rangos de las etiquetas del Paso 8 (hasta 64,581 px), los 32,304 clips del pre-entrenamiento y el '
 'resultado de cada semilla del Paso 3f en prueba. También lee el tiempo que Kaggle guardó en cada cuaderno: los seis '
 'que usaron la GPU T4 suman 85.3 minutos, como mucho 99.6 Wh.',
'6_codigo_del_juego/Codigo_del_juego.ipynb':
 'Mostramos entero el programa que usa las redes: el juego por voz (juego/mario_voz.py), los módulos de intención, '
 'salto y peligro que también importan los cuadernos de los Pasos 5 a 10, y las herramientas con que el grupo grabó '
 'sus voces. Las dos últimas celdas comprueban que los 9 archivos de Python compilan y que el juego carga sus cuatro redes con '
 'los pesos guardados: voz con «fuego» (583,465 parámetros, 9 clases, τ = 0.8), intención (1,057), salto (106,472) y '
 'peligro (104,036). El juego no se ejecuta aquí porque necesita la ROM y el micrófono; lo medido al jugar está en la '
 'Parte 23.',
}


def paso(ruta):
    nombre = Path(ruta).stem.split('_')[0]
    return {'Codigo': 'Código'}.get(nombre, nombre.replace('Paso', 'Paso '))


def md(texto):
    return nbformat.v4.new_markdown_cell(texto)


indice = '\n'.join(f'| {i} | {paso(r)} | {q} | {w} |' for i, (r, w, s, q) in enumerate(CUADERNOS, 1))
celdas = [
    md('# Control por voz en español de un emulador de NES — Proyecto completo — Grupo 9\n\n'
       'Deep Learning · Universidad Privada Antenor Orrego · ciclo 2026-20\n\n'
       'Informe y repositorio: https://github.com/AngheloAP1203/Deep-SMB'),
    md('## Cómo leer este cuaderno\n\n'
       f'Reúne todo el proyecto, de principio a fin, en un solo archivo. Las partes 1 a {len(CUADERNOS) - 2} son los '
       f'{len(CUADERNOS) - 2} cuadernos en el orden en que se ejecutaron, con su código, sus celdas de texto y sus salidas. '
       f'La Parte {len(CUADERNOS) - 1} es un cuaderno de evidencia: recalcula las cifras que se habían sacado en la '
       f'máquina local fuera de los cuadernos. La Parte {len(CUADERNOS)} muestra entero el código del juego y de las herramientas.\n\n'
       '- **No se volvió a ejecutar.** Cada salida es la de la ejecución original de su cuaderno. '
       f'Solo las partes {len(CUADERNOS) - 1} y {len(CUADERNOS)} se ejecutaron al armar este cuaderno: leen archivos '
       'guardados y no entrenan nada.\n'
       '- **Cada parte empieza con un resumen breve** (qué hicimos, qué salió y qué decidimos). Sus cifras '
       'salen de las salidas de esa misma parte. El encabezado dice dónde se ejecutó: en Kaggle o en la máquina local.\n'
       '- **No está pensado para *Run All*.** Cada parte corrió en su propio entorno: la GPU de Kaggle, '
       'la ROM del juego o las grabaciones del grupo, que no se publican.\n'
       '- Los cuadernos de la máquina local empiezan con dos líneas que los ubican en la raíz del repositorio.\n'
       '- Los pasos 3f y 3g se hicieron después del Paso 8, pero se numeraron con el modelo de voz. '
       'El Paso 9 genera los datos en la máquina local, el 9b entrena con ellos en Kaggle y el 9 termina con los '
       'exámenes; lo mismo ocurre con el 10 y el 10b.'),
    md('## Índice\n\n| Parte | Paso | Qué hace | Dónde se ejecutó |\n|---|---|---|---|\n' + indice),
]

for i, (ruta, donde, slug, _) in enumerate(CUADERNOS, 1):
    nb = nbformat.read(RAIZ / 'cuadernos' / ruta, as_version=4)
    enlace = f' · [versión en Kaggle]({K}{slug})' if slug else ''
    celdas.append(md(f'---\n**Parte {i} de {len(CUADERNOS)}** · archivo `cuadernos/{ruta}` · '
                     f'ejecutado en {donde}{enlace}\n\n**En breve.** {RESUMEN[ruta]}'))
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
