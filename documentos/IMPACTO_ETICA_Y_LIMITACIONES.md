# Impacto, ética, eficiencia y limitaciones · Grupo 9

**Control por voz en español de un emulador NES** · Deep Learning, UPAO 2026-20
Redactado el 8 de diciembre de 2026 y actualizado el 9. Es el texto para el documento final (criterios 2, 3 y 4 de la
rúbrica). Todos los números salen de los cuadernos ejecutados y de `modelos/*/resultados.json`,
`resultados/` y `ESTADO_DEL_PROYECTO.md`; al lado de cada uno está de dónde sale.

---

## 1. Planteamiento: por qué Deep Learning y por qué no un modelo grande

**A quién ayuda.** A personas que no pueden usar bien las manos (lesión medular, ELA, artritis
severa, amputaciones, temblor) y que por eso no pueden sostener un control de videojuego. Jugar es
ocio, pero también es participación: la Convención de la ONU sobre los Derechos de las Personas con
Discapacidad reconoce en su artículo 30 el derecho a participar en la recreación y el juego en
igualdad de condiciones.

**Por qué Deep Learning.** La misma palabra suena distinta según la persona, el micrófono, la
distancia y el ruido. Una regla fija (umbral de energía, plantilla de una sola voz) no aguanta esa
variación. Una CNN sobre el espectrograma log-Mel aprende de miles de hablantes del MSWC qué tiene en
común «derecha» dicha por cualquiera. Lo medimos: la misma CNN entrenada desde cero cae a F1 0.645 con
ruido a 0 dB, y con pre-entrenamiento + fine-tuning se queda en 0.895 (`Paso3_Modelo_voz.ipynb`).

**Por qué no Whisper u otro reconocedor general.**

| | Nuestro modelo de voz | Whisper *tiny* (el más chico) |
|---|---|---|
| Parámetros | 583,336 | unos 39 millones (≈ 67 veces más) |
| Tamaño | 2.33 MB | unos 150 MB |
| Tarea | Clasificar 1 s de audio entre 7 órdenes + «desconocido» + «silencio» | Transcribir texto libre |
| Latencia del modelo en CPU | 5.6 ms en la laptop, 7.1 ms en Kaggle (1 hilo) | cientos de ms por segundo de audio |
| Internet | No | No (local), pero pesado para laptops modestas |

Para 7 palabras fijas, transcribir texto es resolver un problema más difícil del que tenemos, y
además agrega un paso (pasar el texto a orden) que puede fallar con palabras parecidas. Un modelo
chico, sin Internet y en CPU es también una decisión de equidad (§5): corre en la laptop que la persona
ya tiene.

---

## 2. Sesgo y equidad (criterio 2)

### 2.1 Voz por género

El MSWC en español tiene 52 % de clips de hombres y 23 % de mujeres (el resto sin dato). En las
órdenes elegidas hay todavía menos mujeres: «espera» 19 clips de mujeres frente a 70 de hombres,
«derecha» 38 frente a 87 (`resultados/dataset_C/ordenes_por_genero.csv`).

| Medida que tomamos | Resultado |
|---|---|
| Partición por hablante, equilibrando cada orden y cada género | Ningún hablante en dos particiones (`assert` en `Paso2_Dataset_C_voz.ipynb`) |
| Peso de muestreo que iguala mujeres y hombres dentro de cada orden (solo en train) | Aplicado en el Dataset C, versión 4 |
| Falso rechazo por género en test (modelo final, FT) | Mujeres 0.081 (37 clips), hombres 0.033 (90 clips) |
| El mismo modelo sin el equilibrio por género | Mujeres 0.027, hombres 0.033 |
| Voces del grupo, modelo del Paso 3 (`Paso3c`) | La única mujer 0.320, hombres 0.302 (entre 0.260 y 0.360) |

