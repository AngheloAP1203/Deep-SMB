# Cuadernos

Todos están subidos ya ejecutados: se leen las tablas y figuras sin volver a correrlos. Para correrlos, ver
[`COMO_CORRER.md`](../documentos/COMO_CORRER.md).

## 1. Datos

| Cuaderno | Qué hace |
|---|---|
| [`Paso1_Dataset_A.ipynb`](1_datos/Paso1_Dataset_A.ipynb) | Construcción del Dataset A (secuencias de juego) a partir de smbdataset |
| [`Paso2_Dataset_C_voz.ipynb`](1_datos/Paso2_Dataset_C_voz.ipynb) | Construcción del Dataset C (órdenes de voz) a partir del MSWC español y del ruido de MUSAN |

## 2. Modelo de voz

| Cuaderno | Qué hace |
|---|---|
| [`Paso3_Modelo_voz.ipynb`](2_modelo_voz/Paso3_Modelo_voz.ipynb) | Modelo de voz: pre-entrenamiento con 100 palabras del MSWC y comparación de desde cero, feature extraction y fine-tuning en las órdenes |
| [`Paso3b_Voz_propia.ipynb`](2_modelo_voz/Paso3b_Voz_propia.ipynb) | Prueba del modelo de voz con grabaciones propias hechas con el micrófono de la laptop (se ejecuta en local; las grabaciones no se publican) |
| [`Paso3c_Voces_grupo.ipynb`](2_modelo_voz/Paso3c_Voces_grupo.ipynb) | El modelo de voz con cinco personas del grupo (por persona y por género) y ajuste fino *leave-one-speaker-out* (se ejecuta en local; las grabaciones no se publican) |
| [`Paso3d_Modelo_voz_grupo.ipynb`](2_modelo_voz/Paso3d_Modelo_voz_grupo.ipynb) | El modelo de voz ajustado con las cinco personas del grupo (se ejecuta en local; el modelo resultante no se publica porque se entrenó con voces) |
| [`Paso3e_Control_MSWC.ipynb`](2_modelo_voz/Paso3e_Control_MSWC.ipynb) | Compara en el MSWC el modelo del Paso 3 con el del Paso 3d y decide cuál usa la versión final: el del Paso 3, porque el ajustado da más falsas alarmas (se ejecuta en Kaggle) |
| [`Paso3f_Orden_fuego.ipynb`](2_modelo_voz/Paso3f_Orden_fuego.ipynb) | Una orden nueva, «fuego», para lanzar bolas de fuego: transferencia de aprendizaje con 160 clips del MSWC y palabras parecidas como contraejemplo, en tres formas (feature extraction y dos fine-tuning) y con tres semillas. Gana el fine-tuning desde el pre-entrenamiento: en test reconoce 17 de 18 «fuego» sin empeorar las otras órdenes (se ejecuta en Kaggle con GPU, 10 minutos) |
| [`Paso3g_Fuego_voces_grupo.ipynb`](2_modelo_voz/Paso3g_Fuego_voces_grupo.ipynb) | «fuego» con cuatro personas del grupo: por qué fallaba en la versión final y dos arreglos. Bajar el umbral de 0.9 a 0.8 sube los aciertos de 57 % a 73 %; el fine-tuning con las voces del grupo, medido *leave-one-speaker-out*, empeora y se descarta (se ejecuta en local; las grabaciones no se publican) |

## 3. Modelo de juego

| Cuaderno | Qué hace |
|---|---|
| [`Paso4_Modelo_juego.ipynb`](3_modelo_juego/Paso4_Modelo_juego.ipynb) | Modelo de juego: CNN + memoria (GRU, LSTM o ninguna; en validación ganó la LSTM) que predice los botones del paso siguiente, comparado con «repetir el último botón» |

## 4. Redes de ayuda

