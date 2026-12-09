# Resultados de las corridas en Kaggle

Archivos pequeños que dejaron los cuadernos en su Output de Kaggle, copiados tal cual (mismo
contenido y mismo tamaño en bytes). Sirven para leer las tablas sin abrir Kaggle.

| Carpeta | Sale de | Qué hay |
|---|---|---|
| `dataset_A/` | `Paso1_Dataset_A.ipynb` (Output del dataset `smb-dataset-a-grupo9`) | Paso 0 de filtros (`paso0_resumen.csv`, `paso0_suavizado.csv`), remuestreo, partición por nivel, limpieza de ventanas, prevalencia de botones, acciones y órdenes, balanceo, `normalizacion.json` (μ y σ de train) y `hoja_de_datos.json` |
| `dataset_C/` | `Paso2_Dataset_C_voz.ipynb` (Output del dataset `smb-dataset-c-grupo9`) | Elección de las órdenes, limpieza, órdenes por género (todo el MSWC y test), balanceo y `pesos_clase.json`, `clases.json`, `normalizacion_mel.json` (stats de train por banda) y `hoja_de_datos.json` |
| `paso3e/` | `Paso3e_Control_MSWC.ipynb` (Output de la versión 2) | `comparacion_mswc.csv`: modelo del Paso 3 frente al ajustado con el grupo, en val y test, sin ruido y con ruido · `decision.json`: `usar_ajustado` = false |
| `paso5/` | `Paso5_Modelo_intencion.ipynb` (ejecutado en la laptop) | `partidas.csv`: las 4 partidas usadas · `dataset_intencion.npz`: los 35 841 cuadros con sus 15 rasgos y la etiqueta (sin audio ni imágenes) · `comparacion_intencion.csv`: regla a mano, logística, MLP y GRU por partida · `fusion_loso.csv`, `fusion_control.csv`, `fusion.json`: la fusión con el modelo de voz |
| `paso6/` | `Paso6_Salto_inteligente.ipynb` (ejecutado en la laptop) | `dataset_saltos.npz`: los 1408 estados de 6 partidas con su mapa de 13 × 16 bloques y, para cada uno de los 20 saltos, si Mario sigue vivo y cuánto avanza · `comparacion_salto.csv`: salto fijo, vertical, red plana, CNN y oráculo por partida y semilla · `modelo_final.json` |
| `paso7/` | `Paso7_Asistencia_compartida.ipynb` (ejecutado en la laptop) | `dataset_peligro.npz`: 9671 estados con su mapa y si Mario sigue vivo con cada una de las 4 políticas · `auc_peligro.csv`: ROC-AUC por partida, política y método · `decisiones.csv`: aciertos, acciones dañinas e innecesarias · `muertes_con_asistencia.csv`: las 39 muertes repetidas sin y con asistencia · `intervenciones.csv` · `modelo_final.json` |

Lo que generan los Pasos 3 y 4 (modelos, `historial.csv`, `resultados.json`) está en `../modelos/`,
y sus figuras en `../figuras/`.

Se quedan solo en Kaggle los archivos grandes de los datasets (1.31 GB el A, 2.04 GB el C) y el
modelo ajustado con las voces del grupo, que es privado porque se entrenó con grabaciones.
