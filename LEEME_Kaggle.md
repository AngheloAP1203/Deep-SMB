# Cómo correr `Paso1_Dataset_A.ipynb` en Kaggle

## Configuración (una sola vez)

1. **File → Import Notebook** y sube `Paso1_Dataset_A.ipynb`.
2. Panel derecho → **Settings**:
   - **Internet: On** — hace falta para descargar la fuente. Requiere la cuenta verificada con teléfono.
   - **Accelerator: None** — este cuaderno no entrena nada. Así no gastas la cuota semanal de GPU.
3. Si ya subiste smbdataset como dataset privado: **Add Input → Datasets** y añádelo. El cuaderno lo detecta solo y se ahorra la descarga de 889 MB.

## Prueba corta antes del dataset final

En la celda 1, cambia:

```python
MAX_EPISODIOS=20,
```

Corre todo el cuaderno. Tarda unos minutos y te deja ver si algo falla sin esperar 15 minutos. Cuando todo salga bien, vuelve a ponerlo en `None` y corre de nuevo.

## Orden de ejecución y qué mirar

Corre **una parte a la vez**. Cada una termina en un punto de control.

| Parte | Qué sale | Lo que tienes que mirar |
|---|---|---|
| 1–2 | Fuente e índice | Que diga 737 134 fotogramas, 280 episodios, 32 niveles |
| **3** | **Paso 0** | **La figura `P3_cajas_ram.png` primero.** Si la caja verde no cae sobre Mario, para y avísame |
| 4 | Episodios a 15 Hz | La tabla de remuestreo: la moda por bit debería perder menos pulsaciones de A |
| 5 | Partición por nivel | Que los % se acerquen a 70/15/15 y que ningún tipo de escenario falte en train |
| 6 | Ventanas y no fuga | Qué filtro quita más, y el mensaje `OK:` de la prueba de no fuga |
| 7 | Órdenes de voz | Cuántas órdenes salen de los datos (probablemente 4 a 6, no 8) |
| 8 | Balanceo y normalización | La figura de intensidad por nivel, para decidir la normalización |
| 9 | Aumentación | Que la figura muestre el desplazamiento y el paso borrado |
| 10 | Guardado | Tamaño del dataset y la hoja de datos |

### Si la Parte 3 falla

La caja de Mario sale de unas direcciones de memoria del NES que **no están verificadas con los datos reales**. Por eso la figura es la prueba.

- La caja está **corrida siempre igual** con Mario grande → cambia `DY_GRANDE` a `-16` y vuelve a correr la Parte 3.
- La caja cae en cualquier lado → pon `USAR_RAM=False`. El resto del cuaderno funciona igual; solo se pierde esa medición y hay que marcar las cajas a mano.

## Guardar el dataset para no reprocesarlo nunca más

1. **Save Version → Quick Save**.
2. Cuando termine: pestaña **Output** del cuaderno → **New Dataset** → nombre `smb-dataset-a-grupo9`.
3. Los cuadernos de los modelos lo añaden con **Add Input → Your Work**.

Sin esto, cada sesión nueva vuelve a procesar 737 134 PNG.

## Lo que tienen que escribir ustedes

Cada punto de control trae una pregunta. **Las conclusiones las escriben ustedes**, mirando sus propios números. Es lo que el profesor va a preguntar en la sustentación, y es donde están los 8 puntos de tratamiento de datos.

## Nota sobre la prueba

Este cuaderno se corrió de principio a fin con una imitación de smbdataset (PNG con la RAM escondida y el mismo problema de `\r\n`) y las 22 celdas de código terminan sin error. Los números reales salen cuando lo corran con la fuente de verdad.
