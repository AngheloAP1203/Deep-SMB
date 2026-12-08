# Cumplimiento de los criterios de evaluación · Grupo 9

Revisión del 8 de diciembre de 2026. Para cada criterio: **qué pide**, **qué ya está** (con el archivo
que lo prueba), **qué faltaba y se hizo hoy**, y **qué queda pendiente** (solo lo que necesita al
grupo: hablar al micrófono, repartir la exposición, ensayar).

Leyenda: ✅ cumplido · 🟡 cumplido en parte · ❌ falta

## Resumen

| # | Criterio | Estado | Lo que queda |
|---|---|---|---|
| 1 | Aplicar IA para optimizar sistemas, con estándares éticos | ✅ | — |
| 2 / 2.1 | Seleccionar, adaptar e implementar CNN/LSTM/GRU; métricas sólidas; ética (sesgo, equidad, recursos) | 🟡 | Medir la latencia de toda la cadena hablando al micrófono |
| 3 / 3.1 / 3.1.1 | Impacto social, legal y ético; mitigación; desarrollo sostenible y equidad local y global | ✅ (escrito hoy) | Que el grupo lo revise y lo pase al documento final |
| 4 / 4.1 / 4.1.1 | PyTorch, hiperparámetros justificados, limitaciones, reproducibilidad | ✅ (completado hoy) | — |

---

## Criterio 1 · Aplicar IA para optimizar aplicaciones, con estándares éticos

**Qué pide:** usar IA para resolver o mejorar un sistema real y que sea compatible con principios éticos.

| Qué | Estado | Evidencia |
|---|---|---|
| Sistema real que usa IA | ✅ | Control de Mario por voz en español: micrófono → modelo de voz → botones → nes-py (`demo/demo_voz.py`, `demo/JUGAR.bat`) |
| Problema con motivación social | ✅ | Accesibilidad para personas con movilidad reducida en las manos (`README.md`, `IMPACTO_ETICA_Y_LIMITACIONES.md` §1) |
| Optimización medible | ✅ | Pre-entrenamiento + fine-tuning: F1 0.927 (0.849 desde cero); con ruido a 0 dB 0.895 contra 0.645 (`Paso3_Modelo_voz.ipynb`) |
| Estándares éticos | ✅ | Consentimiento, anonimato, nada privado publicado, sesgo medido por género, umbral contra falsas alarmas (`IMPACTO_ETICA_Y_LIMITACIONES.md` §2 y §4) |

---

## Criterio 2 / 2.1 · Arquitecturas profundas, rendimiento y ética

**Qué pide:** elegir y adaptar arquitecturas (CNN, LSTM, GRU, Transformers) al problema, implementación
eficiente con métricas sólidas y justificadas, y análisis crítico de sesgos, equidad y uso de recursos.

### Selección y adaptación de arquitecturas

| Qué | Estado | Evidencia |
|---|---|---|
| CNN para la voz sobre log-Mel 40×101 | ✅ | `Paso3_Modelo_voz.ipynb`, Parte 4 (583,336 parámetros) |
| CNN + memoria para el juego (16 imágenes 84×84 → 8 botones) | ✅ | `Paso4_Modelo_juego.ipynb`, Partes 4 y 5 (1,073,576 parámetros) |
| Comparación de arquitecturas en validación | ✅ | LSTM 0.528 de AP macro, GRU 0.508 / 0.501, CNN sin memoria 0.498 → se elige LSTM |
| Tabla de arquitectura capa por capa (formas, parámetros, porqué) | ✅ | Impresa en los cuadernos 3 y 4 |
| Transferencia: feature extraction vs fine-tuning vs desde cero | ✅ | Val: FT 0.906, desde cero 0.904, FE 0.805; test con ruido muestra la ventaja de FT |
| Filtros aprendidos comparados con Sobel (puente con clase) | ✅ | `figuras/J9_filtros_vs_sobel.png`: 7 de 32 filtros parecidos a Sobel |

