# Guía para grabar «fuego» · Grupo 9

Agregamos una orden nueva al juego: **«fuego»**, para que Mario lance bolas de fuego. Necesitamos tu voz para
saber si el modelo la entiende. Son **35 clips, unos 3 minutos**. Sirve aunque ya hayas grabado las otras órdenes.

Necesitas una computadora con **Windows o Linux** y micrófono (el de la laptop sirve).

## 1. Descargar

- **Windows:** https://github.com/AngheloAP1203/Deep-SMB/releases/download/grabar-fuego-v1/Grabar_fuego_Grupo9.zip
- **Linux:** https://github.com/AngheloAP1203/Deep-SMB/releases/download/grabar-fuego-v1/Grabar_fuego_Linux.zip

No hace falta tener cuenta en GitHub.

## 2. Descomprimir

En **Descargas**, clic derecho en el ZIP → **Extraer todo** → **Extraer**.
No lo abras desde dentro del ZIP, porque así no funciona.

## 3. Abrir en Windows

Doble clic en **`GRABAR_FUEGO.bat`**.

- Si aparece «Windows protegió su PC»: **Más información** → **Ejecutar de todas formas**.
- Si dice que **no encuentra Python**, se abre la página para instalarlo. En el instalador marca
  **«Add python.exe to PATH»** y vuelve a abrir `GRABAR_FUEGO.bat`.
- La primera vez tarda 1 o 2 minutos. No cierres la ventana negra.

## 3. Abrir en Linux

1. Entra a la carpeta `Grabar_fuego_Linux`. Clic derecho en un espacio vacío → **Abrir en una terminal**.
2. Escribe esto y pulsa Enter:

   ```bash
   bash grabar_fuego.sh
   ```

La primera vez puede pedirte tu contraseña, para instalar Python y la librería de audio. Al escribirla no se ve nada:
es normal. Está probado en Ubuntu 22.04 y 24.04; en Debian, Fedora, Arch y openSUSE se probó solo la instalación.

## 4. Grabar

1. Elige el **micrófono** y di «hola, uno, dos, tres»: la barra tiene que llegar al verde.
2. Elige tu **género** (puede ser «prefiero no decir»).
3. Lee el texto, marca **Acepto** y pulsa **Usar este micrófono**.
4. Pulsa la **barra espaciadora** y di la palabra cuando la pantalla diga **«¡AHORA!»**.

Di siempre **la palabra que sale en la pantalla**. Son 25 veces «fuego» (normal, rápido, fuerte, bajito y lejos) y al
final 10 entre «juego» y «luego», que suenan parecido: sirven para ver si el modelo se confunde.

Si te equivocas, pulsa **Repetir la anterior**.

## 5. Enviar

Pulsa **Crear ZIP para enviar**. En tu **Escritorio** aparece `Grupo9_fuego_XXXXX.zip`.
Envíaselo a Anghelo por **chat privado**. No lo publiques en grupos ni en redes.

## Privacidad

El programa no pide tu nombre: usa un código al azar. Tus audios se usan solo en este curso, no se publican y se
borran al terminar el ciclo. Puedes pedir que se borren cuando quieras. En tu computadora quedan en la carpeta
`Grabaciones_Grupo9` de tu usuario.
