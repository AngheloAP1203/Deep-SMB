# Guía del código

## Todo en un solo archivo

**[`Proyecto_completo_Grupo9.ipynb`](Proyecto_completo_Grupo9.ipynb)** reúne todo el proyecto, de principio a fin: los 22 cuadernos
en el orden de esta guía, con su código, sus celdas de texto y sus salidas, el cuaderno de evidencia como Parte 23
y el código del juego como Parte 24 ·
[ver en Kaggle](https://www.kaggle.com/code/angheloap12/proyecto-completo-control-por-voz-nes-grupo-9)

- No se volvió a ejecutar: cada salida es la de la ejecución original, en Kaggle o en la laptop.
- Cada parte empieza con una línea que dice de qué archivo viene y dónde se ejecutó, y un resumen breve
  cuyas cifras salen de las salidas de esa misma parte.
- La Parte 23, [`Evidencia_maquina_local`](5_evidencia/Evidencia_maquina_local.ipynb), recalcula sin entrenar las cifras que se
  sacaron en la laptop fuera de los cuadernos: latencia jugando, parámetros por capa, rangos de las etiquetas del
  Paso 8, clips del preentrenamiento, cada semilla de «fuego» en prueba y el tiempo de cada cuaderno en Kaggle.
- La Parte 24, [`Codigo_del_juego`](6_codigo_del_juego/Codigo_del_juego.ipynb), muestra entero el código del juego
  (`juego/`) y de las herramientas de grabación, y comprueba que el juego carga sus cuatro redes con los pesos guardados.
- Se arma con `python herramientas/unir_cuadernos.py`, que copia las celdas sin cambiarlas.

## Los cuadernos por separado

Los 22 cuadernos están ejecutados: se leen el código, el texto y las salidas sin volver a correrlos.
GitHub los ordena por nombre (`Paso10` aparece antes que `Paso5`); el orden correcto es el de esta guía.

- **Kaggle:** los que se entrenaron con GPU o con los datasets públicos. En Kaggle está la versión que se ejecutó.
- **Laptop:** los que necesitan la ROM o las grabaciones del grupo, que no se publican.
  Los marcados con **Laptop\*** tienen en Kaggle una copia para leer, con las mismas salidas.

Para volver a correrlos: [`documentos/COMO_CORRER.md`](../documentos/COMO_CORRER.md).

## 1. Orden en que se ejecutaron

| N.º | Cuaderno | Dónde | Qué hace | Kaggle |
|---|---|---|---|---|
| 1 | [`Paso1_Dataset_A`](1_datos/Paso1_Dataset_A.ipynb) | Kaggle, CPU | Conjunto A: decodifica los botones, 84 × 84, 15 Hz, limpieza y partición por nivel | [abrir](https://www.kaggle.com/code/angheloap12/paso-1-dataset-a-grupo-9) |
| 2 | [`Paso2_Dataset_C_voz`](1_datos/Paso2_Dataset_C_voz.ipynb) | Kaggle, CPU | Conjunto C: limpieza, partición por hablante, −20 dBFS, log-Mel y balanceo | [abrir](https://www.kaggle.com/code/angheloap12/paso-2-dataset-c-grupo-9) |
| 3 | [`Paso3_Modelo_voz`](2_modelo_voz/Paso3_Modelo_voz.ipynb) | Kaggle, GPU | CNN de voz: preentrenamiento, desde cero, FE y FT; umbral τ; prueba | [abrir](https://www.kaggle.com/code/angheloap12/paso-3-modelo-de-voz-grupo-9) |
| 4 | [`Paso3b_Voz_propia`](2_modelo_voz/Paso3b_Voz_propia.ipynb) | Laptop\* | Primera prueba con una voz propia | [abrir](https://www.kaggle.com/code/angheloap12/paso-3b-voz-propia-grupo-9) |
| 5 | [`Paso4_Modelo_juego`](3_modelo_juego/Paso4_Modelo_juego.ipynb) | Kaggle, GPU | CNN + LSTM frente a GRU, sin memoria y «repetir el último botón» | [abrir](https://www.kaggle.com/code/angheloap12/paso-4-modelo-de-juego-grupo-9) |
| 6 | [`Paso3c_Voces_grupo`](2_modelo_voz/Paso3c_Voces_grupo.ipynb) | Laptop\* | El modelo con cinco voces del grupo y ajuste LOSO | [abrir](https://www.kaggle.com/code/angheloap12/paso-3c-voces-del-grupo-grupo-9) |
| 7 | [`Paso3d_Modelo_voz_grupo`](2_modelo_voz/Paso3d_Modelo_voz_grupo.ipynb) | Laptop\* | Ajuste con las cinco voces (el modelo no se publica) | [abrir](https://www.kaggle.com/code/angheloap12/paso-3d-modelo-con-voces-del-grupo-grupo-9) |
| 8 | [`Paso3e_Control_MSWC`](2_modelo_voz/Paso3e_Control_MSWC.ipynb) | Kaggle, GPU | Decide: se conserva el modelo del Paso 3 | [abrir](https://www.kaggle.com/code/angheloap12/paso-3e-control-mswc-grupo-9) |
| 9 | [`Paso5_Modelo_intencion`](4_redes_de_ayuda/Paso5_Modelo_intencion.ipynb) | Laptop | MLP de intención: adelanta «arriba» unos 92 ms | — |
| 10 | [`Paso6_Salto_inteligente`](4_redes_de_ayuda/Paso6_Salto_inteligente.ipynb) | Laptop | CNN de salto (viene apagada) | — |
| 11 | [`Paso7_Asistencia_compartida`](4_redes_de_ayuda/Paso7_Asistencia_compartida.ipynb) | Laptop | CNN de peligro: la que usa la versión final | — |
| 12 | [`Paso8a_Datos_niveles`](4_redes_de_ayuda/Paso8a_Datos_niveles.ipynb) | Laptop | Datos de 30 niveles con un explorador automático | — |
| 13 | [`Paso8b_Preentrenamiento_Kaggle`](4_redes_de_ayuda/Paso8b_Preentrenamiento_Kaggle.ipynb) | Kaggle, GPU | Experimento 1: preentrenamiento y ajuste fino | [abrir](https://www.kaggle.com/code/angheloap12/paso-8b-preentrenamiento-32-niveles-grupo-9) |
| 14 | [`Paso8b2_Regularizacion_Kaggle`](4_redes_de_ayuda/Paso8b2_Regularizacion_Kaggle.ipynb) | Kaggle, CPU | Experimento 2: regularización | [abrir](https://www.kaggle.com/code/angheloap12/paso-8b2-regularizacion-grupo-9) |
| 15 | [`Paso8b3_Salto_limpio_Kaggle`](4_redes_de_ayuda/Paso8b3_Salto_limpio_Kaggle.ipynb) | Kaggle, CPU | Experimento 3: sin las 636 etiquetas dañadas | [abrir](https://www.kaggle.com/code/angheloap12/paso-8b3-salto-limpio-grupo-9) |
| 16 | [`Paso8c_Prueba_emulador`](4_redes_de_ayuda/Paso8c_Prueba_emulador.ipynb) | Laptop | Muertes reales repetidas con las redes nuevas | — |
| 17 | [`Paso3f_Orden_fuego`](2_modelo_voz/Paso3f_Orden_fuego.ipynb) | Kaggle, GPU | Orden «fuego» con transferencia de aprendizaje | [abrir](https://www.kaggle.com/code/angheloap12/paso-3f-orden-fuego-grupo-9) |
| 18 | [`Paso3g_Fuego_voces_grupo`](2_modelo_voz/Paso3g_Fuego_voces_grupo.ipynb) | Laptop | «Fuego» con las voces del grupo: τ de 0.9 a 0.8 | — |
| 19 | [`Paso9_Peligro_horizonte`](4_redes_de_ayuda/Paso9_Peligro_horizonte.ipynb) | Laptop\* | Parte 1: datos. Parte 2: carga los pesos de Kaggle. Partes 3 a 5: exámenes y decisión | [abrir](https://www.kaggle.com/code/angheloap12/paso-9-examen-de-peligro-grupo-9) |
| 20 | [`Paso9b_Entrenamiento_Kaggle`](4_redes_de_ayuda/Paso9b_Entrenamiento_Kaggle.ipynb) | Kaggle, GPU | Entrena las redes del Paso 9 | [abrir](https://www.kaggle.com/code/angheloap12/paso-9b-peligro-en-todos-los-niveles-grupo-9) |
| 21 | [`Paso10_Peligro_mas_partidas`](4_redes_de_ayuda/Paso10_Peligro_mas_partidas.ipynb) | Laptop\* | Parte 1: datos. Parte 2: carga los pesos de Kaggle. Partes 3 a 5: exámenes y decisión | [abrir](https://www.kaggle.com/code/angheloap12/paso-10-examen-de-peligro-grupo-9) |
| 22 | [`Paso10b_Entrenamiento_Kaggle`](4_redes_de_ayuda/Paso10b_Entrenamiento_Kaggle.ipynb) | Kaggle, GPU | Entrena las redes del Paso 10 | [abrir](https://www.kaggle.com/code/angheloap12/paso-10b-peligro-con-mas-partidas-grupo-9) |
| 23 | [`Evidencia_maquina_local`](5_evidencia/Evidencia_maquina_local.ipynb) | Laptop | Cifras calculadas en la laptop fuera de los cuadernos | — |
| 24 | [`Codigo_del_juego`](6_codigo_del_juego/Codigo_del_juego.ipynb) | Laptop | Código del juego y de las herramientas; carga las cuatro redes | — |

- Los pasos 3f y 3g se hicieron después del Paso 8, pero se numeraron con el modelo de voz.
- El Paso 9 genera los datos en la laptop, el 9b entrena con ellos en Kaggle y el 9 termina con los exámenes.
  Lo mismo pasa con el 10 y el 10b.
- Los cuadernos de la laptop empiezan con dos líneas que los ubican en la raíz del repositorio. En Kaggle no están.

## 2. Ruta para exponer

| Orden | Abrir (parte del cuaderno único) | Qué mostrar | Criterio |
|---|---|---|---|
| 1 | `Paso1_Dataset_A` (Parte 1) | Partes 2, 5, 6 y 8: botones decodificados, partición por nivel, limpieza con prueba de no fuga (`assert`), pesos por botón y normalización solo con entrenamiento | Tratamiento de los datos (8) |
| 2 | `Paso2_Dataset_C_voz` (Parte 2) | Partes 4, 6, 8 y 9: partición por hablante, limpieza, −20 dBFS, log-Mel, pesos por clase y muestreo por género | Tratamiento de los datos (8) |
| 3 | `Paso3_Modelo_voz` (Parte 3) | Partes 4 a 8: arquitectura, preentrenamiento, desde cero frente a FE y FT, umbral τ = 0.8 y prueba | Modelo (2), FE y FT (2), evaluación (2) |
| 4 | `Paso3c_Voces_grupo` y `Paso3e_Control_MSWC` (Partes 6 y 8) | Caída con voces reales (FR 0.056 → 0.305), ajuste LOSO y por qué se descartó el modelo ajustado | Evaluación (2), sesgo |
| 5 | `Paso4_Modelo_juego` (Parte 5) | Partes 5, 7, 8 y 9: LSTM frente a GRU, no supera la línea base, partición por episodio (+0.144 de AP) y filtros de Sobel | Modelo (2), evaluación (2) |
| 6 | `Paso7_Asistencia_compartida` (Parte 11) | Partes 2 y 4: ROC-AUC 0.967 frente a 0.755 de la regla y muertes evitadas | Evaluación (2) |
| 7 | `Paso10_Peligro_mas_partidas` (Parte 21) | Parte 5: la regla fijada antes decide y se mantiene la red del Paso 7 | Evaluación (2) |
| 8 | [`juego/JUGAR.bat`](../juego) (código en la Parte 24) | Demostración en vivo con el micrófono | Exposición y programa (2) |

## 3. Qué sale de cada paso

| Paso | Deja | Lo usa |
|---|---|---|
| 1 | Dataset A en Kaggle (`smb-dataset-a-grupo9`) | Paso 4 |
| 2 | Dataset C en Kaggle (`smb-dataset-c-grupo9`) | Pasos 3, 3e y 3f |
| 3 | `modelos/voz/modelo_voz.pt` y `cuerpo_preentrenado.pt` | Pasos 3b a 3g |
| 3f | `modelos/voz/modelo_voz_fuego.pt` | Versión final |
| 4 | `modelos/juego/modelo_juego.pt` | Solo evaluación |
| 5 | `modelos/intencion/modelo_intencion.pt` | Versión final |
| 6 y 8b3 | `modelos/salto/modelo_salto.pt` y `modelo_salto_paso8.pt` | Versión final (apagado) |
| 7 | `modelos/asistencia/modelo_peligro.pt` | Versión final |
| 8 a 10 | Tablas en `resultados/` | Decisión: se mantiene la red del Paso 7 |
