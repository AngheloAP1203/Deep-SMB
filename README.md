# Deep-SMB — Grupo 9

Control por voz en español de un emulador NES. Proyecto final de Deep Learning, UPAO.

Una persona con movilidad reducida en las manos dice una orden en español
("derecha", "arriba", "alto") y Mario la ejecuta en el emulador.

## Qué hay en este repositorio

| Archivo | Qué es |
|---|---|
| `Informe_Final_Grupo9.docx` · `.pdf` | Informe final en APA 7: planteamiento, datos, modelos, resultados, impacto ético y legal, limitaciones y capturas de evidencia |
| `Paso1_Dataset_A.ipynb` | Construcción del Dataset A (secuencias de juego) a partir de smbdataset |
| `Paso2_Dataset_C_voz.ipynb` | Construcción del Dataset C (órdenes de voz) a partir del MSWC español y del ruido de MUSAN |
| `Paso3_Modelo_voz.ipynb` | Modelo de voz: pre-entrenamiento con 100 palabras del MSWC y comparación de desde cero, feature extraction y fine-tuning en las órdenes |
| `Paso3b_Voz_propia.ipynb` | Prueba del modelo de voz con grabaciones propias hechas con el micrófono de la laptop (se ejecuta en local; las grabaciones no se publican) |
| `Paso3c_Voces_grupo.ipynb` | El modelo de voz con cinco personas del grupo (por persona y por género) y ajuste fino *leave-one-speaker-out* (se ejecuta en local; las grabaciones no se publican) |
| `Paso3d_Modelo_voz_grupo.ipynb` | El modelo de voz ajustado con las cinco personas del grupo (se ejecuta en local; el modelo resultante no se publica porque se entrenó con voces) |
| `Paso3e_Control_MSWC.ipynb` | Compara en el MSWC el modelo del Paso 3 con el del Paso 3d y decide cuál usa la versión final: el del Paso 3, porque el ajustado da más falsas alarmas (se ejecuta en Kaggle) |
| `Paso3f_Orden_fuego.ipynb` | Una orden nueva, «fuego», para lanzar bolas de fuego: transferencia de aprendizaje con 160 clips del MSWC y palabras parecidas como contraejemplo, en tres formas (feature extraction y dos fine-tuning) y con tres semillas. Gana el fine-tuning desde el pre-entrenamiento: en test reconoce 17 de 18 «fuego» sin empeorar las otras órdenes (se ejecuta en Kaggle con GPU, 10 minutos) |
| `Paso3g_Fuego_voces_grupo.ipynb` | «fuego» con cuatro personas del grupo: por qué fallaba en la versión final y dos arreglos. Bajar el umbral de 0.9 a 0.8 sube los aciertos de 57 % a 73 %; el fine-tuning con las voces del grupo, medido *leave-one-speaker-out*, empeora y se descarta (se ejecuta en local; las grabaciones no se publican) |
| `Paso4_Modelo_juego.ipynb` | Modelo de juego: CNN + memoria (GRU, LSTM o ninguna; en validación ganó la LSTM) que predice los botones del paso siguiente, comparado con «repetir el último botón» |
| `Paso5_Modelo_intencion.ipynb` | Modelo de intención: una MLP que, mirando el juego (enemigos, huecos, muros), estima si el jugador va a decir «arriba» en 0.5 s, entrenada con nuestras partidas de la versión final. Su fusión con el modelo de voz hace que «arriba» llegue unos 90 ms antes (se ejecuta en local: necesita la ROM, los registros de la versión final y las voces del grupo) |
| `Paso6_Salto_inteligente.ipynb` | Salto inteligente: una CNN mira el nivel alrededor de Mario y elige cuánto saltar y avanzar cuando el jugador dice «arriba». Las etiquetas salen de probar 20 saltos en el emulador desde momentos de nuestras partidas. Con partidas no vistas, Mario sigue vivo en el 81.3 % frente al 72.0 % del salto fijo; donde el jugador de verdad dijo «arriba», 83.4 % frente a 81.5 %. En la versión final viene apagado (se ejecuta en local; el dataset generado está en `resultados/paso6/` y con él se puede volver a entrenar sin la ROM) |
| `Paso7_Asistencia_compartida.ipynb` | Asistencia compartida: una CNN de peligro estima, para 4 maneras de seguir, si Mario sigue vivo en 1.2 s, y la versión final salta o frena sola en el último momento seguro. Predice el peligro con ROC-AUC 0.967 (regla a mano 0.755). Repitiendo en el emulador las 39 muertes de nuestras partidas, Mario pasa vivo 24 (el registro no anotaba todas las caídas a un hueco; el Paso 9 repite la prueba con 113 muertes, huecos incluidos); a cambio, actúa unas 9 veces por minuto (se ejecuta en local; el dataset generado está en `resultados/paso7/`) |
| `Paso8a_Datos_niveles.ipynb` | Datos de todo el juego: un explorador automático recorre 30 de los 32 niveles en el emulador moviéndose como se juega por voz y prueba, en 4682 estados, los 20 saltos y las 4 reacciones de peligro. También agrega la partida del 9 de diciembre a los datos reales. Encontró la bandera en 8 niveles (se ejecuta en local, 68 minutos; necesita la ROM) |
| `Paso8b_Preentrenamiento_Kaggle.ipynb` | Experimento 1 (Kaggle, GPU): preentrenar con los niveles generados y ajustar con partidas reales (feature extraction y fine-tuning). Particiones por nivel y por partida, sin fuga. No mejora: la red sobreajusta a los niveles que ve y, sola, tiene ROC-AUC 0.429 en nuestras partidas |
| `Paso8b2_Regularizacion_Kaggle.ipynb` | Experimento 2 (Kaggle, CPU): batch normalization, dropout, parada temprana y entrenamiento conjunto. La red solo generada sube a ROC-AUC 0.713 en partidas reales y 0.784 en niveles nuevos, pero la red de peligro del Paso 7 sigue siendo la mejor (0.962). Las curvas revelaron etiquetas de avance corruptas en los castillos con laberinto |
| `Paso8b3_Salto_limpio_Kaggle.ipynb` | Experimento 3 (Kaggle, CPU): el salto con esas 636 etiquetas fuera de la pérdida (pérdida enmascarada). Con datos limpios se ve sobreajuste desde la época 3-4. Al decir «arriba», la mejor red sobrevive 84.5 % frente a 82.6 % de la versión final, una diferencia dentro de la variación entre partidas |
| `Paso8c_Prueba_emulador.ipynb` | Las 41 muertes reales repetidas en el emulador con cada red de peligro (la del Paso 7 salva 25 y 24) y la escalera del final de 1-1: la red de salto sube a la torre (82 px) donde el salto vertical de la versión final no avanza (se ejecuta en local) |
| `Paso9_Peligro_horizonte.ipynb` | ¿Sirve entrenar la red de peligro con todos los niveles? Compara cuatro redes en 113 muertes de nuestras partidas y 196 de niveles no vistos, repetidas en el emulador. Las nuevas predicen mejor el peligro pero salvan menos (la mejor, 45.1 % contra 51.6 % de la del Paso 7), así que la versión final no cambia (se ejecuta en local; necesita la ROM y los pesos que deja `Paso9b` en Kaggle) |
| `Paso9b_Entrenamiento_Kaggle.ipynb` | Entrena la red de peligro con nuestras partidas y con 30 niveles del juego: 154 redes para probar siempre con partidas o niveles no vistos, en 17 minutos de GPU. Con los niveles, el ROC-AUC de «seguir» sube de 0.703 a 0.823 en niveles no vistos y de 0.932 a 0.975 en nuestras partidas (se ejecuta en Kaggle) |
| `Paso10_Peligro_mas_partidas.ipynb` | Vuelve a la etiqueta del Paso 7 y prueba por separado más partidas, los niveles del juego y más regularización, en 142 muertes nuestras y 196 de niveles no vistos. La mejor red (F) empata con la de la versión final (43.9 % contra 42.3 % y 15.0 % contra 13.3 %, asistencia alta) y actúa menos de la mitad de veces, pero no cumple la regla fijada antes, así que la versión final no cambia (se ejecuta en local; necesita la ROM y los pesos de `Paso10b`) |
| `Paso10b_Entrenamiento_Kaggle.ipynb` | Entrena las 181 redes del Paso 10 en Kaggle con GPU, en unos 24 minutos. En niveles no vistos, el ROC-AUC de «seguir» sube de 0.703 a 0.804 con los niveles del juego (se ejecuta en Kaggle) |
| `juego/` | La versión final: `JUGAR.bat` abre una ventana que escucha el micrófono y mueve a Mario en nes-py con el modelo de voz del Paso 3f (siete órdenes) y las ayudas de los Pasos 5 a 8. Cada uno pone su propia ROM; ver `juego/README.md` |
| `modelos/` | Lo que generaron las corridas de los cuadernos en Kaggle: `voz/modelo_voz.pt` (modelo del Paso 3, FT), `voz/modelo_voz_fuego.pt` (con «fuego», el que usa la versión final), `voz/cuerpo_preentrenado.pt`, `juego/modelo_juego.pt` (CNN + LSTM) y, en cada carpeta, `historial.csv` y `resultados.json` con las tablas |
| `GUIA_GRABAR.md` | Guía para que otra persona descargue solo el programa de grabación, grabe su voz y envíe el ZIP |
| `GUIA_GRABAR_FUEGO.md` | Lo mismo, solo para la orden nueva «fuego» (35 clips, 3 minutos) |
| `herramientas/` | `GRABAR.bat`: doble clic para grabar las órdenes con el formato del Dataset C; al final crea un ZIP para enviar · `grabar_app.py`: la ventana · `COMO_GRABAR.md`: instrucciones para quien graba y consentimiento |
| `figuras/` | Las figuras que generan los cuadernos: `P*` del Dataset A, `C*` del Dataset C, `V*` del modelo de voz y `J*` del modelo de juego (las mismas que se ven dentro de ellos) |
| `capturas/` | Capturas de los resultados de los cuadernos, una por celda (tablas y gráficas); el número es el de la celda. Las de los Pasos 3b, 3c y 3e se tomaron de la pantalla y las demás se generan a partir del cuaderno ejecutado |
| `resultados/` | Los archivos pequeños que dejaron en Kaggle los cuadernos de los Datasets A y C y del Paso 3e (tablas CSV y JSON), copiados tal cual; ver `resultados/README.md` |
| `ESTADO_DEL_PROYECTO.md` | Resumen para el grupo: la idea, el plan, los resultados hasta hoy y lo que falta |
| `CHECKLIST.md` | Lista de lo hecho y lo que falta del plan |
| `CUMPLIMIENTO_CRITERIOS.md` | Los criterios de evaluación: qué pide cada uno, qué está cumplido y con qué archivo, y qué falta |
| `IMPACTO_ETICA_Y_LIMITACIONES.md` | Texto para el documento final: por qué Deep Learning y no Whisper, sesgo y equidad, uso de recursos, impacto social, legal y ético con mitigaciones, ODS, limitaciones con números y reproducibilidad |
| `requirements.txt` | Dependencias, con las versiones de las corridas |
| `Plan_y_avance.md` | Plan del proyecto, estado de cada parte, decisiones pendientes y qué sigue |

