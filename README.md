# Deep-SMB — Grupo 9

Control por voz en español de un emulador NES. Proyecto final de Deep Learning, UPAO.

Una persona con movilidad reducida en las manos dice una orden en español
("derecha", "salta", "alto") y Mario la ejecuta en el emulador.

## Qué hay en este repositorio

| Archivo | Qué es |
|---|---|
| `Paso1_Dataset_A.ipynb` | Construcción del Dataset A (secuencias de juego) a partir de smbdataset |
| `figuras/` | Las 5 figuras que genera el cuaderno (las mismas que se ven dentro de él) |
| `Plan_y_avance.md` | Plan del proyecto, estado de cada parte, decisiones pendientes y qué sigue |

El cuaderno está subido ya ejecutado, así que se pueden leer todas sus tablas y
figuras sin volver a correrlo. El dataset que produce (1.31 GB) se queda en Kaggle;
no cabe en el repositorio.

## En Kaggle

| Qué | Enlace |
|---|---|
| Cuaderno del Dataset A, ejecutado | https://www.kaggle.com/code/angheloap12/paso-1-dataset-a-grupo-9 |
| Fuente smbdataset (copia para usar como Input, CC BY 4.0) | https://www.kaggle.com/datasets/angheloap12/data-smbros |
| Dataset A ya procesado (salida del cuaderno, CC BY 4.0) | https://www.kaggle.com/datasets/angheloap12/smb-dataset-a-grupo9 |

Para continuar el trabajo, empezar por `Plan_y_avance.md`: la sección 3 dice qué
está hecho y la sección 6 el orden de lo que falta.

## Cómo correrlo

1. En Kaggle: **File → Import Notebook** y subir `Paso1_Dataset_A.ipynb`.
2. **Add Input**: el dataset con la fuente de smbdataset (`data-smbros`). Si no se
   añade, el cuaderno descarga la fuente y necesita **Internet: On**.
3. **Accelerator: None**: no se entrena nada.
4. **Save Version → Save & Run All**. La Parte 4 es la más lenta; la salida va
   imprimiendo los segundos.
5. En la pestaña **Output** de la versión → **New Dataset**, para que los cuadernos
   de los modelos lo usen con **Add Input → Your Work**.

## Fuentes de datos

| Fuente | Para qué | Licencia |
|---|---|---|
| smbdataset (Pinto, 2021) | Fotogramas y botones de partidas de Super Mario | CC BY 4.0 |
| MSWC español | Palabras habladas en español | CC BY 4.0 |
| MUSAN | Ruido para aumentación y clase «silencio» | Creative Commons o dominio público, según cada archivo |
| Grabaciones propias | Las órdenes con nuestras voces | Propia, con consentimiento |
