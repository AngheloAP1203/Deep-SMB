# Checklist del proyecto · Grupo 9

Actualizado el 8 de diciembre de 2026. Se marca **[x]** solo lo que tiene un cuaderno ejecutado o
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
- [x] Sesgo por género medido en test (voz) y por persona (voces del grupo)
- [x] Parámetros, tamaño y latencia del modelo en CPU (voz y juego)

## Revisión de lo publicado

- [x] Los 8 cuadernos de GitHub son iguales a los de Kaggle (texto, código y salidas)
- [x] Cada lectura escrita en los cuadernos coincide con la salida de su celda
- [x] README, `ESTADO_DEL_PROYECTO.md` y `Plan_y_avance.md` con los números de las corridas
- [x] Archivos que generan las corridas guardados en GitHub (`resultados/`, `modelos/`, `figuras/`, `capturas/`)
- [x] Nada privado en el repositorio: ni grabaciones, ni el modelo ajustado con voces, ni la ROM

## Demo

- [x] Programa: micrófono → modelo de voz → botones → nes-py (`demo/demo_voz.py`, `demo/JUGAR.bat`)
- [x] Probado con la ROM pasándole grabaciones
- [ ] Probarlo hablando al micrófono
- [ ] Medir la latencia de toda la cadena hablando (meta: 300 ms o menos) con el CSV de `demo/registros/`

## Documento final y exposición

- [x] Planteamiento: por qué Deep Learning y por qué no un modelo grande como Whisper (`IMPACTO_ETICA_Y_LIMITACIONES.md` §1)
- [x] Impacto social, legal (licencias, ROM, Ley 29733) y ético, con una mitigación por riesgo (§4)
- [x] Alineación con los ODS (10, 9 y 3), en Perú y en general (§5)
- [x] Limitaciones con números (§6) y reproducibilidad (§7, `requirements.txt`)
- [ ] Que el grupo revise `IMPACTO_ETICA_Y_LIMITACIONES.md` y lo pase al documento final
- [x] Cumplimiento de los 4 criterios de evaluación revisado (`CUMPLIMIENTO_CRITERIOS.md`)
- [ ] Reparto: quién explica cada parte
- [ ] Ensayo con las preguntas de la §8 de `Plan_y_avance.md`
- [ ] Confirmar la fecha de entrega

## Opcional

- [ ] Dataset B y cabeza de salto
- [ ] Más voces de mujeres
