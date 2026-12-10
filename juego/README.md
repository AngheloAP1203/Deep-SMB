# Mario por voz

El programa escucha el micrófono, reconoce la orden con el modelo de voz del Paso 3
(`modelos/voz/modelo_voz.pt`) y pulsa los botones en un emulador de NES (nes-py).

## Cómo abrirla

1. Copia **tu propia ROM** de Super Mario Bros (`.nes`) dentro de esta carpeta `juego/`.
   El `.gitignore` bloquea los `.nes`: nunca se sube a GitHub ni a Kaggle.
2. Doble clic en **`JUGAR.bat`**. La primera vez instala lo necesario (pygame-ce, nes-py, torch,
   librosa, sounddevice).
3. En la pantalla de título di cualquier orden (o pulsa Enter) para empezar.

Sin ROM se abre solo la **prueba de voz**: el panel del micrófono y del modelo, con la lista de órdenes.
Sirve para practicar antes de jugar.

Desde la consola:

```powershell
python juego/mario_voz.py --rom "ruta/a/tu/rom.nes"
python juego/mario_voz.py --sin-juego
python juego/mario_voz.py --listar-mics
python juego/mario_voz.py --rom "ruta/a/tu/rom.nes" --mic 1
```

## Órdenes

| Orden | Qué hace Mario | Botones |
|---|---|---|
| derecha | da un paso corto a la derecha (0.4 s); si la repites, sigue caminando | → |
| izquierda | igual, hacia la izquierda | ← |
| arriba | salta. Con «Salto inteligente» (viene apagado; se prende en el menú) la red del Paso 6 elige cuánto mantener A y cuánto avanzar en el aire. Sin él: A pulsado 0.5 s; si Mario venía caminando sigue avanzando 0.75 s, y si estaba quieto salta en vertical (para no pasarse de una orilla: primero «derecha» y luego «arriba») | A (+ →) |
| alto | se detiene: pulsa 0.1 s la dirección contraria para no patinar (con la ROM, el patinazo baja de 59 a 32 px) | suelta → y ←; contraria 0.1 s |
| fuego | con la flor, lanza una bola de fuego; sin la flor no hace nada. La red la aprendió en `Paso3f_Orden_fuego.ipynb`. En el menú prende o apaga la flor | B, 0.1 s |
| espera | pausa el juego y abre el menú de la pausa | ninguno: el emulador deja de avanzar |
| sigue | jugando: camina sin parar en la última dirección hasta «alto». En pausa: reanuda | → o ← |

B (correr) está apagado de entrada y se prende en el menú de la pausa, o al abrir con `--correr`.
Al principio lo dejamos siempre pulsado para que Mario fuera más rápido, pero al probar el juego
corría demasiado para controlarlo con la voz, que tarda unos cientos de milisegundos en llegar.
Medido con la ROM:

| | Sin B (camina) | Con B (corre) |
|---|---|---|
| Una sola «derecha» (24 cuadros) | 21 px | 39 px |
| Velocidad caminando 1.5 s | 69 px/s | 111 px/s |
| Altura del salto desde quieto | 4.1 bloques | 4.1 bloques |
| Altura del salto en marcha | 4.4 bloques | 5.2 bloques |

Los tubos más altos del mundo 1-1 tienen 4 bloques, así que caminando se pueden saltar igual.

Caminar: cada «derecha» que llega a menos de 2.5 s de la anterior suma 1.5 s más de camino, así que
«derecha, derecha, derecha» mantiene a Mario avanzando. «alto» lo frena en cualquier momento.

## Todo por voz

El juego se puede usar entera sin manos, porque está pensada para personas que no pueden usar un
control ni un teclado. Para empezar basta decir cualquier orden en la pantalla de título. Al decir
«espera», el juego se pausa y aparece un menú. **Cada opción muestra la palabra que la cambia**: se lee, se dice
y listo. Son las mismas órdenes del juego, así que no hubo que reentrenar nada:

| Di | Página 1 | Página 2 | Página 3 |
|---|---|---|---|
| **arriba** | Salto inteligente: sí / no | Ayuda para saltar: sí / no | Cambiar micrófono |
| **derecha** | Asistencia: no → baja → alta | Correr: sí / no | Volver a empezar |
| **izquierda** | Velocidad: 100 → 75 → 50 % | Práctica (vidas sin fin): sí / no | Salir del juego |
| **espera** | más opciones | más opciones | vuelve a la página 1 |
| **alto** | | página anterior | página anterior |
| **sigue** | vuelve al juego | vuelve al juego | vuelve al juego |
| **fuego** | flor de fuego: sí / no | flor de fuego: sí / no | flor de fuego: sí / no |