**Lectura honesta.** En test hay solo 37 clips de mujeres: 0.081 son 3 órdenes perdidas y 0.027 es 1.
Con esa cantidad, la diferencia entre con y sin equilibrio está dentro del ruido y **no podemos afirmar
ni que el modelo sea justo ni que tenga sesgo**. Tampoco con una sola mujer en el grupo. Lo que sí
decimos: el sistema se evaluó por grupo, la diferencia se reporta y la causa de fondo (pocas mujeres
en el MSWC) es un problema de los datos que no se arregla con pesos.

**Mitigación propuesta:** grabar más mujeres con el mismo protocolo de consentimiento
(`herramientas/COMO_GRABAR.md`) y repetir la tabla por género; no ampliar el uso del sistema hasta
tener al menos unas decenas de clips por orden y por género en la prueba.

### 2.2 Acento y voces reales

El MSWC no trae el país ni el acento del hablante. Con voces peruanas y el micrófono de la laptop,
el modelo **pierde** más órdenes que en el MSWC (falso rechazo 0.305 con 5 personas frente a 0.056 en
el test del MSWC), aunque casi nunca confunde una orden con otra. El ajuste fino con 4 personas y
prueba con la quinta (LOSO) bajó el falso rechazo a 0.165 en las 5, incluida la mujer, que no estuvo
en el ajuste.

Pero el Paso 3e mostró el costo: el modelo ajustado con nuestras 5 voces da más falsas alarmas con
otras voces (en test 0.040 → 0.057; con ruido a 0 dB 0.038 → 0.095). **Mejorar para unos empeoró para
el resto.** Por la regla fijada antes de ver los resultados, la demo se quedó con el modelo general.

Con «fuego» pasó lo mismo (Paso 3g): ajustar con las voces del grupo y probar con la persona que quedó fuera bajó
los aciertos de 0.735 a 0.459 y subió las falsas alarmas de 0.133 a 0.275. También se descartó.

### 2.3 Juego

Todo el smbdataset lo jugó **una sola persona**: el modelo de juego imita su estilo. La partición por
nivel mide al menos si generaliza a niveles nuevos (y no lo hace bien, §6). El modelo de juego no
controla a Mario en la demo; quien decide es la persona con su voz.

Las redes que ayudan en la demo (intención, salto y peligro) aprendieron de partidas de **una sola persona del
grupo**, casi todas en el nivel 1-1. No sabemos si ayudan igual a quien juegue de otra manera.

---

## 3. Uso eficiente de recursos (criterio 2)

| | Modelo de voz (CNN) | Modelo de juego (CNN + LSTM) |
|---|---|---|
| Parámetros | 583,336 | 1,073,576 |
| Tamaño en disco | 2.33 MB | 4.29 MB |
| Entrenamiento | 484.1 s en GPU T4 de Kaggle, cuaderno completo (pre-entrenamiento 251 s) | 1,129.3 s en GPU T4, cuaderno completo |
| Latencia en CPU, 1 hilo | 7.1 ms por clip (Kaggle) · 5.6 ms (laptop) | 3.8 ms por ventana de 16 pasos · 1.3 ms paso a paso |
| Hardware para usarlo | Laptop sin GPU | Laptop sin GPU |

- **Energía de entrenamiento.** Según el tiempo que Kaggle guardó en cada cuaderno, los seis que usaron la GPU T4
  (Pasos 3, 3f, 4, 8b, 9b y 10b) suman 85.3 minutos. Con el consumo máximo de una T4 (70 W), el entrenamiento
  cuesta como mucho 99.6 Wh. Es una cota superior, no una medición (Parte 23 del cuaderno único). El Paso 3e
  también usó la GPU, pero su archivo no guardó el tiempo.
- **No repetir trabajo.** Los datasets procesados se publicaron como Output en Kaggle
  (`smb-dataset-a-grupo9`, `smb-dataset-c-grupo9`) para que los cuadernos de los modelos no vuelvan a
  procesar 737,134 fotogramas ni a descargar el MSWC.
