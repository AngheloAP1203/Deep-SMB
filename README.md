# Deep-SMB: control por voz de un emulador NES

Proyecto final de Deep Learning, Grupo 9, UPAO (ciclo 2026-20).

Una persona con movilidad reducida en las manos dice una orden en español
(«derecha», «arriba», «alto») y Mario la ejecuta en el emulador.

**[Leer el informe final (PDF)](informe/Informe_Final_Grupo9.pdf)** · [Word](informe/Informe_Final_Grupo9.docx)

**[Todo el proyecto en un solo cuaderno ejecutado: los 22 cuadernos, la evidencia y el código del juego](cuadernos/Proyecto_completo_Grupo9.ipynb)** · [en Kaggle](https://www.kaggle.com/code/angheloap12/proyecto-completo-control-por-voz-nes-grupo-9)

**[Guía del código: qué cuaderno abrir y en qué orden](cuadernos/README.md)** · [Cuadernos en Kaggle](https://www.kaggle.com/angheloap12/code)

![Pantalla de la versión final](figuras/version_final_pantalla.png)

## Qué hay en cada carpeta

| Carpeta | Contenido |
|---|---|
| [`informe/`](informe) | El informe final en APA 7, en Word y PDF |
| [`juego/`](juego) | La versión final del programa: se abre con `JUGAR.bat` |
| [`cuadernos/`](cuadernos) | Los 22 cuadernos ejecutados, el cuaderno único con todo y la guía del orden en que se corrieron |
| [`modelos/`](modelos) | Los modelos ya entrenados |
| [`resultados/`](resultados) | Las tablas y datos que produjo cada paso |
| [`figuras/`](figuras) | Las gráficas de los cuadernos y del informe |
| [`capturas/`](capturas) | Capturas de las salidas de los cuadernos, una carpeta por paso |
| [`documentos/`](documentos) | Estado, plan, criterios de evaluación, ética y guía para correr los cuadernos |
| [`herramientas/`](herramientas) | El programa para grabar las voces y sus guías |

## Cómo funciona

![Arquitectura del sistema](figuras/arquitectura_sistema.png)

## Resultados principales

| Qué | Resultado |
|---|---|
| Modelo de voz, hablantes no vistos | F1 macro 0.927 (0.849 entrenando desde cero) |
| Con ruido fuerte (0 dB) | F1 macro 0.895 (0.645 desde cero) |
| Con cinco voces del grupo | Falso rechazo 0.305 (0.056 en el MSWC): es la principal limitación técnica |
| Modelo de juego | F1 macro 0.575; no supera a «repetir el último botón» (0.880), por eso no se usa en la versión final |
| Tiempo de la orden al botón | Mediana de 28 ms en 744 órdenes |

El detalle y las limitaciones están en el informe.

## Jugar

1. Instalar Python y las dependencias: `pip install -r requirements.txt`.
2. Poner una copia propia de la ROM en `juego/Super_Mario_Bros.nes` (no se distribuye).
3. Abrir `juego/JUGAR.bat` y decir cualquier orden para empezar. Más en [`juego/README.md`](juego/README.md).

Para repetir los entrenamientos: [`documentos/COMO_CORRER.md`](documentos/COMO_CORRER.md), con los enlaces de Kaggle.

## Fuentes de datos

| Fuente | Para qué | Licencia |
|---|---|---|
| smbdataset (Pinto, 2021) | Fotogramas y botones de partidas de Super Mario | CC BY 4.0 |
| MSWC español | Palabras habladas en español | CC BY 4.0 |
| MUSAN | Ruido para aumentación y clase «silencio» | Creative Commons o dominio público, según cada archivo |
| Grabaciones propias | Las órdenes con nuestras voces | Propia, con consentimiento |