Los cuadernos están subidos ya ejecutados, así que se pueden leer todas sus tablas y
figuras sin volver a correrlos. Los datasets que producen (1.31 GB el A, 2.04 GB el C)
se quedan en Kaggle; no caben en el repositorio.

## En Kaggle

| Qué | Enlace |
|---|---|
| Cuaderno del Dataset A, ejecutado | https://www.kaggle.com/code/angheloap12/paso-1-dataset-a-grupo-9 |
| Fuente smbdataset (copia para usar como Input, CC BY 4.0) | https://www.kaggle.com/datasets/angheloap12/data-smbros |
| Dataset A ya procesado (salida del cuaderno, CC BY 4.0) | https://www.kaggle.com/datasets/angheloap12/smb-dataset-a-grupo9 |
| Cuaderno del Dataset C, ejecutado | https://www.kaggle.com/code/angheloap12/paso-2-dataset-c-grupo-9 |
| Dataset C ya procesado (salida del cuaderno, CC BY 4.0) | https://www.kaggle.com/datasets/angheloap12/smb-dataset-c-grupo9 |
| Cuaderno del modelo de voz, ejecutado (el modelo está en `modelos/voz/`; en Kaggle, en el Output de la versión 1) | https://www.kaggle.com/code/angheloap12/paso-3-modelo-de-voz-grupo-9 |
| Cuaderno de la prueba con una voz propia (ejecutado en la laptop; en Kaggle solo se ve) | https://www.kaggle.com/code/angheloap12/paso-3b-voz-propia-grupo-9 |
| Cuaderno de las voces del grupo (ejecutado en la laptop; en Kaggle solo se ve, porque las grabaciones no se suben) | https://www.kaggle.com/code/angheloap12/paso-3c-voces-del-grupo-grupo-9 |
| Cuaderno que entrena el modelo con las cinco voces del grupo (ejecutado en la laptop; el modelo no se publica) | https://www.kaggle.com/code/angheloap12/paso-3d-modelo-con-voces-del-grupo-grupo-9 |
| Cuaderno que compara en el MSWC el modelo del Paso 3 con el ajustado con las voces del grupo, ejecutado (el modelo ajustado está en un dataset privado) | https://www.kaggle.com/code/angheloap12/paso-3e-control-mswc-grupo-9 |
| Cuaderno de la orden «fuego», ejecutado (salidas en `resultados/paso3f/`) | https://www.kaggle.com/code/angheloap12/paso-3f-orden-fuego-grupo-9 |
| Cuaderno del modelo de juego, ejecutado (el modelo está en `modelos/juego/`; en Kaggle, en el Output de la versión 2) | https://www.kaggle.com/code/angheloap12/paso-4-modelo-de-juego-grupo-9 |
| Paso 8b, experimento 1, ejecutado (versión 4; salidas en `resultados/paso8/kaggle_exp1/`) | https://www.kaggle.com/code/angheloap12/paso-8b-preentrenamiento-32-niveles-grupo-9 |
| Paso 8b2, experimento 2, ejecutado (salidas en `resultados/paso8/kaggle_exp2/`) | https://www.kaggle.com/code/angheloap12/paso-8b2-regularizacion-grupo-9 |
| Paso 8b3, experimento 3, ejecutado (salidas en `resultados/paso8/kaggle_exp3/`) | https://www.kaggle.com/code/angheloap12/paso-8b3-salto-limpio-grupo-9 |
| Paso 9, los dos exámenes (ejecutado en la laptop; en Kaggle solo se ve, porque la ROM no se sube) | https://www.kaggle.com/code/angheloap12/paso-9-examen-de-peligro-grupo-9 |
| Paso 9b, entrenamiento, ejecutado (los pesos están en el Output de la versión 1) | https://www.kaggle.com/code/angheloap12/paso-9b-peligro-en-todos-los-niveles-grupo-9 |
| Paso 10, los dos exámenes (ejecutado en la laptop; en Kaggle solo se ve) | https://www.kaggle.com/code/angheloap12/paso-10-examen-de-peligro-grupo-9 |
| Paso 10b, entrenamiento, ejecutado (los pesos están en el Output de la versión 1) | https://www.kaggle.com/code/angheloap12/paso-10b-peligro-con-mas-partidas-grupo-9 |