Cada cambio responde «Te oí…» con el valor nuevo, y si la red oye una palabra que no es una orden lo avisa. Abajo a
la derecha se ve siempre si el salto inteligente y la asistencia están prendidos. Volver a empezar y Salir preguntan
antes: «arriba» es sí y cualquier otra orden es no. La misma palabra repetida en menos de 1 s se ignora, para que un
eco no prenda y apague la opción.

El primer menú tenía un cursor y diez opciones seguidas («derecha» baja, «arriba» elige). En una partida el jugador
no logró usarlo: había que recorrer varias filas con la voz y no quedaba claro qué decir. En el nuevo cada cambio es
una sola palabra.

Cambiar de micrófono tiene un riesgo: si el nuevo no oye a la persona, ya no podría volver
por voz. Por eso, si en 10 s no llega ninguna orden por el micrófono nuevo, el juego vuelve sola al de
antes.

Jugar por voz es más lento que con un control: entre decir la orden y que Mario la haga pasan unos
cientos de milisegundos. La velocidad y el modo práctica sirven para compensarlo, como las opciones de
accesibilidad de muchos juegos. Las dos se ven abajo a la derecha y también se pueden pasar al abrir:
`--velocidad 0.75 --practica`.

Para quien acompaña también hay teclas: **M** = cambiar de micrófono · **V** = velocidad · **P** =
modo práctica · **F** = flor de fuego · **Enter** = empezar o pausa · **R** = reiniciar · **F12** = captura · **Esc** = salir. Ninguna
hace falta para jugar.

## La orden «fuego»

La red con «fuego» es `modelos/voz/modelo_voz_fuego.pt` (si falta, el juego usa la del Paso 3, sin esa orden). En el test
del MSWC reconoce 17 de 18 «fuego», pero toma por «fuego» 8 de 82 palabras parecidas («juego», «luego»). El umbral es
0.8 para todas las órdenes. Simulando el juego con 390 grabaciones de órdenes del grupo,
las seis de siempre aciertan 83 %, frente a 85 % con la red del Paso 3: se pierde un poco a cambio de la orden nueva.
Para volver a la anterior: `--modelo modelos/voz/modelo_voz.pt` (desde la carpeta del proyecto).

Con cuatro personas del grupo, el juego simulada reconoce 72 de 98 «fuego» (73 %), y casi la mitad se pierde cuando se
dice bajito. También dispara con «juego» 10 de 19 veces (`Paso3g_Fuego_voces_grupo.ipynb`).

**Flor en cualquier momento.** Al decir «espera» y luego «fuego» se prende «Mario siempre con la flor de fuego» (viene
apagada). Mario la recibe en el suelo y, si un enemigo lo golpea, la recupera cuando deja de parpadear. También con la
tecla **F** o al abrir con `--flor`. Es una ayuda que cambia la dificultad del juego: las partidas con flor llevan un 1
en la columna `flor` del registro, para no mezclarlas con las otras al comparar.

## Cómo decide

- Cada 0.05 s toma el último segundo de audio, lo lleva a −20 dBFS y lo pasa por el modelo, igual
  que en el Paso 3b. Con τ = 0.8: si la orden más probable no llega a 0.8, cuenta como «desconocido».
- Una orden se ejecuta solo si sale en **2 ventanas seguidas**, para evitar falsas alarmas.
- Cuando una orden se ejecuta, el audio hasta 0.2 s después se pone en cero en las ventanas
  siguientes. La palabra ya usada sigue casi un segundo dentro de la ventana, y sin este corte tapa a
  la que viene detrás. Una orden distinta puede llegar enseguida; la misma orden espera 0.3 s.
- Por qué el corte: en una partida murió tres veces contra los goombas diciendo «alto» y en seguida
  «arriba»: el salto llegaba 0.5 a 0.6 s después del alto, que era el bloqueo de 0.5 s que teníamos
  para todas las órdenes. Simulamos 180 pares de órdenes seguidas con las grabaciones del grupo y
  pausas de 0.15 a 0.8 s. Con la misma orden dos veces y una pausa de 0.15 a 0.3 s, la segunda pasó
  de 5 de 15 a 8 o 9 de 15. Con una orden distinta y 0.15 s de pausa, la segunda llega en una mediana
  de 565 ms desde que se empieza a decir (antes 640 ms). Con órdenes sueltas da lo mismo que antes:
  126 de 150 y 7 disparos de 60 en palabras ajenas. Esos ~0.5 s que quedan son lo que el modelo
  necesita oír de la palabra; para bajarlos habría que reentrenar con trozos de palabra.
