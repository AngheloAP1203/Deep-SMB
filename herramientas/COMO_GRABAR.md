# Cómo grabar las órdenes de voz

Sirve para probar el modelo de voz con una voz y un micrófono que no vio en el entrenamiento.
Las grabaciones son datos personales (Ley 29733). Se guardan en `C:\Users\<usuario>\Grabaciones_Grupo9`,
fuera del repositorio. No se suben a GitHub. En Kaggle solo van como dataset **privado**.

## Qué se graba (210 clips, unos 15 minutos)

| Clase | Qué dices | Veces |
|---|---|---|
| alto, derecha, izquierda, arriba, espera, sigue | la orden | 25 cada una (5 rondas × 5) |
| desconocido | 20 palabras que no son órdenes («hola», «salta», «alta», «moneda»…) | 2 cada una |
| silencio | nada | 20 (10 en silencio, 10 con el ruido de la casa) |

Cada ronda cambia la forma de hablar, porque jugando no se habla siempre igual:

1. **Normal:** tono de conversación, a unos 40 cm de la laptop.
2. **Rápido y corto:** como si Mario se estuviera cayendo.
3. **Fuerte, con urgencia,** sin gritar.
4. **Bajito,** casi en voz baja, pero que se entienda.
5. **Lejos (1 metro) o con ruido de fondo:** tele, música o ventilador.

Reglas para cada clip:

- Di **una sola palabra**, sin «eh» antes ni después.
- Habla **justo después** de que aparezca «GRABANDO» (graba 1.6 s; el script guarda el segundo donde está la palabra).
- Natural: no deletrees ni alargues la palabra («arriiiba» no).
- Si te equivocas, tose o suena algo fuerte, pulsa `r` y se repite.

## Pasos

```powershell
cd herramientas
python -m pip install sounddevice soundfile numpy
python grabar_voces.py --probar
```

La prueba graba 2.5 s con cada micrófono. Usa el de **mayor nivel** con pico menor a 0.99. Luego:

```powershell
python grabar_voces.py --mic N --hablante H01 --genero M
```

`--genero` es F, M u otro, o se deja vacío. Sirve para medir el falso rechazo por género, como en el cuaderno del modelo.
Se puede salir con `q` y retomar otro día con el mismo comando: solo graba lo que falta.

## Consentimiento (una vez por persona)

Guardar firmado junto a las grabaciones, no en el repositorio:

> Yo, ____________, acepto que el Grupo 9 (Deep Learning, UPAO 2026-20) grabe mi voz diciendo palabras sueltas
> para probar un modelo de reconocimiento de órdenes. Las grabaciones se usan solo en este curso, se guardan
> en la computadora del grupo y en un dataset privado de Kaggle, y se borran al terminar el ciclo.
> Puedo pedir que se borren en cualquier momento. Fecha: ________ Firma: ________