Para ver rápido cómo vamos, leer `ESTADO_DEL_PROYECTO.md`. Para continuar el trabajo, `Plan_y_avance.md`: la sección 3 dice qué
está hecho y la sección 6 el orden de lo que falta.

## Cómo correrlo

**Dataset A**

1. En Kaggle: **File → Import Notebook** y subir `Paso1_Dataset_A.ipynb`.
2. **Add Input**: el dataset con la fuente de smbdataset (`data-smbros`). Si no se
   añade, el cuaderno descarga la fuente y necesita **Internet: On**.
3. **Accelerator: None**: no se entrena nada.
4. **Save Version → Save & Run All**. La Parte 4 es la más lenta; la salida va
   imprimiendo los segundos.
5. En la pestaña **Output** de la versión → **New Dataset**, para que los cuadernos
   de los modelos lo usen con **Add Input → Your Work**.

**Dataset C**

1. En Kaggle: **File → Import Notebook** y subir `Paso2_Dataset_C_voz.ipynb`.
2. **Internet: On**: descarga el MSWC español y MUSAN de Hugging Face. No necesita Input.
3. **Accelerator: None**.
4. **Save Version → Save & Run All**. Lo más lento es la descarga del MSWC (853 s en la versión entregada).
5. **Output → New Dataset**, igual que con el A.

