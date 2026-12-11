# Proyecto final — Grupo 9 · Plan, avance y cumplimiento de la rúbrica

**Control por voz en español de un emulador NES** · Deep Learning · UPAO
Versión 2 — 5 de diciembre de 2026 · estado actualizado al 7 de diciembre de 2026.

> Qué cambió respecto de la v1: ocho correcciones, listadas en la sección 10. El estado de hoy está en la sección 3.

---

## 1. En una frase

Una persona con movilidad reducida en las manos dice una orden en español («derecha», «arriba», «alto»…) y Mario la ejecuta en un emulador de NES. Para eso entrenamos:

- un **modelo de voz** que reconoce la orden;
- un **modelo de juego** que aprende de partidas grabadas cómo se juega (y, si llegamos, decide si el salto es corto o largo).

---

## 2. Lo que pidió el profesor, con sus palabras

Esta tabla existe para que nadie tenga que volver a la grabación. La columna de la izquierda es lo que él dijo; la de la derecha, dónde lo cumplimos.

| Lo que dijo | Dónde lo cumplimos |
|---|---|
| «por qué el problema importa, a quiénes afecta, por qué se debe resolver con Deep Learning» | §5.1 |
| «la tarea concreta, si es clasificación, detección, regresión, generación» | §5.1 |
| «entradas, las salidas y el alcance» | §5.1 |
| «las métricas… **que haya sentido entre F1 a UC**» | §5.1 — **corregido en la v2**: se añade AUC/AP y el umbral |
| «que la fuente sea confiable» | §5.2 |
| «que no estén bajando un dataset como tal y lo estén implementando» | §5.2 — tres datasets propios |
| «que la limpieza de los datos sea la correcta» | §5.2 |
| «que el balanceo de las clases sea la estimada la correcta» | §5.2 |
| «normalización, redimensionado, **tokenización si corresponde**, algún tipo de codificación» | §5.2 — **corregido**: se explica por qué la tokenización no aplica |
| «**el tipo del dato y el modelo**» | §5.2 — **corregido**: tabla de tipos |
| «data augmentation adecuada» | §5.2 |
| «si han dividido correctamente los datos… que no hay un data leakage» | §5.2 |
| «un manejo de desbalance en caso hubiera» | §5.2 |
| «si para la tarea han usado correctamente las capas que corresponden, CNN, …, Transformer» | §5.3 |
| «feature extraction, fine tuning de una manera correcta» | §5.4 |
| «si la evaluación y el análisis de resultados es la correcta, es decir, **si lo pueden sustentar**» | §5.5 |
| «manejo de tiempo, la **demo funcional**, hasta dónde han llegado» | §5.6 |
| «**describir su comprensión de la arquitectura** que están planteando» | §5.3 — **corregido**: tabla capa por capa |
| «explicar el porqué del uso del parámetro» | §5.5 — tabla de hiperparámetros |
| «hasta un día antes» de la presentación | §3 — **falta la fecha** |
| Se elimina MLOps y despliegue | Fuera del alcance, §6 |

### Rúbrica (20 puntos)

| Criterio | Pts |
|---|---|
| Planteamiento del problema | 4 |
| **Tratamiento de los datos** | **8** |
| Modelo adecuado al dominio | 2 |
| Feature extraction y fine-tuning | 2 |
| Entrenamiento y evaluación | 2 |
| Exposición, demo y defensa | 2 |

Con **problema + datos bien hechos (12 puntos) se aprueba**. Por eso el esfuerzo va primero ahí. Pero ojo: la penalización de hasta −8 se aplica **sobre el total**, así que unos datos impecables que nadie sepa explicar pueden terminar en cero.

---

## 3. Estado real, hoy

**Dónde está todo:**

| Qué | Enlace |
|---|---|
| Código y documentos | https://github.com/AngheloAP1203/Deep-SMB |
| Cuaderno del Dataset A, ejecutado | https://www.kaggle.com/code/angheloap12/paso-1-dataset-a-grupo-9 |
| Fuente smbdataset subida a Kaggle (pública, CC BY 4.0) | https://www.kaggle.com/datasets/angheloap12/data-smbros |
| Dataset A ya procesado, para los cuadernos de los modelos (público, CC BY 4.0) | https://www.kaggle.com/datasets/angheloap12/smb-dataset-a-grupo9 |
| Cuaderno del Dataset C, ejecutado | https://www.kaggle.com/code/angheloap12/paso-2-dataset-c-grupo-9 |
| Dataset C ya procesado (público, CC BY 4.0) | https://www.kaggle.com/datasets/angheloap12/smb-dataset-c-grupo9 |
| Cuaderno del modelo de voz, ejecutado (público; el modelo está en `modelos/voz/` del repo y en el Output de la versión 1) | https://www.kaggle.com/code/angheloap12/paso-3-modelo-de-voz-grupo-9 |
| Cuaderno del modelo de juego, ejecutado (público; el modelo está en `modelos/juego/` del repo y en el Output de la versión 2) | https://www.kaggle.com/code/angheloap12/paso-4-modelo-de-juego-grupo-9 |
| Cuaderno de la prueba con una voz propia, ejecutado en la laptop (público) | https://www.kaggle.com/code/angheloap12/paso-3b-voz-propia-grupo-9 |
| Cuaderno de las voces del grupo, ejecutado en la laptop (público; las grabaciones no se suben) | https://www.kaggle.com/code/angheloap12/paso-3c-voces-del-grupo-grupo-9 |
| Cuaderno del modelo con las cinco voces del grupo, ejecutado en la laptop (público; el modelo no se publica) | https://www.kaggle.com/code/angheloap12/paso-3d-modelo-con-voces-del-grupo-grupo-9 |
| Cuaderno de la comparación en el MSWC (Paso 3e, público) | https://www.kaggle.com/code/angheloap12/paso-3e-control-mswc-grupo-9 |