### Métricas sólidas y justificadas

| Qué | Estado | Evidencia |
|---|---|---|
| Métrica adecuada a cada tarea (F1 macro, AUC-ROC, AP, falso rechazo, falsas alarmas) | ✅ | `Plan_y_avance.md` §5.1; `modelos/*/resultados.json` |
| Umbral elegido en validación, no 0.5 por defecto | ✅ | Voz τ = 0.8; juego un umbral por botón (0.35 / 0.4 / 0.05 / 0.5) |
| Líneas base | ✅ | Voz: desde cero y FE. Juego: «repetir el último botón» (0.880; la red da 0.575 y se dice) |
| Prueba fuera de laboratorio | ✅ | Voces reales: 1 persona (3b) y 5 personas con LOSO (3c); control en el MSWC (3e) |

### Ética: sesgo, equidad y recursos

| Qué | Estado | Evidencia |
|---|---|---|
| Sesgo por género medido | ✅ | Falso rechazo en test: mujeres 0.081 (37 clips), hombres 0.033 (90); también por persona en 3c |
| Mitigación aplicada y medida de nuevo | ✅ | Peso de muestreo por género; resultado comparado sin equilibrio; lectura crítica de que 37 clips no alcanzan (`IMPACTO_ETICA_Y_LIMITACIONES.md` §2.1) |
| Equidad entre quienes se benefician y quienes no | ✅ | Paso 3e: el ajuste con 5 voces mejora para ellas y empeora para el resto → la demo usa el modelo general |
| Parámetros, tamaño, tiempo de entrenamiento, hardware | ✅ | `IMPACTO_ETICA_Y_LIMITACIONES.md` §3 |
| Latencia del modelo en CPU | ✅ | Voz 5.6 ms (laptop) y 7.1 ms (Kaggle); juego 3.8 ms por ventana |
| Por qué no un modelo más grande (Whisper) | ✅ hoy | `IMPACTO_ETICA_Y_LIMITACIONES.md` §1 |
| **Latencia de toda la cadena hablando (meta ≤ 300 ms)** | ❌ | **Pendiente: ver abajo** |

### Lo que falta en el criterio 2 (lo hace el grupo)

1. Copiar la ROM propia en `demo/` y abrir `demo/JUGAR.bat`.
2. Jugar unos minutos diciendo cada orden al menos 10 veces.
3. Abrir el CSV que queda en `demo/registros/latencias_<fecha>.csv` y sacar la mediana y el máximo
   de `ms_total`. Escribir esos números en `IMPACTO_ETICA_Y_LIMITACIONES.md` §3 y §6 y en
   `ESTADO_DEL_PROYECTO.md`. Recordar que `ms_total` no incluye la espera de las 2 ventanas
   (hasta unos 0.4 s más, `demo/README.md`).
4. Anotar también cuántas órdenes se perdieron o se dispararon solas en esa prueba.

---

## Criterio 3 / 3.1 / 3.1.1 · Impacto social, legal y ético; desarrollo sostenible

**Qué pide:** análisis crítico profundo del impacto social, legal y ético; riesgos reales (sesgos,
privacidad, exclusión, uso indebido) con medidas claras y viables; justificar el desarrollo sostenible
y la equidad en lo local y lo global.

| Qué | Antes | Ahora | Dónde |
|---|---|---|---|
| Impacto social (a quién ayuda, a quién le falla) | ❌ | ✅ | `IMPACTO_ETICA_Y_LIMITACIONES.md` §4.1 |
| Legal: Ley 29733 (voz), derecho de autor de la ROM (D. Leg. 822), licencias CC BY 4.0 y MUSAN | 🟡 (aplicado, sin escribir) | ✅ | §4.2 |
| Riesgos éticos con una mitigación por riesgo (falsas alarmas, falso rechazo, sesgo, privacidad, uso indebido, no poder detener, confiar en el modelo de juego) | ❌ | ✅ | §4.3 |
| ODS (10, 9 y 3) con metas | ❌ | ✅ | §5 |
| Contexto local (Perú, Ley 29973, sin Internet, en español) y global (OMS, otros idiomas del MSWC) | ❌ | ✅ | §5 |
| Medidas ya implementadas que respaldan lo escrito | ✅ | ✅ | `.gitignore` (voces, ROM), consentimiento en `herramientas/COMO_GRABAR.md`, la demo no guarda audio, τ = 0.8 y 2 ventanas seguidas |

