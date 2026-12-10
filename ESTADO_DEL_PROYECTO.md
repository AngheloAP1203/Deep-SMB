# Estado del proyecto · Grupo 9

**Control por voz en español de un emulador NES** · Deep Learning, UPAO 2026-20
Actualizado el 9 de diciembre de 2026.

Este archivo es el resumen para el grupo: la idea, el plan que teníamos, lo que ya salió y lo que
falta. El detalle (rúbrica punto por punto, decisiones, preguntas del profesor) está en
`Plan_y_avance.md`, y la lista de lo hecho y lo que falta en `CHECKLIST.md`. Todos los números
de aquí salen de cuadernos ya ejecutados; los archivos que dejaron las corridas de Kaggle están en
`resultados/` y `modelos/`.

## La idea

Una persona que no puede usar bien las manos dice una orden en español («derecha», «arriba»,
«alto») y Mario la hace en un emulador de NES. Para eso hay dos modelos:

- **Modelo de voz:** escucha 1 segundo de audio y dice qué orden fue, o que no fue ninguna.
- **Modelo de juego:** aprende de partidas grabadas qué botones se pulsan en cada momento.

## El plan original y cómo va

| # | Paso | Cuaderno | Estado |
|---|---|---|---|
| 1 | Dataset A: partidas de Mario (smbdataset) | `Paso1_Dataset_A.ipynb` | hecho |
| 2 | Dataset C: órdenes de voz (MSWC español + ruido MUSAN) | `Paso2_Dataset_C_voz.ipynb` | hecho |
| 3 | Modelo de voz: pre-entrenar con 100 palabras y ajustar a las órdenes | `Paso3_Modelo_voz.ipynb` | hecho |
| 3b | Probar el modelo de voz con una voz del grupo | `Paso3b_Voz_propia.ipynb` | hecho |
| 3c | Probar con 5 personas del grupo y ajuste fino LOSO | `Paso3c_Voces_grupo.ipynb` | hecho |
| 3d | Entrenar el modelo de voz con las 5 personas | `Paso3d_Modelo_voz_grupo.ipynb` | hecho |
| 3e | Comprobar que ese modelo no empeora con el MSWC | `Paso3e_Control_MSWC.ipynb` | hecho: la versión final usa el modelo del Paso 3 |
| 3f | Orden nueva «fuego» | `Paso3f_Orden_fuego.ipynb` | hecho: la usa la versión final |
| 3g | «fuego» con las voces del grupo | `Paso3g_Fuego_voces_grupo.ipynb` | hecho |
| 4 | Modelo de juego: CNN + memoria (GRU o LSTM) | `Paso4_Modelo_juego.ipynb` | hecho |
| 5 | Modelo de intención: adelantar «arriba» mirando el juego | `Paso5_Modelo_intencion.ipynb` | hecho: la usa la versión final |
| 6 | Salto inteligente: la red elige cuánto saltar | `Paso6_Salto_inteligente.ipynb` | hecho: se prende en el menú |
| 7 | Asistencia: salta o frena si Mario está por morir | `Paso7_Asistencia_compartida.ipynb` | hecho: la usa la versión final |
| 8 | Datos de 30 niveles para mejorar salto y peligro | `Paso8a` a `Paso8c` | hecho: el salto nuevo quedó en la versión final; la red de peligro no cambió |
| 9 | Red de peligro con todos los niveles | `Paso9_Peligro_horizonte.ipynb`, `Paso9b` | hecho: salva menos que la del Paso 7, la versión final no cambia |
| 10 | Red de peligro con más partidas | `Paso10_Peligro_mas_partidas.ipynb`, `Paso10b` | hecho: empata con la del Paso 7 y actúa menos, pero no cumple la regla; la versión final no cambia |
| — | Versión final: micrófono → modelo de voz → botones → emulador | `juego/mario_voz.py` | hecha y probada hablando al micrófono |
| — | Documento final (incluye impacto social, legal, ético y ODS) | `IMPACTO_ETICA_Y_LIMITACIONES.md` | borrador escrito; falta que el grupo lo revise y lo pase al documento |
| — | Ensayo de la exposición | — | falta |

Cambios respecto del plan original:

- Quedaron **7 órdenes**, no 8: alto, derecha, izquierda, arriba (saltar), espera (pausa), sigue y, desde el Paso 3f, fuego.
  Se eligió la palabra con más clips en el MSWC para cada acción.
- Al principio no íbamos a grabar voces. Al final sí grabamos 5 personas, porque el modelo
  perdía muchas órdenes con el micrófono de la laptop.
- El Dataset B (duración del salto) se reemplazó por el salto inteligente del Paso 6.
- El modelo 1-A (autoencoder + k-means) se recortó.

## Resultados hasta hoy

### Datos

- **Dataset A:** 737,134 fotogramas → 184,176 pasos a 15 Hz. Partición por nivel (21 niveles en
  train, 5 en val, 6 en test), para que el test sea con niveles que el modelo no vio.
- **Dataset C:** 45,006 clips. Ningún hablante está en dos particiones. Las mujeres son minoría
  en el MSWC (23 % de los clips frente a 52 % de hombres), así que se equilibró por género.