**Hecho:**

- **Dataset A** (`Paso1_Dataset_A.ipynb`) ejecutado completo en Kaggle con Save & Run All (versión 5, sin errores, 3562.4 s según los metadatos del cuaderno; mismos números que las versiones 3 y 4; solo cambian las palabras de las órdenes). Salidas principales: 737,134 fotogramas → 280 episodios → 184,176 pasos a 15 Hz; partición por nivel con 21 niveles en train, 5 en val y 6 en test (69.5 / 15.2 / 15.3 % de los pasos); ventanas: train 117,912 · val 1,622 · test 1,622; dataset de 1.31 GB.
- El cuaderno integra el **Paso 0** (respuesta al profesor sobre los filtros) como su Parte 3, así que `01_Dataset_Derivado_Kaggle.ipynb` **queda retirado**. Ver §10, corrección 2.
- **Dataset C** (`Paso2_Dataset_C_voz.ipynb`) ejecutado completo en Kaggle (versión 4, sin errores, 1568.4 s según los metadatos del cuaderno; la versión 4 corrige los pesos de muestreo para que solo igualen mujeres y hombres dentro de cada orden, y guarda ruido MUSAN aparte para val y test). Órdenes elegidas por la celda: alto, derecha, izquierda, arriba (saltar), espera (pausar) y sigue (reanudar). 45,006 clips finales: KWS train 4,760 · val 432 · test 615 (8 clases) y FE train 32,304 · val 2,846 · test 4,049 (100 palabras). Ningún hablante en dos particiones. En test hay pocos clips de mujeres en algunas órdenes («espera» 1, «derecha» 3): el MSWC tiene muy pocos (19 y 38 en total).
- **Modelo de voz** (`Paso3_Modelo_voz.ipynb`) ejecutado completo en Kaggle con GPU T4 (versión 1, sin errores; 484.1 s según los metadatos del cuaderno). CNN de 583,336 parámetros (2.33 MB). Pre-entrenamiento con 100 palabras: exactitud 0.882 en val y 0.889 en test. En las órdenes, F1 macro en val: desde cero 0.904, FE 0.805, FT 0.906; se elige FT. En test (una sola vez, con el umbral τ = 0.8 elegido en val) FT da F1 macro 0.927 limpio, 0.927 con ruido a 10 dB y 0.895 a 0 dB; falsas alarmas 0.040 y falso rechazo 0.056 en limpio (desde cero: F1 0.849 · 0.764 · 0.645; FE: 0.873 · 0.850 · 0.758). Falso rechazo por género en test con FT: mujeres 0.081 (37 clips), hombres 0.033 (90 clips); sin el equilibrio por género: 0.027 y 0.033. Latencia en CPU de Kaggle (1 hilo): 7.1 ms por clip. La lectura de cada resultado va en el cuaderno, debajo de su tabla.
- **Prueba con voz propia** (`Paso3b_Voz_propia.ipynb`, ejecutado en la laptop): 210 clips grabados por una persona del grupo con el micrófono de la laptop (25 por orden en 5 formas de hablar, 40 de otras palabras, 20 de silencio). Con el nivel llevado a −20 dBFS: F1 macro 0.800 (0.927 en el test del MSWC), falsas alarmas 0.033 y falso rechazo 0.260 (39 de 150 órdenes; 0.056 en el MSWC). Ninguna orden se confundió con otra: las perdidas salen «desconocido» o «silencio». «sigue» es la más difícil (0.52). Latencia del modelo en la laptop: 5.6 ms. Las grabaciones no se publican.
- **Voces del grupo** (`Paso3c_Voces_grupo.ipynb`, ejecutado en la laptop): 5 personas (4 hombres y 1 mujer), 210 clips cada una, 1,050 en total, con consentimiento y código anónimo. Modelo del Paso 3 con nivel a −20 dBFS: falso rechazo entre 0.260 y 0.360 según la persona (0.305 en total, 229 de 750), falsas alarmas 0.050 (15 de 300); la mujer 0.320 y los hombres 0.302, dentro del rango de los hombres (con una sola mujer no se puede concluir sobre sesgo por género). Una sola orden tomada por otra. Ajuste fino LOSO (se ajusta con 4 personas y se prueba con la quinta; épocas elegidas solo con las 4): falso rechazo de 0.305 a 0.165 (124 de 750), F1 macro de 0.753 a 0.859, falsas alarmas iguales (0.050); mejora a las 5 personas. Si el ajuste empeora el MSWC se comprobó después, en el Paso 3e.
- **Modelo con las voces del grupo** (`Paso3d_Modelo_voz_grupo.ipynb`, ejecutado en la laptop): la misma receta del LOSO, ahora con las 5 personas (1,050 clips) y 15 épocas (la mediana de las elegidas en el LOSO); 128 s en CPU. No se publica porque se entrenó con voces; está en un dataset privado de Kaggle. `Paso3e_Control_MSWC.ipynb` lo compara en Kaggle con el del Paso 3 en el MSWC y decide cuál usa la demo (regla fijada antes: F1 macro en val baja como mucho 0.02 y falsas alarmas como mucho 0.02). **Resultado (Paso 3e, Kaggle, GPU T4, 41 s):** el modelo del Paso 3 reproduce su test (0.927 · 0.040 · 0.056). En val sin ruido el ajustado baja el F1 de 0.946 a 0.939 pero sus falsas alarmas son 0.028 (> 0.02), así que **la demo usa el modelo del Paso 3**. En test: F1 0.927 → 0.918, falsas alarmas 0.040 → 0.057, F1 con ruido a 0 dB 0.895 → 0.841; falso rechazo de mujeres 0.081 → 0.054 (37 clips).
- **Modelo de juego** (`Paso4_Modelo_juego.ipynb`) ejecutado en Kaggle con GPU T4 (versión 2, sin errores; 1,129.3 s según los metadatos del cuaderno). En validación: GRU 0.508 y 0.501 de AP macro (tasas 1e-3 y 3e-4), LSTM 0.528, CNN sin memoria 0.498; se elige CNN + LSTM (1,073,576 parámetros, 4.29 MB). Umbrales por botón en validación: derecha 0.35, izquierda 0.4, B 0.05, A 0.5. En test (niveles nuevos), F1 macro 0.575 frente a 0.880 de «repetir el último botón»: la red pierde en los cuatro botones; AUC-ROC macro 0.676 y AP macro 0.544. Con partición por episodio la AP macro de validación sube a 0.672 (+0.144): memoriza el decorado. 7 de 32 filtros de la primera capa se parecen a Sobel. Latencia en CPU (1 hilo): 3.8 ms por ventana, 1.3 ms paso a paso.
- **nes-py** corre en la laptop (gym-super-mario-bros); se usó para comprobar las direcciones de RAM de la posición de Mario.
- **Demo** (`juego/mario_voz.py`, se abre con `juego/JUGAR.bat`): micrófono → modelo de voz del Paso 3 → botones → nes-py. Se probó con la ROM pasándole grabaciones; falta probarla hablando al micrófono y medir el tiempo de toda la cadena. Cada sesión guarda sus tiempos en `juego/registros/` (no se sube).
- **Archivos que dejaron las corridas en Kaggle:** los pequeños están en `resultados/` (Datasets A y C y Paso 3e) y en `modelos/` (Pasos 3 y 4), copiados tal cual. La lista de lo hecho y lo que falta está en `CHECKLIST.md`.
- El Output de la versión 5 está publicado como dataset `smb-dataset-a-grupo9`. Los cuadernos de los modelos lo añaden con **Add Input → Your Work** y leen `dataset_A/frames_84.npy` y `dataset_A/manifiesto_ventanas.csv` sin volver a procesar la fuente.