- **Búsqueda pequeña y justificada.** Se probaron 2 tasas por estrategia en la voz y 4 configuraciones
  en el juego, con early stopping, en lugar de una búsqueda en rejilla grande.
- **Redes chicas para las ayudas.** Intención 1,057 parámetros, salto 106 mil y peligro 104 mil; las tres corren en
  CPU mientras se juega. Los datos de los 30 niveles costaron 68 minutos de laptop, sin GPU.
- **Transferencia.** El fine-tuning reutiliza el cuerpo pre-entrenado con 100 palabras en vez de
  entrenar varios modelos grandes desde cero.

---

## 4. Impacto social, legal y ético (criterio 3)

### 4.1 Social

- **Beneficio:** una persona que no puede usar las manos puede jugar con 7 palabras en español, en su
  laptop, sin Internet y sin comprar hardware.
- **A quién le puede fallar:** a quien hable distinto de lo que el modelo oyó (mujeres, acentos poco
  representados en el MSWC, habla con disartria, que es común en ELA o parálisis cerebral). No probamos
  con personas con dificultades del habla: es la limitación más importante para el público objetivo.
- **Lo que no es:** no es un dispositivo médico ni de asistencia certificado. Es un prototipo
  académico.

### 4.2 Legal

| Tema | Norma | Qué hicimos |
|---|---|---|
| Grabaciones de voz del grupo | Ley 29733, Ley de Protección de Datos Personales (Perú): la voz es un dato personal | Consentimiento aceptado en el programa antes de grabar, guardado en `consentimiento.txt` con fecha y código (`herramientas/COMO_GRABAR.md`); código anónimo por persona; las grabaciones no se publican: están en la computadora del grupo y en un dataset privado de Kaggle, nunca en GitHub (`.gitignore`: `voces/`, `Grupo9_voces_*.zip`), y se borran al terminar el ciclo o cuando la persona lo pida; el modelo ajustado con ellas también es privado |
| Audio de la demo | Ley 29733 | La demo no guarda audio: solo los últimos segundos en memoria. El registro guarda hora, orden, confianza y tiempos |
| ROM de Super Mario Bros | Derecho de autor (en Perú, Decreto Legislativo 822, Ley sobre el Derecho de Autor) | La ROM no se sube a ningún lado (`.gitignore`: `*.nes`). Cada persona usa su propia copia obtenida legalmente (por ejemplo, volcada de un cartucho propio) |
| smbdataset y MSWC | Licencia CC BY 4.0: exige atribución | Citados en el README y en las hojas de datos; nuestros datasets derivados se publican con la misma licencia |
| MUSAN | Creative Commons o dominio público, según cada archivo | Citado; solo se usa como ruido |

### 4.3 Riesgos éticos y cómo los mitigamos

| Riesgo | Cómo se mide | Mitigación |
|---|---|---|
| El sistema actúa solo (falsa alarma): Mario salta o avanza sin que nadie lo pida | Falsas alarmas: 0.040 en test del MSWC, 0.050 con las voces del grupo | Umbral de confianza τ = 0.8 elegido en validación; la orden se ejecuta solo si sale en 2 ventanas seguidas; audio bajo −50 dBFS no pasa por el modelo; se eligió el modelo con menos falsas alarmas (Paso 3e) |
| El sistema ignora la orden (falso rechazo) y frustra justo a quien lo necesita | Falso rechazo 0.056 en MSWC, 0.305 con 5 voces reales | Ajuste fino local con la voz de la persona (LOSO: 0.305 → 0.165), sin publicar sus grabaciones ni el modelo |
| Peor rendimiento para mujeres o acentos poco representados | Tabla por género y por persona (§2) | Reportar por grupo, grabar más mujeres, no presentar el sistema como probado para todos |
| No poder detener el juego | — | «alto» y «espera» (pausa) siempre disponibles; teclas Enter, R y Esc para quien ayude |
| Privacidad de quien habla | — | Todo corre local, sin Internet; no se guarda audio; vocabulario cerrado de 7 palabras: el modelo no transcribe conversaciones |
| Uso indebido de las grabaciones del grupo | — | No se publican; uso solo en este curso; se borran al terminar el ciclo o antes, a pedido de cada persona (texto de consentimiento) |
| La ayuda le quita el control al jugador: la asistencia salta o frena sola | Unas 9 intervenciones por minuto en las partidas repetidas; en 82 de 230 (nivel bajo) Mario murió en los 2 s siguientes | Se gradúa o se apaga desde el menú con la voz; no actúa justo después de una orden; la pantalla avisa cuando intervino |
| Confiar en el modelo de juego como si jugara bien | F1 0.575 frente a 0.880 de «repetir el último botón» | Lo decimos nosotros; el modelo de juego no está en el control de la demo |

