# Checklist del proyecto · Grupo 9

Actualizado el 9 de diciembre de 2026. Se marca **[x]** solo lo que tiene un cuaderno ejecutado o
un archivo que lo respalde. Los números están en `ESTADO_DEL_PROYECTO.md` y el detalle en
`Plan_y_avance.md`.

## Datos

- [x] Dataset A (partidas de Mario): `Paso1_Dataset_A.ipynb`, ejecutado en Kaggle; Output publicado como `smb-dataset-a-grupo9`; tablas en `resultados/dataset_A/`
- [x] Paso 0 (filtros) corregido con medidas absolutas, dentro del Dataset A
- [x] Dataset C (órdenes de voz, MSWC + MUSAN): `Paso2_Dataset_C_voz.ipynb`, ejecutado en Kaggle; Output publicado como `smb-dataset-c-grupo9`; tablas en `resultados/dataset_C/`
- [x] Grabaciones de 5 personas del grupo con consentimiento y código anónimo (no se publican)
- [ ] Dataset B (duración del salto): solo si hay tiempo

## Modelos

- [x] Modelo de voz: pre-entrenamiento con 100 palabras, FE y FT, comparado con desde cero (`Paso3_Modelo_voz.ipynb`, Kaggle; modelo en `modelos/voz/`)
- [x] Prueba con una voz del grupo (`Paso3b_Voz_propia.ipynb`, laptop)
- [x] Prueba con 5 voces y ajuste fino LOSO (`Paso3c_Voces_grupo.ipynb`, laptop)
- [x] Modelo ajustado con las 5 voces (`Paso3d_Modelo_voz_grupo.ipynb`, laptop; privado)
- [x] Control en el MSWC: la demo usa el modelo del Paso 3 (`Paso3e_Control_MSWC.ipynb`, Kaggle; `resultados/paso3e/`)
- [x] Modelo de juego: CNN + LSTM, comparado con GRU, sin memoria y «repetir el último botón» (`Paso4_Modelo_juego.ipynb`, Kaggle; modelo en `modelos/juego/`)
- [x] Orden nueva «fuego» (`Paso3f_Orden_fuego.ipynb`, Kaggle; modelo en `modelos/voz/modelo_voz_fuego.pt`)
- [x] «fuego» con cuatro personas del grupo (`Paso3g_Fuego_voces_grupo.ipynb`, laptop): τ baja a 0.8 y el ajuste con voces se descarta
- [x] Modelo de intención (`Paso5_Modelo_intencion.ipynb`), salto inteligente (`Paso6_Salto_inteligente.ipynb`) y asistencia (`Paso7_Asistencia_compartida.ipynb`), laptop
- [x] Datos de 30 niveles y tres experimentos para aprovecharlos (`Paso8a` a `Paso8c`, laptop y Kaggle)
- [x] Red de peligro con todos los niveles (`Paso9_Peligro_horizonte.ipynb` y `Paso9b`, laptop y Kaggle): no mejora y la demo se queda con la del Paso 7
- [x] Red de peligro con más partidas (`Paso10_Peligro_mas_partidas.ipynb` y `Paso10b`, laptop y Kaggle): empata con la del Paso 7, no cumple la regla y la demo no cambia
- [x] Sesgo por género medido en test (voz) y por persona (voces del grupo)
- [x] Parámetros, tamaño y latencia del modelo en CPU (voz y juego)

## Revisión de lo publicado

- [x] Los 8 primeros cuadernos de GitHub son iguales a los de Kaggle (texto, código y salidas)
- [x] Cada lectura escrita en los cuadernos coincide con la salida de su celda
- [x] README, `ESTADO_DEL_PROYECTO.md` y `Plan_y_avance.md` con los números de las corridas
- [x] Archivos que generan las corridas guardados en GitHub (`resultados/`, `modelos/`, `figuras/`, `capturas/`)
- [x] Nada privado en el repositorio: ni grabaciones, ni el modelo ajustado con voces, ni la ROM

## Demo

- [x] Programa: micrófono → modelo de voz → botones → nes-py (`juego/mario_voz.py`, `juego/JUGAR.bat`)
- [x] Probado con la ROM pasándole grabaciones
- [x] Probado hablando al micrófono, con asistencia, salto inteligente y «fuego»
- [x] Latencia jugando, del fin de la ventana de audio al botón: mediana 28 ms, percentil 95 de 41 ms y máximo 89 ms en 744 órdenes de 11 partidas (meta: 300 ms)

## Documento final y exposición

- [x] Planteamiento: por qué Deep Learning y por qué no un modelo grande como Whisper (`IMPACTO_ETICA_Y_LIMITACIONES.md` §1)
- [x] Impacto social, legal (licencias, ROM, Ley 29733) y ético, con una mitigación por riesgo (§4)
- [x] Alineación con los ODS (10, 9 y 3), en Perú y en general (§5)
- [x] Limitaciones con números (§6) y reproducibilidad (§7, `requirements.txt`)
- [x] Pasar `IMPACTO_ETICA_Y_LIMITACIONES.md` al documento final (`informe/Informe_Final_Grupo9.docx`, APA 7)
- [ ] Que el grupo revise el informe y lo ajuste a su redacción
- [x] Cumplimiento de los criterios de evaluación revisado (`CUMPLIMIENTO_CRITERIOS.md`)
- [ ] Reparto: quién explica cada parte
- [ ] Ensayo con las preguntas de la §8 de `Plan_y_avance.md`
- [ ] Confirmar la fecha de entrega

## Opcional

- [ ] Dataset B y cabeza de salto
- [ ] Más voces de mujeres