**Pendiente:** probar la demo hablando, documento final y ensayo. Lo que pide la rúbrica oficial y todavía falta está en la §12.

> **Dato que falta y del que depende todo lo demás: la fecha de entrega.** El profesor dijo que publicaría la rúbrica oficial «la siguiente semana» con la fecha. Hasta saberla, el orden de la §6 es una prioridad, no un cronograma. **Alguien tiene que confirmarla esta semana.**

---

## 4. Los datos que usamos

| Fuente | Para qué | Licencia |
|---|---|---|
| **smbdataset** | Partidas de Super Mario: fotogramas + botones pulsados | CC BY 4.0 |
| **MSWC español** | Palabras habladas en español, miles de hablantes | CC BY 4.0 |
| **MUSAN** | Ruido, música y habla para aumentación y prueba de falsas alarmas | Creative Commons o dominio público, según cada archivo |
| **Grabaciones propias** | Las órdenes con nuestras voces: 5 personas, 1,050 clips (Pasos 3b a 3e). No se publican | Propia, con consentimiento |

Con ellas construimos **3 datasets propios**:

| Dataset | Sale de | Lo usa |
|---|---|---|
| **A · Secuencias de juego** | smbdataset | Modelo de juego |
| **B · Duración del salto** (etiqueta nueva) | smbdataset | Cabeza de salto (si hay tiempo) |
| **C · Órdenes de voz** | MSWC + grabaciones + MUSAN | Modelo de voz |

---

## 5. Cumplimiento de la rúbrica, punto por punto


### 5.1 Planteamiento del problema (4 pts)

| Exige el profesor | Cómo lo cumplimos | Estado |
|---|---|---|
| Contexto y a quién afecta | Personas con movilidad reducida en las manos que no pueden usar un control | hecho |
| Por qué Deep Learning | La voz varía entre personas, micrófonos y ruido; reglas fijas no alcanzan. Además corre **sin Internet** y en CPU, con un vocabulario fijo y corto (por eso no usamos un reconocedor general tipo Whisper) | pendiente escribirlo así en el documento |
| Tarea concreta | Voz: **clasificación multiclase** (orden + «desconocido» + «silencio»). Juego: **clasificación multietiqueta** (8 botones a la vez) | hecho |
| Entradas y salidas | Voz: 1 s de audio → log-Mel 40×101 → orden. Juego: 16 imágenes 84×84 → 8 botones | hecho |
| Alcance | Super Mario Bros; demo local; sin despliegue | hecho |

#### Métricas (corregido en la v2)

El profesor nombró **F1 y AUC**. La v1 solo tenía F1. Quedan así:

| Modelo | Métrica principal | Por qué esa y no otra | Además |
|---|---|---|---|
| Juego (multietiqueta) | **F1 macro por botón** | Los botones están desbalanceados; la exactitud global premiaría no pulsar nada | **AUC-ROC y precisión media (AP) por botón**, que no dependen del umbral |
| Juego | **Umbral de decisión** | Con sigmoide hay que elegir dónde cortar. No se deja en 0.5 por defecto: se elige **en validación**, maximizando F1 macro, y se reporta el valor | Matriz de confusión por botón |
| Voz (multiclase) | **F1 macro** y exactitud | Las clases quedan equilibradas por diseño, pero «desconocido» no | Matriz de confusión |
| Voz (uso real) | **FRR** (falso rechazo) y **falsas alarmas por hora** | Un juego no se controla con exactitud de laboratorio: importa cuántas veces ignora la orden y cuántas veces actúa sola | Latencia en ms |
| Salto | Exactitud balanceada | Tres clases desbalanceadas | Error medio en fotogramas |

**Por qué no AUC en todo:** con tres clases y muchas muestras, el AUC multiclase dice poco sobre lo que se siente al jugar. Donde sí aporta es en el modelo multietiqueta, porque separa la calidad del modelo de la elección del umbral. Esto hay que saber explicarlo, no solo ponerlo.