### Modelo de voz (CNN, 583,336 parámetros, 2.33 MB)

| Prueba | F1 macro | Falsas alarmas | Falso rechazo |
|---|---|---|---|
| Test del MSWC, sin ruido | 0.927 | 0.040 | 0.056 |
| Test del MSWC, ruido a 0 dB | 0.895 | — | — |
| Una voz del grupo, micrófono de la laptop (3b) | 0.800 | 0.033 | 0.260 |
| 5 personas del grupo, modelo del Paso 3 (3c) | 0.753 | 0.050 | 0.305 |
| 5 personas del grupo, con ajuste fino LOSO (3c) | 0.859 | 0.050 | 0.165 |
| Test del MSWC, modelo ajustado con las 5 personas (3e) | 0.918 | 0.057 | 0.043 |

- Fine-tuning (0.906 en val) le ganó a feature extraction (0.805) y quedó casi igual que entrenar
  desde cero (0.904). En test con ruido es donde se nota: a 0 dB, FT 0.895 y desde cero 0.645.
- Con voces reales el problema es que **no reconoce** la orden (falso rechazo), casi nunca que
  confunda una orden con otra.
- LOSO: se ajusta con 4 personas y se prueba con la quinta, que el modelo no oyó. El falso
  rechazo bajó en las 5 personas, también en la única mujer, aunque solo se ajustó con hombres.
  Con una sola mujer no se puede concluir nada sobre sesgo por género.
- Paso 3e: el modelo ajustado con las 5 personas pierde menos órdenes, pero en el MSWC dispara más
  órdenes que nadie dijo (falsas alarmas en validación 0.028, límite 0.02; con ruido a 0 dB, 0.071
  contra 0.028). Por la regla fijada antes de ver los resultados, **la versión final usa el modelo del Paso 3**.
  Ajustar con pocas personas mejora para ellas y empeora para el resto; eso va en el informe.
- Latencia del modelo: 5.6 ms por clip en la laptop.
- Orden «fuego» (3f): en test del MSWC reconoce 17 de 18, con F1 0.953 en las clases de antes. Con cuatro
  personas del grupo (3g) acierta 57 % con τ = 0.9 y 73 % con τ = 0.8, que es el que usa la versión final. Ajustarlo con
  las voces del grupo empeoró y se descartó.

### Modelo de juego (CNN + LSTM, 1,073,576 parámetros)

- En test (niveles nuevos), F1 macro 0.575. «Repetir el último botón» da 0.880: **la red no le
  gana a esa línea base**. Lo decimos nosotros en la exposición antes de que lo pregunte el profesor.
- Si se parte por episodio en vez de por nivel, la AP en validación sube 0.144: el modelo memoriza
  el decorado. Por eso se partió por nivel.

### Ayudas en el juego

| Red | Qué hace | Resultado con partidas no vistas |
|---|---|---|
| Intención (MLP, Paso 5) | Estima si el jugador está por decir «arriba» | ROC-AUC 0.881; «arriba» llega unos 92 ms antes |
| Salto (CNN, Pasos 6 y 8) | Elige cuánto saltar y avanzar | Al decir «arriba», Mario sobrevive 84.5 % frente a 82.6 % del salto fijo: diferencia no concluyente |
| Peligro (CNN, Paso 7) | Salta o frena si Mario está por morir | ROC-AUC 0.967; evita 24 de 39 muertes repetidas en el emulador, sin contar muchas caídas a huecos que el registro no anotaba (con ellas, en el Paso 9, 58 de 113 con asistencia alta); actúa unas 9 veces por minuto |

Las tres aprendieron de partidas de una sola persona, casi todas en 1-1. En el Paso 8 se probó con datos de 30
niveles y no mejoró en nuestras partidas. En el Paso 9 se midió también en niveles no vistos: la mejor red nueva
salva 15.5 % de las muertes y la actual 13.3 %, y en nuestras partidas la actual es mejor (51.6 % contra 45.1 %). En el Paso 10, con tres partidas más y la etiqueta del Paso 7, la mejor
red empata con la actual: 43.9 % contra 42.3 % de 142 muertes nuestras y 15.0 % contra 13.3 % en niveles no vistos.

**Latencia jugando**, del fin de la ventana de audio al botón: mediana 28 ms, percentil 95 de 41 ms y máximo 89 ms en 744 órdenes de 11 partidas.

## Lo que falta

1. **Documento final:** el borrador de impacto, ODS, limitaciones y por qué no Whisper está en
   `IMPACTO_ETICA_Y_LIMITACIONES.md`; falta que el grupo lo revise y lo pase al documento. Qué cubre cada
   criterio de evaluación: `CUMPLIMIENTO_CRITERIOS.md`.
2. **Ensayo** y reparto de quién explica cada parte.
3. Opcional: más voces de mujeres.

Falta confirmar la **fecha de entrega**.

## Privacidad

Las grabaciones de voz son datos personales (Ley 29733). No están en GitHub ni en ningún dataset
público. El modelo ajustado con ellas tampoco se publica: está solo en un dataset privado de
Kaggle. Los cuadernos solo muestran números por persona con código anónimo.
