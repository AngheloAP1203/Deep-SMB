# Deep-SMB — Grupo 9

Control por voz en español de un emulador NES. Proyecto final de Deep Learning, UPAO.

Una persona con movilidad reducida en las manos dice una orden en español
("derecha", "salta", "alto") y Mario la ejecuta en el emulador.

## Qué hay en este repositorio

| Archivo | Qué es |
|---|---|
| `Paso1_Dataset_A.ipynb` | Construcción del Dataset A (secuencias de juego) a partir de smbdataset |
| `LEEME_Kaggle.md` | Cómo correr el cuaderno en Kaggle y qué mirar en cada parte |

El cuaderno está subido ya ejecutado (Kaggle, versión 3: 2 h 10 min, sin errores),
así que se pueden leer todas sus tablas y figuras sin volver a correrlo. El dataset
que produce (1.31 GB) se queda en Kaggle; no cabe en el repositorio.

Los documentos de planificación del grupo no están aquí: se comparten aparte.

## Cómo correrlo

Ver `LEEME_Kaggle.md`. En resumen: importar el cuaderno en Kaggle, añadir
el dataset `data-smbros` como Input, Accelerator en None, y ejecutar una
parte a la vez revisando el punto de control de cada una.

## Fuentes de datos

| Fuente | Para qué | Licencia |
|---|---|---|
| smbdataset (Pinto, 2021) | Fotogramas y botones de partidas de Super Mario | CC BY 4.0 |
| MSWC español | Palabras habladas en español | CC BY 4.0 |
| MUSAN | Ruido y música para aumentación | CC BY 4.0 |
| Grabaciones propias | Las órdenes con nuestras voces | Propia, con consentimiento |