- Por qué 0.05 s (medido antes del corte, con un bloqueo de 0.5 s): simulamos el micrófono en vivo con 150 órdenes y 60 palabras ajenas o silencios
  de las grabaciones del grupo. El 90 % de las órdenes disparaba hasta 310 ms después del final de la
  palabra con 0.2 s y 1 s (118 de 150 reconocidas, 5 de 60 disparos en palabras ajenas o silencio);
  176 ms con 0.1 s y 0.5 s (125 de 150, 6 de 60); y 125 ms con 0.05 s y 0.5 s (126 de 150, 7 de 60).
  Se eligió 0.05 s: un disparo en falso más cada 60 palabras ajenas a cambio de unos 50 ms. Pedir una
  sola ventana dispara antes, pero sube a 9 de 60 y no se usó.
- Si el audio está por debajo de la puerta se toma como silencio sin pasar por el modelo. La puerta queda
  6 dB sobre el ruido de fondo de los últimos 10 s (entre −75 y −50 dBFS), así también funciona con
  micrófonos que llegan bajos. Igual conviene subir el volumen del micrófono en Windows
  (Configuración → Sistema → Sonido → Entrada).

El modelo es el del Paso 3 y no el ajustado con nuestras voces: el Paso 3e mostró que el ajustado
da más falsas alarmas con otras voces.

## Ayuda del juego (Paso 5)

En nuestras partidas, casi todas las muertes fueron por un «arriba» que llegó unos cuadros tarde frente a
un goomba. El modelo de voz necesita oír casi toda la palabra, y eso toma cerca de medio segundo.

El juego usa un segundo modelo, el **modelo de intención** (`intencion.py`, entrenado en
`Paso5_Modelo_intencion.ipynb`). En cada cuadro lee de la RAM del juego dónde están los enemigos, los
huecos y los muros, y cómo se mueve Mario, y estima si el jugador va a decir «arriba» en el próximo medio
segundo. Es una MLP de 1057 parámetros entrenada con 4 partidas nuestras.

- **Si esa intención es ≥ 0.7:** «arriba» se acepta con 50 % de confianza en una sola ventana, sin
  esperar el 80 % en dos ventanas seguidas.
- **Si no:** sigue la regla de siempre.

El panel «Lo que escucha el modelo» muestra la intención («juego: salto 82 %»), y la última orden dice
«con ayuda del juego» cuando salió por esta regla.

Medido en el Paso 5 con las grabaciones del grupo y momentos reales de las partidas:
- «arriba» llega en promedio 92 ms antes, unos 5 cuadros;
- reconoce 101 de 125 en vez de 97;
- los «arriba» en falso pasan de 5 a 10 de 925.

Con la misma regla pero tomando la intención de momentos al azar, el adelanto es solo de 25 ms; la
diferencia es lo que aporta el modelo. Se apaga desde el menú o al abrir con `--sin-ayuda`.

## Asistencia compartida (Paso 7)

Jugar solo con la voz es difícil. Una orden tarda cerca de medio segundo en decirse, y con Mario caminando hay que
adivinar el salto antes de tiempo. La asistencia aplica la idea de autonomía compartida: el jugador sigue
mandando, y una red corrige solo cuando Mario está por morir.

**La red de peligro** (`asistencia.py`, entrenada en `Paso7_Asistencia_compartida.ipynb`) es una CNN que mira el
mismo mapa de 13 × 16 bloques del Paso 6. Para 4 maneras de seguir (seguir igual, saltar ya, esperar 10 cuadros y
saltar, frenar), estima si Mario seguirá vivo en 1.2 s.

**Cuándo actúa:** si seguir es peligroso y saltar ya lo salva pero esperar no, salta; es el último momento seguro.
Si saltar no sirve y frenar sí, frena. No actúa si el jugador dio una orden en los últimos 15 cuadros, si Mario
está en el aire, corre (B) o mira a la izquierda.

Medido en el Paso 7, con redes que no vieron la partida:
- predice «muere si sigue» con ROC-AUC 0.967, contra 0.755 de una regla a mano;
- repitiendo en el emulador las 39 muertes de nuestras partidas con los mismos botones, Mario pasa vivo 24 con la
  asistencia baja y 25 con la alta; sin asistencia, las 39 mueren igual que en la partida;
- el costo: actúa unas 9 veces por minuto, muchas veces antes de que el jugador diga su propio «arriba».

En el historial, sus acciones salen como «arriba · asistencia» o «alto · asistencia». Se cambia de nivel en el
menú o al abrir con `--asistencia no|bajo|alto`.

Al revisar una partida del 9 de diciembre aparecieron dos errores de programación, ya corregidos. El salto de la
asistencia con Mario caminando no terminaba al caer sino 16 s después, o cuando llegaba otra orden, y mientras tanto
no vigilaba. Y si A seguía pulsado de otro salto, el siguiente no se hacía. Repitiendo en el emulador 9 de las 10
muertes de esa partida (en la otra no había un punto de partida válido), el código anterior muere en las 9 y el
corregido pasa con vida 4, hasta 2 s después del momento de cada muerte.

