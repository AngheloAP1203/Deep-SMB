# Cómo correr los cuadernos

Los cuadernos están en [`cuadernos/`](../cuadernos/README.md). Las demás rutas de esta guía se cuentan desde la
carpeta principal del repositorio.

## Paso a paso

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

1. Cada persona graba con `GRABAR.bat` (ver [`GUIA_GRABAR.md`](../herramientas/GUIA_GRABAR.md)) y envía su ZIP.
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

## En Kaggle

| Qué | Enlace |
|---|---|
| Los 22 cuadernos, el de evidencia y el código del juego unidos en uno, con sus salidas (no se vuelve a ejecutar) | https://www.kaggle.com/code/angheloap12/proyecto-completo-control-por-voz-nes-grupo-9 |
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