---

## 5. Desarrollo sostenible y equidad, local y global (criterio 3)

| ODS | Meta | Cómo se relaciona |
|---|---|---|
| **10 · Reducción de las desigualdades** | 10.2: promover la inclusión social de todas las personas, independientemente de su discapacidad | Acceso al juego para quien no puede usar un control |
| **9 · Industria, innovación e infraestructura** | 9.c / 9.5: acceso a la tecnología y capacidad tecnológica local | Modelo de 2.33 MB que corre en una laptop sin GPU ni Internet; código, cuadernos y datasets derivados públicos para que otros los reutilicen |
| **3 · Salud y bienestar** | 3.4: bienestar y salud mental | Ocio y participación social para personas con movilidad reducida (es una motivación, no lo medimos) |

**Contexto local (Perú).** La Ley 29973, Ley General de la Persona con Discapacidad, pide
accesibilidad en la información, las comunicaciones y la recreación. Las herramientas de accesibilidad
por voz suelen estar primero en inglés y depender de la nube; la nuestra es en español, no necesita
conexión (importante fuera de Lima, donde Internet es caro o inestable) y no requiere comprar hardware
especializado. El costo de usarla es una laptop y un micrófono que la persona ya tenga.

**Contexto global.** La OMS estima que unas 1,300 millones de personas (16 % de la población) viven con
una discapacidad significativa. El enfoque —modelo chico, vocabulario cerrado, pre-entrenado con un
corpus multilingüe abierto (MSWC) y ajustable a la voz de cada persona— se puede llevar a otros idiomas
del MSWC y a otras aplicaciones (navegar un menú, controlar una silla de ruedas en simulación).

**Lo que falta para que sea equitativo de verdad:** más voces de mujeres, de otros acentos peruanos y
de personas con dificultades del habla, evaluadas por grupo (§2).

---

## 6. Limitaciones, con números (criterio 4)