| Lista de órdenes | **Sale de los datos** (Dataset A, Parte 7), no se inventa | decide el grupo |

### 5.2 Tratamiento de los datos (8 pts) — el más importante

| Exige el profesor | Dataset A (juego) | Dataset C (voz) | Estado |
|---|---|---|---|
| **Fuente confiable** | smbdataset, publicado y citado | MSWC y MUSAN, publicados y citados; grabaciones con consentimiento | hecho |
| **Transformación real** | PNG sueltos → secuencias de 16 pasos; botones escondidos en el nombre → vector de 8 bits en el orden del emulador | .opus 48 kHz → float32 → 16 kHz → 1 s exacto → int16 → log-Mel 40×101; la palabra de cada orden se elige por cuántos clips tiene | hecho |
| **Limpieza** | Se quitan start/select, huecos, pantallas negras y ventanas congeladas, con tabla de cuántas quita cada filtro | Se quitan clips con error, duración distinta de 1 s, silenciosos (< −45 dBFS), saturados y duplicados (MD5), con tabla de cuántos quita cada filtro (894 de 45,471) | hecho |
| **Balanceo** | Solo en train: submuestreo de «ningún botón» si supera a la combinación más frecuente (en la corrida no hizo falta: 11,667 < 48,696) + peso por botón en la pérdida | Solo en train: peso por clase en la pérdida + peso de muestreo que iguala géneros dentro de cada clase | hecho |
| **Normalización** | ÷255 y z con media y desviación **solo de train** | Voz a −20 dBFS (pico ≤ 0.99); log-Mel estandarizado por banda con stats de train | hecho |
| **Redimensionado** | 240×256 → sin marcador → 84×84 en gris | Recorte o relleno a 16,000 muestras (1 s) → log-Mel 40 bandas × 101 tramas | hecho |
| **Codificación** | Multietiqueta de 8 bits (no 256 clases) | Multiclase con softmax: 6 órdenes + desconocido + silencio | hecho |
| **Tokenización** | **No aplica, y hay que saber por qué** (ver abajo) | **No aplica** | hecho (explicado) |
| **Tipo del dato** | Ver tabla de tipos (abajo) | Ver tabla de tipos | hecho |
| **Aumentación adecuada** | Desplazamiento ±4 px igual en los 16 pasos; borrado de un paso. **Sin volteo** (invierte izquierda y derecha) | Ruido MUSAN de train (SNR 0–20 dB), desplazamiento ±100 ms, ganancia ±6 dB, SpecAugment. **Sin invertir el audio** | hecho |
| **Partición sin fuga** | **Por nivel**: test solo con niveles nunca vistos. Por episodio solo para comparar cuánto memoriza | Por hablante, equilibrando cada orden y cada género (las listas oficiales del MSWC comparten hablantes); MUSAN partido **por archivo** | hecho |
| **Prueba de no fuga** | `assert` de que ningún nivel ni episodio está en dos particiones | `assert` por hablante | hecho |
| **Evidencia** | Tabla de conteos, figura antes/después, distribución de clases, manifiesto CSV, semilla 42 | Tablas de elección de órdenes, género, partición y limpieza; 4 figuras; manifiesto CSV; hoja de datos; semilla 42 | hecho |

#### Tokenización: por qué no aplica (añadido en la v2)

El profesor dijo «tokenización **si corresponde**». Aquí no corresponde, y esa es la respuesta:

- No procesamos texto. El modelo de voz no transcribe palabras: **clasifica un segundo de audio** dentro de un vocabulario cerrado de órdenes. No hay vocabulario de subpalabras, ni embeddings de texto, ni secuencia de tokens que decodificar.
- Lo que sí hay es una **discretización equivalente**, y conviene presentarla como tal: el audio continuo se convierte en una rejilla de 40 bandas Mel × 101 tramas, y la acción del jugador se convierte en un vector de 8 bits. Eso cumple la función que cumpliría la tokenización en un problema de texto.
- Si usáramos un reconocedor general (Whisper, por ejemplo) sí habría tokens. No lo usamos porque tiene que correr sin Internet y en CPU, y el vocabulario es de 4 a 6 palabras.

#### Tipo del dato y el modelo (añadido en la v2)

| Dato | En disco | Al entrar al modelo | Por qué |
|---|---|---|---|
| Imágenes del juego | `uint8` 84×84 | `float32` normalizada | `uint8` ocupa 4 veces menos; la red necesita flotantes |
| Botones (entrada) | `uint8`, un bit por botón | — | 8 botones caben en un byte |
| Botones (etiqueta) | `uint8` | `float32` de 8 valores 0/1 | `BCEWithLogitsLoss` espera flotantes, no enteros |
| Audio | WAV 16 bits | log-Mel `float32` | 16 kHz basta para voz; el espectrograma es la entrada de la CNN |

**La pregunta que viene detrás:** ¿por qué multietiqueta y no 256 clases? Porque se puede saltar y avanzar a la vez. Con 256 clases, «derecha» y «derecha + A» serían clases sin relación entre sí, y la mayoría de las 256 no aparece nunca en los datos. Por eso **sigmoide por botón, no softmax**.

#### Respuesta a la observación que ya hizo el profesor

Dijo que en el castillo el % de bordes casi no bajaba (7.0 → 6.8) y que la métrica de Mario dependía de un píxel y tres imágenes. La respuesta está en **`Paso1_Dataset_A.ipynb`, Parte 3**:

- El % de bordes era **relativo al máximo de la misma imagen**: si el suavizado baja todo, el máximo también baja y el porcentaje no se mueve. Se reemplaza por **energía de bordes en el fondo**, que es absoluta.
- El píxel de Mario se había elegido con Sobel Y, así que favorecía a Sobel Y. Se reemplaza por **contraste Mario/fondo** usando la caja real de Mario, leída de la RAM del NES que viene dentro de cada PNG, sobre **cientos de fotogramas** por tipo de escenario.