**Modelo de voz**

1. En Kaggle: **File → Import Notebook** y subir `Paso3_Modelo_voz.ipynb`.
2. **Add Input**: `smb-dataset-c-grupo9`.
3. **Accelerator: GPU T4**. **Internet** no hace falta.
4. **Save Version → Save & Run All** (unos 8 minutos con GPU).

**Modelo de juego**

1. En Kaggle: **File → Import Notebook** y subir `Paso4_Modelo_juego.ipynb`.
2. **Add Input**: `smb-dataset-a-grupo9`.
3. **Accelerator: GPU T4**. **Internet** no hace falta.
4. **Save Version → Save & Run All** (unos 19 minutos con GPU).

**Prueba con voz propia (en la laptop)**

1. Grabar con `python herramientas/grabar_app.py` (queda en `~/Grabaciones_Grupo9`).
2. Copiar `modelos/voz/modelo_voz.pt` a `~/Modelos_Grupo9/` (es el mismo archivo del Output de la versión 1 del cuaderno del modelo de voz en Kaggle).
3. `pip install torch librosa soundfile pandas matplotlib nbconvert` y ejecutar `Paso3b_Voz_propia.ipynb`.

**Modelo de intención (en la laptop)**

1. Jugar con la versión final (`juego/JUGAR.bat`): cada partida queda en `juego/registros/` (no se sube).
2. Con la ROM en `juego/Super_Mario_Bros.nes` y las voces en `voces/`, ejecutar `Paso5_Modelo_intencion.ipynb` (en CPU).
3. Deja `modelos/intencion/modelo_intencion.pt`, que la versión final carga sola, y las tablas en `resultados/paso5/`.