**Pendiente del grupo:** leer la sección, corregir lo que no compartan y pasarla al documento final.
Revisar la cifra de la OMS (1,300 millones, 16 %) con la fuente antes de citarla.

---

## Criterio 4 / 4.1 / 4.1.1 · Herramientas, hiperparámetros, limitaciones y reproducibilidad

**Qué pide:** construir, entrenar y validar con TensorFlow o PyTorch; ajustar hiperparámetros con
justificación; evaluar rendimiento y limitaciones; experimentación reproducible (control de versiones,
semillas, documentación de resultados).

| Qué | Estado | Evidencia |
|---|---|---|
| PyTorch para construir, entrenar y validar | ✅ | `Dataset`, `DataLoader`, `nn.Module`, early stopping en los cuadernos 3 y 4 |
| Tabla de hiperparámetros con el porqué de cada valor | ✅ | Cuadernos 3 y 4; `Plan_y_avance.md` §5.5 |
| Búsqueda de hiperparámetros en validación | ✅ | Voz: 2 tasas por estrategia (`modelos/voz/resultados.json`); juego: GRU con 2 tasas, LSTM, sin memoria |
| Test una sola vez al final | ✅ | Cuadernos 3 y 4 |
| Curvas de entrenamiento | ✅ | `figuras/V6_curvas_ordenes.png`, `figuras/J5_curvas.png`, `modelos/*/historial.csv` |
| Partición sin fuga y comprobada | ✅ | Por nivel (juego) y por hablante (voz), con `assert` |
| Limitaciones con números | ❌ → ✅ hoy | `IMPACTO_ETICA_Y_LIMITACIONES.md` §6 |
| Semillas | ✅ | 42 en todos los cuadernos; `cudnn.deterministic` en los de entrenamiento |
| Control de versiones | ✅ | Git + versiones de Kaggle enlazadas en el README |
| Documentación de resultados | ✅ | `resultados/`, `modelos/*/resultados.json`, lectura bajo cada celda |
| Dependencias y versiones en un archivo | ❌ → ✅ hoy | `requirements.txt` |
| Sección de reproducibilidad escrita | ❌ → ✅ hoy | `IMPACTO_ETICA_Y_LIMITACIONES.md` §7 |

---

## Lo que se hizo hoy

| Archivo | Qué es |
|---|---|
| `CUMPLIMIENTO_CRITERIOS.md` | Este archivo |
| `IMPACTO_ETICA_Y_LIMITACIONES.md` | Planteamiento (por qué DL y no Whisper), sesgo y equidad, eficiencia de recursos, impacto social, legal y ético con mitigaciones, ODS local y global, limitaciones con números y reproducibilidad |
| `requirements.txt` | Dependencias con las versiones de las corridas |
| `CHECKLIST.md`, `README.md`, `ESTADO_DEL_PROYECTO.md` | Actualizados con lo anterior |

## Lo que sigue pendiente (no se puede hacer sin el grupo)

- [ ] Probar la demo hablando al micrófono y medir la latencia de toda la cadena (criterio 2)
- [ ] Revisar `IMPACTO_ETICA_Y_LIMITACIONES.md` y pasarlo al documento final (criterio 3)
- [ ] Reparto: quién explica cada parte
- [ ] Ensayo con las preguntas de `Plan_y_avance.md` §8
- [ ] Confirmar la fecha de entrega
- [ ] Opcional: más voces de mujeres y repetir la tabla por género; Dataset B