hecho Parte 3 corrida y con su lectura. Con la medida antigua el suavizado bajaba el % de bordes solo entre 0.95 y 2.86 puntos; con la energía de bordes del fondo la textura queda en 0.59 a 0.61 de la original y baja en el 100 % de los fotogramas (100 por tipo de nivel). El contraste Mario/fondo sube entre 1.14 y 1.35 veces.

### 5.3 Modelo adecuado al dominio (2 pts)

| Modelo | Capas | Por qué esas capas | Estado |
|---|---|---|---|
| Voz | CNN de 4 bloques sobre log-Mel | El espectrograma es una imagen de tiempo × frecuencia | hecho (`Paso3_Modelo_voz.ipynb`, Parte 4) |
| Juego | CNN + LSTM (ganó a la GRU en validación) | La CNN ve cada imagen; la memoria recuerda lo que pasó en los 16 pasos | hecho (`Paso4_Modelo_juego.ipynb`, Partes 4 y 5) |
| Salto (si hay tiempo) | La misma LSTM + cabeza de 3 salidas | Reutiliza lo aprendido | pendiente |

#### Entregable obligatorio: tabla de arquitectura (añadido en la v2)

El profesor dijo «**sobre todo**, describir su comprensión de la arquitectura». Una lista de capas no alcanza. Por cada modelo hay que tener, impresa desde el cuaderno:

| Columna | Qué va |
|---|---|
| Capa | Conv2d, BatchNorm, GRU, Linear… |
| Forma de entrada → salida | Por ejemplo `(16, 1, 84, 84) → (16, 32, 20, 20)` |
| Parámetros | Cuántos, y el total al final |
| Por qué | Por qué ese kernel, ese stride, ese tamaño |

Y hay que poder responder, sin leer: por qué la CNN reduce 84×84 a 7×7 antes de la memoria, por qué 3136 valores por paso, qué pasaría con una capa más o menos, y por qué LSTM y no GRU (se compararon en validación: AP macro 0.528 la LSTM y 0.508 la GRU, aunque la GRU tiene menos parámetros).

**Puente con lo visto en clase:** se muestran los filtros que aprende la primera capa y se comparan con Sobel. Conecta el cuaderno de filtros con el modelo final.

### 5.4 Feature extraction y fine-tuning (2 pts)

| Dónde | Feature extraction | Fine-tuning | Estado |
|---|---|---|---|
| **Voz (garantizado)** | Entrenar con MSWC (miles de voces) | Ajustar a las órdenes con sus clips del MSWC, tasa de aprendizaje más baja (las grabaciones del grupo se usaron como prueba y para un ajuste aparte, Pasos 3b a 3e) | hecho (`Paso3_Modelo_voz.ipynb`, Partes 5 y 6; comparado con desde cero) |
| Juego → salto (opcional) | LSTM congelada, solo se entrena la cabeza | Descongelar la LSTM con tasa baja | pendiente |

En cada caso se compara contra **entrenar desde cero**, para mostrar si la transferencia aporta. Sin esa comparación, no se puede sustentar que sirvió.

> **Riesgo que la v1 no decía:** la decisión 6 recorta el modelo 1-A y la decisión 5 permite recortar el salto adaptativo. Si se recortan los dos, **el feature extraction y el fine-tuning quedarían solo en la voz**. Por eso la cadena MSWC (muchas palabras) → órdenes **no es negociable** y se hace temprano, no al final. Son 2 puntos que dependen de un solo experimento.

### 5.5 Entrenamiento y evaluación (2 pts)

| Qué | Estado |
|---|---|
| **Tabla de hiperparámetros** con el porqué de cada valor (pérdida, optimizador, tasa de aprendizaje, lote, épocas, umbral, dropout) | voz y juego hechos |
| Curvas de pérdida train/validación con early stopping | voz y juego hechos |
| Líneas base: persistencia («repetir el último botón») para el juego; sin fine-tuning y sin ruido para la voz | voz hecho (desde cero, FE y FT; test con y sin ruido) · juego hecho (la red no le gana a «repetir el último botón»: 0.575 contra 0.880) |
| Ajustes solo con validación; **test una sola vez al final** | voz y juego hechos |
| **Umbral de la sigmoide elegido en validación**, con el valor reportado | voz hecho (umbral de confianza τ = 0.8) · juego hecho (un umbral por botón) |
| Latencia de toda la cadena en ms (meta ≤ 300 ms desde que termina la palabra) | modelo de voz solo: 7.1 ms en CPU de Kaggle y 5.6 ms en la laptop · cadena completa pendiente |
| Cada resultado con su interpretación, escrita por nosotros | voz y juego hechos (borrador para que el grupo lo revise) |

Él dijo que tendría «algún modelo de referencia» para debatir en clase. Las líneas base son la defensa: si nuestro modelo no le gana a «repetir el último botón», hay que decirlo nosotros antes de que lo diga él.

### 5.6 Exposición, demo y defensa (2 pts)

| Qué | Estado |
|---|---|
| Demo: jugar Mario por voz en una laptop (nes-py) | programa hecho (`juego/`) y probado con la ROM pasándole grabaciones; falta probarlo hablando |
| Reparto: cada integrante explica un dataset o un modelo | decide el grupo |
| Ensayo con las preguntas de la §8 | pendiente **agendar fecha** |

> La cadena micrófono → modelo de voz → botones → emulador ya está en `juego/mario_voz.py`. Falta probarla hablando al micrófono y medir su latencia con el CSV que guarda cada sesión.

---

## 6. Orden de trabajo