| Cuaderno | Qué hace |
|---|---|
| [`Paso5_Modelo_intencion.ipynb`](4_redes_de_ayuda/Paso5_Modelo_intencion.ipynb) | Modelo de intención: una MLP que, mirando el juego (enemigos, huecos, muros), estima si el jugador va a decir «arriba» en 0.5 s, entrenada con nuestras partidas de la versión final. Su fusión con el modelo de voz hace que «arriba» llegue unos 90 ms antes (se ejecuta en local: necesita la ROM, los registros de la versión final y las voces del grupo) |
| [`Paso6_Salto_inteligente.ipynb`](4_redes_de_ayuda/Paso6_Salto_inteligente.ipynb) | Salto inteligente: una CNN mira el nivel alrededor de Mario y elige cuánto saltar y avanzar cuando el jugador dice «arriba». Las etiquetas salen de probar 20 saltos en el emulador desde momentos de nuestras partidas. Con partidas no vistas, Mario sigue vivo en el 81.3 % frente al 72.0 % del salto fijo; donde el jugador de verdad dijo «arriba», 83.4 % frente a 81.5 %. En la versión final viene apagado (se ejecuta en local; el dataset generado está en `resultados/paso6/` y con él se puede volver a entrenar sin la ROM) |
| [`Paso7_Asistencia_compartida.ipynb`](4_redes_de_ayuda/Paso7_Asistencia_compartida.ipynb) | Asistencia compartida: una CNN de peligro estima, para 4 maneras de seguir, si Mario sigue vivo en 1.2 s, y la versión final salta o frena sola en el último momento seguro. Predice el peligro con ROC-AUC 0.967 (regla a mano 0.755). Repitiendo en el emulador las 39 muertes de nuestras partidas, Mario pasa vivo 24 (el registro no anotaba todas las caídas a un hueco; el Paso 9 repite la prueba con 113 muertes, huecos incluidos); a cambio, actúa unas 9 veces por minuto (se ejecuta en local; el dataset generado está en `resultados/paso7/`) |
| [`Paso8a_Datos_niveles.ipynb`](4_redes_de_ayuda/Paso8a_Datos_niveles.ipynb) | Datos de todo el juego: un explorador automático recorre 30 de los 32 niveles en el emulador moviéndose como se juega por voz y prueba, en 4682 estados, los 20 saltos y las 4 reacciones de peligro. También agrega la partida del 9 de diciembre a los datos reales. Encontró la bandera en 8 niveles (se ejecuta en local, 68 minutos; necesita la ROM) |
| [`Paso8b2_Regularizacion_Kaggle.ipynb`](4_redes_de_ayuda/Paso8b2_Regularizacion_Kaggle.ipynb) | Experimento 2 (Kaggle, CPU): batch normalization, dropout, parada temprana y entrenamiento conjunto. La red solo generada sube a ROC-AUC 0.713 en partidas reales y 0.784 en niveles nuevos, pero la red de peligro del Paso 7 sigue siendo la mejor (0.962). Las curvas revelaron etiquetas de avance corruptas en los castillos con laberinto |
| [`Paso8b3_Salto_limpio_Kaggle.ipynb`](4_redes_de_ayuda/Paso8b3_Salto_limpio_Kaggle.ipynb) | Experimento 3 (Kaggle, CPU): el salto con esas 636 etiquetas fuera de la pérdida (pérdida enmascarada). Con datos limpios se ve sobreajuste desde la época 3-4. Al decir «arriba», la mejor red sobrevive 84.5 % frente a 82.6 % de la versión final, una diferencia dentro de la variación entre partidas |
| [`Paso8b_Preentrenamiento_Kaggle.ipynb`](4_redes_de_ayuda/Paso8b_Preentrenamiento_Kaggle.ipynb) | Experimento 1 (Kaggle, GPU): preentrenar con los niveles generados y ajustar con partidas reales (feature extraction y fine-tuning). Particiones por nivel y por partida, sin fuga. No mejora: la red sobreajusta a los niveles que ve y, sola, tiene ROC-AUC 0.429 en nuestras partidas |
| [`Paso8c_Prueba_emulador.ipynb`](4_redes_de_ayuda/Paso8c_Prueba_emulador.ipynb) | Las 41 muertes reales repetidas en el emulador con cada red de peligro (la del Paso 7 salva 25 y 24) y la escalera del final de 1-1: la red de salto sube a la torre (82 px) donde el salto vertical de la versión final no avanza (se ejecuta en local) |
| [`Paso9_Peligro_horizonte.ipynb`](4_redes_de_ayuda/Paso9_Peligro_horizonte.ipynb) | ¿Sirve entrenar la red de peligro con todos los niveles? Compara cuatro redes en 113 muertes de nuestras partidas y 196 de niveles no vistos, repetidas en el emulador. Las nuevas predicen mejor el peligro pero salvan menos (la mejor, 45.1 % contra 51.6 % de la del Paso 7), así que la versión final no cambia (se ejecuta en local; necesita la ROM y los pesos que deja `Paso9b` en Kaggle) |
| [`Paso9b_Entrenamiento_Kaggle.ipynb`](4_redes_de_ayuda/Paso9b_Entrenamiento_Kaggle.ipynb) | Entrena la red de peligro con nuestras partidas y con 30 niveles del juego: 154 redes para probar siempre con partidas o niveles no vistos, en 17 minutos de GPU. Con los niveles, el ROC-AUC de «seguir» sube de 0.703 a 0.823 en niveles no vistos y de 0.932 a 0.975 en nuestras partidas (se ejecuta en Kaggle) |
| [`Paso10_Peligro_mas_partidas.ipynb`](4_redes_de_ayuda/Paso10_Peligro_mas_partidas.ipynb) | Vuelve a la etiqueta del Paso 7 y prueba por separado más partidas, los niveles del juego y más regularización, en 142 muertes nuestras y 196 de niveles no vistos. La mejor red (F) empata con la de la versión final (43.9 % contra 42.3 % y 15.0 % contra 13.3 %, asistencia alta) y actúa menos de la mitad de veces, pero no cumple la regla fijada antes, así que la versión final no cambia (se ejecuta en local; necesita la ROM y los pesos de `Paso10b`) |
| [`Paso10b_Entrenamiento_Kaggle.ipynb`](4_redes_de_ayuda/Paso10b_Entrenamiento_Kaggle.ipynb) | Entrena las 181 redes del Paso 10 en Kaggle con GPU, en unos 24 minutos. En niveles no vistos, el ROC-AUC de «seguir» sube de 0.703 a 0.804 con los niveles del juego (se ejecuta en Kaggle) |