**Salto inteligente (en la laptop)**

Ejecutar `Paso6_Salto_inteligente.ipynb`. Si existe `resultados/paso6/dataset_saltos.npz`, lo usa y no necesita
la ROM. Si no existe, lo genera con la ROM y las partidas de `juego/registros/`. Deja `modelos/salto/modelo_salto.pt`,
que la versión final carga sola.

**Asistencia compartida (en la laptop)**

Ejecutar `Paso7_Asistencia_compartida.ipynb`. Genera los datos con la ROM y las partidas de `juego/registros/`
(unos 36 minutos con 7 procesos), entrena la red de peligro, repite las muertes en el emulador y deja
`modelos/asistencia/modelo_peligro.pt`, que la versión final carga sola. Si existe `resultados/paso7/dataset_peligro.npz`,
lo usa; la Parte 4 siempre necesita la ROM.

**Paso 8: datos de todo el juego (laptop y Kaggle)**

1. En la laptop, con la ROM: `Paso8a_Datos_niveles.ipynb` (unos 70 minutos). Deja la carpeta `kaggle_paso8/`, que no se sube.
2. Subir esa carpeta como dataset privado de Kaggle (`smb-paso8-grupo9`) y ejecutar ahí `Paso8b`, `Paso8b2` y `Paso8b3`. Sus salidas
   están en `resultados/paso8/kaggle_exp1`, `kaggle_exp2` y `kaggle_exp3`.
3. En la laptop: `Paso8c_Prueba_emulador.ipynb` (unos 10 minutos).

**Voces del grupo (en la laptop)**

1. Cada persona graba con `GRABAR.bat` (ver `GUIA_GRABAR.md`) y envía su ZIP.
2. Cada ZIP se descomprime en `voces/<código>/` (la carpeta `voces/` no se sube).
3. Ejecutar `Paso3c_Voces_grupo.ipynb` (unos 50 minutos en CPU por el ajuste fino).

## Modelos ya entrenados

Los archivos de `modelos/` son los mismos que dejaron las versiones ejecutadas de los
cuadernos en Kaggle. Con ellos se puede usar o evaluar los modelos sin volver a
entrenar. Solo hay que volver a correr un cuaderno si se cambia su código; si solo
cambia el texto, basta con editar las celdas de texto.

```python
import torch
voz = torch.load("modelos/voz/modelo_voz.pt", map_location="cpu", weights_only=False)
# claves: pesos, clases, ordenes, umbral, estrategia, configuracion, mu, sigma, cfg
juego = torch.load("modelos/juego/modelo_juego.pt", map_location="cpu", weights_only=False)
# claves: pesos, memoria, botones, evaluados, umbral, mu, sigma, cfg
intencion = torch.load("modelos/intencion/modelo_intencion.pt", map_location="cpu", weights_only=False)
# claves: pesos, oculto, mu, sigma, rasgos, partidas, etiqueta (la red está en juego/intencion.py)
salto = torch.load("modelos/salto/modelo_salto.pt", map_location="cpu", weights_only=False)
# claves: pesos, castigo, candidatos, partidas (la red está en juego/salto.py)
salto8 = torch.load("modelos/salto/modelo_salto_paso8.pt", map_location="cpu", weights_only=False)
# claves: pesos, arquitectura (bn, dropout), castigo, candidatos, partidas, variante; es el que usa la versión final
peligro = torch.load("modelos/asistencia/modelo_peligro.pt", map_location="cpu", weights_only=False)
# claves: pesos, margen, politicas, niveles, partidas (la red está en juego/asistencia.py)
```

Las clases de las redes están definidas en `Paso3_Modelo_voz.ipynb` y
`Paso4_Modelo_juego.ipynb`.

## Fuentes de datos

| Fuente | Para qué | Licencia |
|---|---|---|
| smbdataset (Pinto, 2021) | Fotogramas y botones de partidas de Super Mario | CC BY 4.0 |
| MSWC español | Palabras habladas en español | CC BY 4.0 |
| MUSAN | Ruido para aumentación y clase «silencio» | Creative Commons o dominio público, según cada archivo |
| Grabaciones propias | Las órdenes con nuestras voces | Propia, con consentimiento |