| # | Paso | Cuaderno | Estado |
|---|---|---|---|
| 1 | Dataset A, Parte 3: **Paso 0 (filtros)** | `Paso1_Dataset_A.ipynb` | hecho |
| 2 | Dataset A, resto (partición, ventanas, balanceo, aumentación) | `Paso1_Dataset_A.ipynb` | hecho |
| 3 | Probar nes-py en la laptop | — | hecho |
| 4 | Dataset C (voz): con **MSWC**; preparado para sumar grabaciones propias como prueba más adelante | `Paso2_Dataset_C_voz.ipynb` | hecho |
| 5 | Modelo de voz: MSWC (muchas palabras) → órdenes → comparación con desde cero | `Paso3_Modelo_voz.ipynb` | hecho, con la lectura de cada resultado |
| 6 | Modelo de juego + tabla de arquitectura + hiperparámetros + resultados | `Paso4_Modelo_juego.ipynb` | hecho, con la lectura de cada resultado |
| 7 | Dataset B + cabeza de salto | `Paso5_Dataset_B_salto.ipynb` | pendiente si hay tiempo |
| 8 | Demo | `juego/mario_voz.py` | programa hecho; falta probarlo hablando |
| 9 | Documento final y ensayo de defensa | — | pendiente |

**Fuera del alcance** (y lo decimos nosotros, no esperamos a que lo pregunte): despliegue, MLOps, servicio web, otros juegos de NES, órdenes nuevas con pocos ejemplos, modelo 1-A de autoencoder + k-means.

---

## 7. Decisiones que el grupo tiene que aprobar

1. **Las órdenes de voz.** Las propone el Dataset A a partir de los datos. Quedaron **6**: alto, derecha, izquierda y arriba (saltar) salen de los datos; espera y sigue (pausar y reanudar con start) son de control, **no 8**. La palabra de cada acción es la que más clips tiene en el MSWC (Dataset C, Parte 2): «salta» tenía 61 clips, «arriba» 192; «pausa» 6, «espera» 113. Propuesta: corregir el documento al número real en lugar de inventar órdenes.
2. **Voces.** El 6 dic se decidió avanzar solo con MSWC. Después sí grabamos: 5 personas, 210 clips cada una (Pasos 3b y 3c), porque con el micrófono de la laptop el modelo perdía muchas órdenes. El modelo ajustado con esas voces (Paso 3d) no pasó el control del Paso 3e, así que la demo usa el modelo del Paso 3.
3. **El botón B** (pulsado casi siempre). Mantenerlo como uno de los 8 botones con su peso, o quitarlo de la predicción. Decidido para la demo: B queda pulsado siempre y no lleva orden de voz.
4. **Normalización de las imágenes.** Global de train o por fotograma. La figura del Dataset A ayuda; si no está claro, se comparan las dos en validación.
5. **El salto adaptativo.** Si no hay tiempo, la orden de saltar («arriba») usa un pulso de duración fija (que además es la línea base) y se dice así. No se promete en la demo algo que no esté hecho.
6. **El modelo 1-A (autoencoder + k-means).** Propuesta: **recortarlo**. El modelo de juego se entrena directamente con los botones. Menos modelos, mejor defendidos.
7. **Umbral de la sigmoide:** se fija en validación, no en 0.5 por costumbre.
8. **Reparto de la exposición:** quién explica cada parte. Cada tema necesita un dueño, no dos.

---

## 8. Preguntas probables del profesor

| Pregunta | Respuesta corta |
|---|---|
| ¿No usaron el dataset tal cual? | No: cambiamos formato, etiquetas, tamaño, frecuencia y partición. Tabla de conteos de cada paso |
| ¿Cómo evitaron la fuga? | Partición por nivel (y por hablante en voz); estadísticos solo de train; MUSAN partido por archivo; asserts |
| ¿Por qué por nivel y no por episodio? | El jugador repite niveles; el modelo podría memorizar el decorado. Lo medimos comparando las dos particiones |
| ¿Cómo balancearon? | Solo en train; val y test conservan la distribución real del juego |
| ¿Por qué no voltean las imágenes? | Convierte «derecha» en «izquierda» y la etiqueta queda mal |
| ¿Por qué 84×84 y gris? | Tamaño estándar de las CNN para juegos de Atari/NES; el color y el marcador no dicen qué botón se pulsa |
| ¿Por qué sigmoide y no softmax? | Se pueden pulsar varios botones a la vez |
| **¿Hay tokenización?** | No corresponde: no procesamos texto, clasificamos 1 s de audio en un vocabulario cerrado. La discretización equivalente es el log-Mel y el vector de 8 bits |
| **¿Qué umbral usan y por qué?** | El que maximiza F1 macro en validación; se reporta el valor. No 0.5 por defecto |
| **¿Por qué AUC además de F1?** | El AUC no depende del umbral, así que separa la calidad del modelo de dónde cortamos |
| **Describa su arquitectura** | Tabla capa por capa con formas y parámetros; por qué cada kernel y cada stride |
| ¿Por qué LSTM y no GRU? | Se compararon las dos (y una CNN sin memoria) en validación: AP macro 0.528 la LSTM, 0.508 la GRU y 0.498 sin memoria. Suponíamos que ganaría la GRU por tener menos parámetros; no fue así |
| ¿Dónde está el feature extraction y dónde el fine-tuning? | Voz: entrenar con muchas palabras del MSWC (FE) y ajustar a las órdenes (FT), comparado contra desde cero |
| ¿Cómo saben que funciona con otra voz? | Test de MSWC con hablantes que el modelo no oyó; y 210 grabaciones propias con el micrófono de la laptop (`Paso3b_Voz_propia.ipynb`): ahí el falso rechazo sube a 0.260. Con cinco personas del grupo (`Paso3c_Voces_grupo.ipynb`) es 0.305, y ajustando con las otras cuatro baja a 0.165 |
| ¿Por qué el % de bordes no bajaba? | Era relativo al máximo de la misma imagen; lo cambiamos por medidas absolutas (Dataset A, Parte 3) |
| ¿Por qué solo un jugador? | Limitación del dataset; lo compensamos probando en niveles no vistos |
| ¿Qué pasa si le quitan una capa a la CNN? | Hay que poder contestarlo, aunque sea razonando: menos capacidad, campo receptivo más chico |