| Limitación | Número | Consecuencia |
|---|---|---|
| El modelo de juego no le gana a la línea base | F1 macro 0.575 frente a 0.880 de «repetir el último botón» (test, niveles nuevos); AUC-ROC 0.676, AP 0.544 | No sirve todavía para jugar solo; la red no aprendió algo más útil que la persistencia del botón |
| El modelo de juego memoriza el decorado | Con partición por episodio, la AP en validación sube de 0.528 a 0.672 (+0.144) | Por eso se partió por nivel; con por episodio habríamos reportado un resultado inflado |
| Un solo jugador en smbdataset | 280 episodios, 1 persona | El modelo imita un único estilo de juego |
| Voces reales vs MSWC | Falso rechazo 0.056 en MSWC, 0.260 con una voz del grupo, 0.305 con 5 | El micrófono y el acento importan más que el modelo |
| Pocas mujeres | 23 % de los clips del MSWC; 37 clips de mujeres en test; 1 mujer en el grupo | No se puede concluir sobre sesgo por género |
| Pocos clips en algunas órdenes | «espera»: 1 clip de mujer en test; 19 en todo el MSWC | La métrica de esa orden por género no es confiable |
| Ajustar con pocas personas empeora para el resto | Falsas alarmas en test 0.040 → 0.057; F1 con 0 dB 0.895 → 0.841 (Paso 3e) | El ajuste personal debe quedarse en la máquina de cada persona, no reemplazar el modelo general |
| Ruido fuerte | F1 0.927 limpio → 0.895 a 0 dB; falso rechazo 0.056 → 0.124 | En un ambiente ruidoso pierde el doble de órdenes |
| El salto inteligente casi no cambia las cosas | Sobrevive 84.5 % frente a 82.6 % del salto fijo al decir «arriba» (7 partidas) | Diferencia dentro de la variación entre partidas; viene apagado |
| Las ayudas no generalizan a todos los niveles | Con datos de 30 niveles (Paso 8), la validación en niveles nuevos empeora desde las primeras épocas. En el Paso 9 la asistencia evita 13.3 % de las muertes en niveles no vistos y 51.6 % en nuestras partidas. Con tres partidas más (Paso 10) la mejor red nueva llega a 15.0 % en niveles no vistos | Sirven sobre todo en 1-1 |
| La asistencia mira solo 1.2 s adelante | En la partida del 10 de diciembre saltó sola desde una tubería de 1-2 y Mario cayó al hueco en 4 de las 9 caídas | Puede provocar una muerte que el jugador no pidió; se puede apagar |
| «fuego» con voces reales | Acierta 73.5 % con 4 personas y 55 % si se dice bajito | El umbral se cambió mirando a esas mismas personas, así que el número es optimista |
| Falsas alarmas en vivo | 0.133 con las voces del grupo en la simulación de la demo (Paso 3g), más que el 0.040 del MSWC | La ventana deslizante ve palabras cortadas que el modelo no vio al entrenar |
| Pocos hiperparámetros probados | 2 tasas por estrategia en la voz, 4 configuraciones en el juego | Puede haber una configuración mejor que no probamos |
| Latencia hablando | Del fin de la ventana al botón: mediana 28 ms, percentil 95 de 41 ms y máximo 89 ms en 744 órdenes de 11 partidas. Decir la palabra y que entre en 2 ventanas seguidas no está incluido | La meta de 300 ms se cumple en el sistema, pero el jugador siente además lo que tarda en hablar, cerca de medio segundo |
| Sin personas con disartria | 0 pruebas | No sabemos cómo le va al público que más lo necesita |

---

## 7. Reproducibilidad (criterio 4)

- **Semillas fijas** en todos los cuadernos, 42 en los principales (`random`, `numpy`, `torch`); en los de entrenamiento también
  `cudnn.deterministic = True` y `cudnn.benchmark = False`. La semilla queda guardada en
  `modelos/*/resultados.json`.
- **Versiones** impresas en las salidas: Kaggle con Python 3.13.16, torch 2.11.0+cu130 y librosa 0.11.0;
  laptop con torch 2.15.0+cpu y librosa 1.0.1. Las dependencias están en `requirements.txt`.
- **Control de versiones:** todo en Git (código, cuadernos ejecutados, figuras, tablas y modelos); cada
  cuaderno de Kaggle tiene su versión y su Output, enlazados en el README.
- **Resultados documentados:** `historial.csv` (curvas por época) y `resultados.json` de cada modelo;
  las tablas de los datasets en `resultados/`; la lectura de cada resultado escrita debajo de su celda.
- **Decisiones solo con validación** y test una sola vez; la regla del Paso 3e se fijó antes de ver
  sus resultados.
- **Lo que no se puede reproducir desde fuera:** los Pasos 3b a 3d y 3g necesitan las grabaciones del grupo,
  que no se publican por la Ley 29733, y los Pasos 5, 7, 8a y 8c necesitan la ROM. Sus salidas quedan en los cuadernos y en `capturas/`.
