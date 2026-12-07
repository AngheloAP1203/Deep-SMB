# Cómo grabar las órdenes de voz

Sirve para probar el modelo de voz con voces y micrófonos que no vio en el entrenamiento,
y para medir si falla más con un grupo de personas (por ejemplo, mujeres u hombres).

Las grabaciones son datos personales (Ley 29733). Se guardan en `C:\Users\<usuario>\Grabaciones_Grupo9`,
fuera del repositorio. No se suben a GitHub. En Kaggle solo van como dataset **privado**.

## Para quien va a grabar (unos 15 minutos)

La guía paso a paso está en [`GUIA_GRABAR.md`](../GUIA_GRABAR.md). En resumen:

1. Descarga solo el programa (10 KB): https://github.com/AngheloAP1203/Deep-SMB/releases/latest/download/Grabar_voces_Grupo9.zip
2. Descomprímelo (clic derecho → Extraer todo).
3. Haz doble clic en **`GRABAR.bat`**.
   - Si dice que no encuentra Python, se abre la página para instalarlo. En el instalador marca
     **«Add python.exe to PATH»** y vuelve a abrir `GRABAR.bat`.
   - La primera vez tarda un poco porque instala lo necesario.
4. En la ventana:
   - Elige el micrófono (el de la laptop sirve) y di «hola, uno, dos, tres»: la barra debe llegar al verde.
   - Elige tu género (puede ser «prefiero no decir»), lee el texto de consentimiento y marca **Acepto**.
   - Graba cada palabra con la barra espaciadora, como indica la pantalla.
5. Al terminar, pulsa **Crear ZIP para enviar**. Aparece en el Escritorio un archivo
   `Grupo9_voces_XXXXX.zip`. Envíalo a Anghelo por chat privado o Drive privado. No lo publiques.

Se puede cerrar la ventana en cualquier momento: al abrirla otra vez sigue donde quedó.

El programa no pide tu nombre. Te asigna un código al azar (por ejemplo `V67X3`) y con ese código
se reportan los resultados.

## Qué se graba (210 clips)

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
- Habla cuando la pantalla diga **«¡AHORA!»** (graba 1.6 s y guarda el segundo donde está la palabra).
- Natural: no deletrees ni alargues la palabra («arriiiba» no).
- Si te equivocas, toses o suena algo fuerte, pulsa **Repetir la anterior**.

## Qué lleva el ZIP

- Los clips `.wav` (1 s, 16 kHz, mono), en una carpeta por clase.
- `manifiesto.csv`: cada clip con su clase, ronda, código de la persona, género, nivel y fecha.
- `consentimiento.txt`: fecha, código y el texto que se aceptó.
- `codigo.txt`: el código de la persona.

## Consentimiento

Es el texto que aparece en la ventana y que hay que aceptar antes de grabar:

> Acepto que el Grupo 9 (Deep Learning, UPAO 2026-20) use estas grabaciones de mi voz diciendo palabras
> sueltas para probar un modelo de reconocimiento de órdenes. Se usan solo en este curso, no se publican,
> se guardan en la computadora del grupo y en un dataset privado de Kaggle, y se borran al terminar el ciclo.
> Puedo pedir que se borren en cualquier momento.

## Sin ventana (consola)

```powershell
cd herramientas
python -m pip install sounddevice soundfile numpy
python grabar_voces.py --probar
python grabar_voces.py --mic N --hablante H01 --genero M
```

`--probar` graba 2.5 s con cada micrófono; se usa el de mayor nivel con pico menor a 0.99.