---

## 10. Qué se corrigió en esta versión

| # | Corrección | Por qué |
|---|---|---|
| 1 | **Falta la fecha de entrega** y se marca como bloqueante | El profesor dijo que la publicaría; sin ella el cronograma es humo |
| 2 | **`01_Dataset_Derivado_Kaggle.ipynb` queda retirado** | El Paso 0 ya está dentro de `Paso1_Dataset_A.ipynb` (Parte 3). Mantener dos cuadernos con particiones y remuestreos distintos nos deja contradiciéndonos en la sustentación |
| 3 | **Se añade AUC/AP y el umbral de decisión** | Él nombró «F1 a UC» con todas sus letras; la v1 solo tenía F1 |
| 4 | **Se explica por qué la tokenización no aplica** | Él dijo «tokenización si corresponde». No contestarlo parece un olvido |
| 5 | **Tabla de tipo del dato** | Él lo listó como criterio: «el tipo del dato y el modelo» |
| 6 | **Tabla de arquitectura capa por capa** obligatoria | Él dijo «sobre todo, describir su comprensión de la arquitectura» |
| 7 | **La cadena FE/FT de voz se declara no negociable** | Si se recortan el 1-A y el salto, esos 2 puntos se quedaban sin respaldo |
| 8 | **Estado real:** el cuaderno no se ha ejecutado; nes-py y el ensayo tienen fecha | La v1 daba por hecho avances que no existen todavía |

---

## 11. Preguntas de los puntos de control (sacadas del cuaderno el 6 dic 2026)

Estaban dentro de `Paso1_Dataset_A.ipynb` como «Punto de control». Se sacaron porque eran instrucciones para el grupo, no parte de lo que se entrega. Cada uno las responde **con sus palabras y mirando las salidas del cuaderno ejecutado**.

### 11.1 · Punto de control 3
La figura `P3_cajas_ram.png`, la figura `P3_contraste_filtros.png` y las tablas 3.3 y 3.4.

**Lo que tienen que poder responder con estos números** (son las preguntas que el profesor ya dejó escritas):
1. En el castillo, ¿la **energía del fondo** baja con el suavizado aunque el **% de bordes** casi no cambie? ¿Por qué una medida lo ve y la otra no?
2. Con cientos de fotogramas y una caja que no favorece a ningún filtro, ¿**Sobel Y** sigue ganando en contraste, o era efecto de haber elegido el píxel con Sobel Y?
3. ¿En qué escenario Mario destaca menos? ¿Coincide con lo que vieron a simple vista?
4. ¿La conclusión del cuaderno de filtros se mantiene, cambia o se matiza?

### 11.2 · Punto de control 4
La tabla de remuestreo y la última línea de la celda anterior (episodios, pasos, huecos y pasos planos).

**Qué deben poder explicar:** si la moda por bit pierde menos pulsaciones de **A** que la moda de la combinación, y por qué. Pista: un salto corriendo cambia la combinación (de `der+B` a `der+B+A`) aunque derecha y B sigan pulsados igual.

### 11.3 · Punto de control 5
La tabla de la partición (qué niveles quedaron en cada parte y su % de pasos).

**Qué mirar:** ¿los porcentajes se acercan a 70/15/15? ¿Hay algún tipo de escenario que solo aparece en val o en test? Si un nivel de agua queda en test, el modelo verá agua por primera vez ahí: eso es un **cambio de distribución** y hay que decirlo al analizar los resultados.

### 11.4 · Punto de control 6
La **tabla de limpieza** y el mensaje de la prueba de no fuga.

**Qué deben poder explicar:** qué filtro quita más ventanas y si eso tiene sentido. El análisis anterior del dataset no encontró huecos ni pantallas negras en la muestra revisada; si aquí aparecen muchas, hay que mirar por qué antes de seguir.

### 11.5 · Punto de control 7
Las tablas de prevalencia, combinaciones y acciones, y las tres líneas de las órdenes.

**Decisiones que tienen que escribir ustedes, con estos números:**
1. **Las órdenes finales.** Si los datos dan 4 o 5 órdenes y el documento promete 8, se corrige el documento: no se rellenan órdenes para llegar a 8.
2. **El botón B.** Está pulsado casi siempre. Opciones: mantenerlo como uno de los 8 bits con su peso en la pérdida, o quitarlo de la predicción (en la demo queda pulsado siempre, sin orden de voz). Escriban cuál y por qué.

### 11.6 · Punto de control 8
La tabla de balanceo, la línea de μ y σ, y la figura `P8_intensidad_por_nivel.png`.

**Decisión de normalización que deben escribir:** si la intensidad varía mucho entre niveles (castillos y subterráneos oscuros frente a exteriores claros):
- **z global de train:** conserva la diferencia entre niveles claros y oscuros, que puede ser información útil, pero un nivel de test muy oscuro queda lejos de lo que el modelo vio.
- **z por fotograma:** cada imagen queda con media 0, así que todos los niveles se parecen, pero se pierde el brillo absoluto.

La clase `SecuenciasSMB` acepta las dos (`norm='global'` o `norm='fotograma'`). Si no pueden decidir con la figura, se entrena con las dos y se compara en **validación**, nunca en test.

### 11.7 · Punto de control 10
La salida de la celda de guardado (tamaño y volumen) y la figura `P10_antes_despues.png`.

**Para guardar el dataset en Kaggle y no reprocesarlo nunca más:**
1. **Save Version** → **Save & Run All** (Quick Save no ejecuta el cuaderno).
2. Cuando termine, en la pestaña **Output** del cuaderno → **New Dataset** → nombre `smb-dataset-a-grupo9`.
3. Los cuadernos de los modelos lo añaden con **Add Input → Your Work**.