## Salto inteligente (Pasos 6 y 8)

Con un solo «arriba» el salto era siempre igual, y en las torres del final del 1-1 se pasaba de largo. Ahora el
jugador decide **cuándo** saltar y una CNN (`salto.py`, entrenada en `Paso6_Salto_inteligente.ipynb`) decide
**cómo**. Mira un mapa de 13 × 16 bloques alrededor de Mario, leído de la RAM, y elige entre 20 saltos: A
durante 6, 14, 22 o 30 cuadros, y avanzar 0, 10, 20, 30 o 45 cuadros a la derecha en el aire. Al caer, si Mario
venía caminando, sigue caminando.

Las etiquetas salen del emulador: desde 1408 momentos de 6 partidas nuestras se probaron los 20 saltos para ver
cuáles dejan a Mario vivo y cuánto avanza. El juego usa la misma clase `salto.Plan` que el simulador.

Con partidas no vistas, el salto de la red deja a Mario vivo en el 81.3 % de los casos, frente al 72.0 % del salto
fijo. Pero en los momentos en que el jugador de verdad dijo «arriba», la diferencia es pequeña: 83.4 % frente a
81.5 %.

Una primera versión, en la que Mario se quedaba quieto al caer, hizo perder más vidas jugando de verdad. Por eso
viene **apagado**. Se prende desde el menú o al abrir con `--salto-inteligente`. Solo actúa con Mario en el suelo,
mirando a la derecha y sin correr. La última orden muestra el salto elegido («salto medio, avanza mucho»).

Desde el Paso 8 el juego usa la red `modelos/salto/modelo_salto_paso8.pt`, que agrega batch normalization y dropout y
se eligió en el experimento 3 (`Paso8b3_Salto_limpio_Kaggle.ipynb`). Al decir «arriba», sobrevive 84.5 % frente a
82.6 % de lo que hace el juego sin ella; con 7 partidas esa diferencia no es concluyente, así que sigue apagado por
defecto. Donde sí cambia las cosas es con Mario **quieto** frente a un escalón alto: en la escalera del final de 1-1,
el salto vertical no avanza nada, y la red elige un salto largo que sube a la torre (82 px,
`Paso8c_Prueba_emulador.ipynb`). Si te quedas trabado en un escalón, prende «Salto inteligente» en el menú.

## Tiempos

Cada sesión guarda `juego/registros/latencias_<fecha>.csv` (no se sube) con una fila por orden:

| Columna | Qué mide |
|---|---|
| `ms_modelo` | log-Mel + red + softmax de esa ventana |
| `ms_ventana_a_disparo` | desde que termina la ventana en que se confirma la orden hasta que se decide |
| `ms_disparo_a_boton` | desde que se decide hasta el cuadro del emulador que recibe el botón |
| `ms_total` | la suma: desde el final de esa ventana hasta el botón |

`ms_total` no incluye lo que la palabra tarda en entrar dos veces en la ventana: según dónde termine
la palabra, eso puede sumar hasta unos 0.4 s más (dos saltos de 0.05 s, más lo que tarde el modelo en estar seguro). Para el informe hay que medirlo
hablando de verdad.

## Registro de cada partida

Con la ROM, cada sesión guarda también `juego/registros/partida_<fecha>.csv` (no se sube): una fila por
cuadro con mundo, nivel, posición de Mario (x, y), estado, vidas, botones pulsados y la orden que llegó
en ese cuadro. Cuando Mario muere se agrega una fila `MUERTE n` y se guarda
`muerte_<fecha>_<n>_x<posición>.png`: 6 imágenes de los últimos 3 s antes de morir. Con eso se ve en qué
parte del nivel cuesta más y si la orden llegó tarde.

Desde el Paso 5 cada fila guarda además `p_intencion` (lo que dice el modelo de intención), `p_arriba_voz`
(lo que oye el modelo de voz para «arriba»), `ayuda` (si la ayuda está prendida), `salto` (el salto que eligió
la red, como «cuadros con A/cuadros avanzando»), `asistencia` (el nivel), `p_muere` (lo que dice la red de
peligro), `asistio` (si la asistencia saltó o frenó en ese cuadro) y `rapida` (si la orden
salió por la regla rápida). Con eso se puede medir la fusión jugando de verdad. Las partidas sirven
también para volver a entrenar el modelo de intención: `intencion.reproducir()` las vuelve a jugar en el
emulador con los mismos botones y recupera la RAM completa de cada cuadro.

## Privacidad

El audio del micrófono no se guarda en ningún archivo: solo se mantiene en memoria el último par de
segundos. El CSV guarda la hora, la orden, la confianza y los tiempos.