**Lo que tienen que escribir ustedes en el documento** (con sus palabras, usando las tablas de este cuaderno): por qué se parte por nivel, qué quitó cada filtro, qué regla de remuestreo se eligió y por qué, cómo se balanceó y por qué val/test no se tocan, por qué no se voltean las imágenes, y la conclusión corregida del Paso 0.

### 11.8 · Estado al 6 dic 2026

- El cuaderno se ejecutó completo en Kaggle (versión 3, Save & Run All, 7791 s, sin errores).
- Se corrigieron frases del cuaderno que no coincidían con sus salidas: rango de y, tiempo de la Parte 4, submuestreo de «nada» (no se aplicó: 11,667 < 48,696), estadístico de val (ahora sobre 200 ventanas por partición), hoja de datos. Se vuelve a ejecutar en Kaggle para que texto, código y salidas sean de la misma corrida.
- `LEEME_Kaggle.md` sale del repositorio público (tenía instrucciones viejas); los pasos para correrlo están en el README.
- Después se volvió a ejecutar: el Output publicado como `smb-dataset-a-grupo9` es el de la versión 5, y sus tablas pequeñas están en `resultados/dataset_A/`.


---

## 12. Rúbrica oficial de la plataforma (vista el 6 dic 2026)

La entrega se califica en la plataforma con **3 criterios que suman 20 puntos**. Lo que el profesor dijo en clase (§2) se toma como el detalle de cómo evalúa dentro de estos tres.

| Criterio | Pts | Qué pide | Qué hay hoy | Qué falta |
|---|---|---|---|---|
| **CE3_CD1** | 10 | Seleccionar, adaptar e implementar redes profundas (CNN, LSTM, GRU o Transformers), optimizar el rendimiento y justificar estándares éticos: evitar sesgos, garantizar equidad, uso eficiente de recursos | Modelo de voz (CNN) y de juego (CNN + LSTM, comparada con GRU y sin memoria) entrenados; falso rechazo por género en test; parámetros, tamaño y latencia en CPU de cada modelo (§3) | Latencia de la cadena completa hablando (demo); escribir sesgo y eficiencia en el documento (12.1 y 12.2) |
| **AG-C1** | 5 | Evaluar el impacto social, legal y ético, proponer medidas de mitigación y justificar la alineación con el desarrollo sostenible y la equidad en contextos locales y globales | Motivación de accesibilidad (§1); licencias CC BY 4.0 citadas; grabaciones con consentimiento y código anónimo, sin publicar | Sección de impacto, legal y ODS (12.3) |
| **AG-C11** | 5 | Usar PyTorch para construir, entrenar y validar; evaluar limitaciones y rendimiento; ajustar hiperparámetros; experimentación reproducible | `Dataset` de PyTorch, semilla 42, cuadernos públicos en Kaggle con su Output, código y resultados en GitHub, hojas de datos; elección en validación (voz: desde cero, FE o FT y el umbral τ; juego: GRU con dos tasas, LSTM o sin memoria, y umbral por botón); curvas (`V6_curvas_ordenes.png`, `J5_curvas.png`) y métricas en test | Sección de limitaciones con números en el documento (§5.5) |

### 12.1 Sesgo y equidad (CE3_CD1)

- **Voz por género.** Conteo previo de las listas oficiales del MSWC en español (confirmado en el cuaderno del Dataset C, Parte 2): «alto» 91 clips de mujeres frente a 219 de hombres; «derecha» 38 frente a 87; «arriba» 37 frente a 120; «espera» 19 frente a 70; «sigue» 106 frente a 222. En todo el español del MSWC, 52 % de los clips son de hombres y 23 % de mujeres (el resto sin dato).
  - Medir: tasa de falso rechazo y falsas alarmas **por género** en test.
  - Mitigar y medir de nuevo: equilibrar por género en el entrenamiento (sobremuestreo o pesos por género).
  - El MSWC no trae acento; se dice como limitación (la demo es con voces peruanas).
- **Juego.** Un solo jugador grabó todo smbdataset; el modelo imita su estilo. Se dice como limitación; la partición por nivel mide al menos si generaliza a niveles nuevos.

### 12.2 Uso eficiente de recursos (CE3_CD1)

Medir y reportar para cada modelo: número de parámetros, tamaño en disco, tiempo de entrenamiento y hardware, y **latencia en CPU** de la cadena completa (meta de §5.5: ≤ 300 ms). Justificar por qué no se usa un modelo más grande (por ejemplo Whisper, §5.2).

### 12.3 Impacto, legal y desarrollo sostenible (AG-C1)

Puntos que el documento tiene que cubrir (lo escribe el grupo):

- **Social:** a quién ayuda (movilidad reducida en las manos) y a quién podría fallarle (voces o acentos poco representados, ver 12.1).
- **Legal:**
  - Licencias: smbdataset y MSWC son CC BY 4.0; MUSAN tiene licencias Creative Commons o de dominio público según cada archivo. Todos se citan.
  - El **ROM de Super Mario Bros** tiene derechos de autor: no se sube al repositorio ni a Kaggle; hay que decir cómo se obtiene legalmente para la demo.
  - Las **grabaciones de voz** son datos personales (Ley 29733 de Protección de Datos Personales, Perú): consentimiento por escrito y no se publican.
- **Ético:** riesgos (que el sistema actúe solo, que ignore órdenes, dependencia) y una medida de mitigación para cada uno (umbral fijado en validación, orden «alto» siempre disponible, etc.).
- **Desarrollo sostenible y equidad:** ODS con los que se alinea (por ejemplo, ODS 10, reducción de las desigualdades, por la accesibilidad), en el contexto local (Perú) y global.
