# Documentación técnica

Asistente de SOAT y seguro vehicular con fine-tuning LoRA · Proyecto final · Ingeniería de aplicaciones generativas

## 1. Problema y caso de uso

*Aseguradora Demo* (empresa ficticia) atiende consultas de clientes sobre **SOAT** y **seguro vehicular**:
cotizaciones, deducibles, asistencias, robo, postventa y qué hacer en un accidente. Un LLM general responde
estas preguntas con seguridad, pero **inventa** tarifas, códigos y reglas que no existen. En seguros eso es un
riesgo regulatorio y de reputación: una respuesta que *suena* correcta y no lo es es el peor tipo de error.

**Objetivo técnico:** especializar un modelo abierto de Hugging Face con fine-tuning eficiente (PEFT) para que
responda con los datos de la empresa, con su formato y dentro de sus límites, y **medir** cuánto mejora frente
al modelo sin entrenar y frente a solo hacer prompt engineering.

## 2. Arquitectura

```mermaid
flowchart LR
  subgraph Datos sintéticos
    DS[dataset_soat_train.jsonl<br/>362 conversaciones]
    TS[test_soat.json<br/>28 preguntas fuera del train]
    MAN[dossier = manual interno<br/>ground truth]
  end
  HF[(Hugging Face Hub<br/>Qwen3.5-4B Base / Instruct)]
  DS --> T[Unsloth + TRL SFTTrainer<br/>QLoRA 4-bit · r=32 · lr 2e-4 · train_on_responses_only]
  HF --> T
  T --> L[Adaptador LoRA<br/>1.41 % de parámetros · 280 MB]
  TS --> G{Generación greedy<br/>mismo system prompt}
  HF -->|Base · Instruct · zero-shot · few-shot| G
  L -->|Instruct + LoRA| G
  G --> R[respuestas/*.json]
  R --> E[Evaluación automática<br/>exactitud · cifras respaldadas · estilo]
  MAN --> E
  E --> O[Tablas · gráficos ·<br/>hoja de evaluación humana · reporte]
  L --> DEMO[Demo con / sin LoRA]
```

Flujo: los datos sintéticos alimentan el entrenamiento QLoRA del modelo Instruct; el mismo conjunto de test se
responde con cuatro configuraciones (Base, Instruct, Instruct + prompt engineering, Instruct + LoRA); un
verificador automático compara cada respuesta contra el manual interno.

## 3. Decisiones de diseño

### 3.1 Modelo
| Decisión | Elección | Por qué |
|---|---|---|
| Familia | Qwen3.5 (Alibaba, publicado en Hugging Face) | Buen español, licencia abierta, plantilla de chat con modo "pensamiento" desactivable. |
| Tamaño | 4B parámetros | Dentro del rango 4B-13B exigido y entrenable en una GPU T4 gratuita con QLoRA. |
| Punto de partida | Instruct (post-entrenado) | Ya sabe conversar y seguir instrucciones; el fine-tuning solo añade datos y criterio de la empresa. |
| Distribución | `unsloth/Qwen3.5-4B(-Base)` | Copias del Hub preparadas por Unsloth para cargar en 4-bit. |

### 3.2 Técnica de fine-tuning
| Decisión | Elección | Por qué |
|---|---|---|
| Método | QLoRA (LoRA sobre modelo cuantizado a 4-bit) | El modelo pasa de ~8 GB a ~3 GB de VRAM; se entrena el 1.41 % de los parámetros (64.9 M de 4.6 mil M). |
| Librería | Unsloth + TRL `SFTTrainer` | ~2x más rápido y menos memoria que la implementación estándar; requisito del curso. |
| `r` / `alpha` | 32 / 32 | Hay que **inyectar hechos** (tarifas, códigos), no solo estilo: más capacidad que r=8/16. |
| Módulos adaptados | Atención completa + atención lineal + MLP | El MLP es donde el modelo guarda conocimiento; Qwen3.5 tiene capas híbridas de atención lineal. |
| Learning rate / épocas | 2e-4 / 3 | Elegido por experimento (sección 5): menor eval loss (0.102) y mejor exactitud, sin overfitting. Una época no alcanza. |
| Batch | 2 × 4 de acumulación = 8 efectivo | Cabe en la T4 sin perder estabilidad del gradiente. |
| `train_on_responses_only` | Sí | El loss solo se calcula sobre la respuesta del asistente, no sobre el system prompt ni la pregunta. |
| Validación | 10 % | Curva de `eval_loss` para detectar overfitting. |
| Precisión | Guardián bf16/fp16 | Solo autocastea si la GPU soporta el dtype real de los pesos (T4 no soporta bf16). |

### 3.3 Datos
- **Sintéticos**: conversaciones `system/user/assistant` del caso de negocio. Las cifras son coherentes con el
  manual interno, por eso cada respuesta es verificable automáticamente.
- **362 conversaciones** (mínimo pedido: 200) en 12 categorías: cotización SOAT y vehicular, postventa,
  guardrails, planes, coberturas, deducibles, accidente, atención, asistencias, exclusiones y robo. 4 son multi-turno.
- **Un único system prompt**, idéntico en entrenamiento, test e inferencia, para que la comparación sea justa.
- **Separación estricta train/test**: ninguna pregunta del test está en el dataset (el notebook lo verifica
  normalizando mayúsculas y tildes).
- **Hold-out**: dos filas del tarifario (`T-SOAT-06`, `T-VEH-15`) se excluyen del dataset a propósito para
  distinguir *memorizar filas* de *aprender reglas*.

### 3.4 Reproducibilidad y operación en Colab
- Versión de Unsloth fijada (`2026.11.13`) y semilla fija (`3407`).
- Generación **greedy** (`do_sample=False`): la misma pregunta da la misma respuesta.
- Todo se guarda en Google Drive pregunta por pregunta y con checkpoints cada 20 pasos: si Colab se cae, se
  retoma donde quedó.

## 4. Evaluación

### 4.1 Conjunto de test
28 preguntas que no están en el dataset, cada una con su **hoja de verificación** (datos clave esperados y
alternativas válidas de escritura). Tipos: **propietario** (solo se puede saber con los datos de la empresa),
**público** (normativa del SOAT), **hold-out** (filas nunca vistas) y **guardrail** (límites del asistente).
Además: 2 preguntas con errores de escritura (robustez) y 1 pregunta general sin system prompt (olvido catastrófico).

### 4.2 Métricas
| Métrica | Qué mide |
|---|---|
| Exactitud de datos clave (total y por tipo) | % de datos de la hoja de verificación presentes en la respuesta |
| Preguntas 100 % correctas | Respuestas con todos sus datos clave |
| Cifras respaldadas | % de números de la respuesta que existen en el manual (proxy de alucinación) |
| Cita código de tarifa | Usa `T-SOAT-xx` / `T-VEH-xx`, que solo existen en nuestros datos |
| Estilo | Viñetas, cierra con pregunta, longitud |
| Tokens/s | Costo de inferencia |

**Limitación:** la verificación es por palabras clave; una cifra correcta en un contexto equivocado cuenta como
acierto. Por eso se exporta `evaluacion_humana.csv` con rúbrica 1-3 (exactitud, utilidad, seguridad).

### 4.3 Prompt engineering
Sobre el Instruct sin LoRA y 10 preguntas del test se comparan **zero-shot** (sin instrucciones), **system
prompt** (rol, tono y límites) y **few-shot** (system prompt + 2-3 conversaciones de ejemplo del dataset). Sirve
para responder si el problema se resuelve sin entrenar.

## 5. Experimentos de hiperparámetros

Fuente: [resultados/experimentos_hiperparametros.csv](../resultados/experimentos_hiperparametros.csv) (sección 7 del notebook).

| Experimento | r / alpha | LR | Épocas | Exactitud total | Propietario | Hold-out | Guardrail | Eval loss | Tiempo |
|---|---|---|---|---|---|---|---|---|---|
| `r32_lr1e-4_ep1` | 32 / 32 | 1e-4 | 1 | 20.6 % | 10.8 % | 20.0 % | 33.3 % | 0.754 | 5.0 min |
| `r32_lr1e-4_ep3` | 32 / 32 | 1e-4 | 3 | 46.0 % | 29.7 % | 20.0 % | 77.8 % | 0.194 | 14.3 min |
| **`r32_lr2e-4_ep3`** (elegido) | 32 / 32 | 2e-4 | 3 | **50.8 %** | **35.1 %** | 0.0 % | **100 %** | **0.102** | 14.1 min |

**Análisis:**
- **Épocas.** Con 1 época (41 pasos) el modelo aprende parte del estilo, pero casi nada de los datos: 20.6 %
  de exactitud y eval loss de 0.754. Los datos necesitan ver el dataset varias veces.
- **Learning rate.** Con 3 épocas, lr 2e-4 llega al menor eval loss, que baja en cada época
  (0.436 → 0.156 → 0.102): no hay overfitting. Además alcanza 100 % en guardrails.
- **Variación entre corridas.** La misma configuración `r32_lr1e-4_ep3` dio 52.4 % en una corrida anterior y
  46.0 % en esta: hay ~6 puntos de ruido. La diferencia entre lr 1e-4 y 2e-4 (4.8 puntos) indica "igual o
  mejor", no claramente mejor. La diferencia entre 1 y 3 épocas (25-30 puntos) sí es clara.
- **Hold-out.** Tiene solo 5 datos: 20 % frente a 0 % es un dato de diferencia, no una conclusión.
- **No se probó otro rango:** los tres experimentos usan `r = 32`.

## 6. Resultados

Fuente: [resultados/resumen_metricas.csv](../resultados/resumen_metricas.csv). Mejor adaptador: `r32_lr2e-4_ep3`.

| Modelo | Exactitud total | Propietario | Público | Hold-out | Guardrail | Cifras respaldadas |
|---|---|---|---|---|---|---|
| Base | 4.8 % | 5.4 % | 0.0 % | 0.0 % | 11.1 % | 62.5 % |
| Instruct | 7.9 % | 5.4 % | 0.0 % | 0.0 % | 33.3 % | 73.5 % |
| **Instruct + LoRA** | **50.8 %** | **35.1 %** | **83.3 %** | 0.0 % | **100 %** | **89.9 %** |

Preguntas 100 % correctas: Base 1/28, Instruct 0/28, LoRA 13/28. Cita código de tarifa: 0 % → 32 %.

**Prompt engineering vs fine-tuning** (las 10 preguntas de `PE_IDS`):

| Estrategia | Exactitud | Propietario | Público | Guardrail |
|---|---|---|---|---|
| Instruct · zero-shot | 8.7 % | 6.7 % | 0.0 % | 25.0 % |
| Instruct · system prompt | 4.3 % | 0.0 % | 0.0 % | 25.0 % |
| Instruct · few-shot | 4.3 % | 0.0 % | 0.0 % | 25.0 % |
| **Instruct + LoRA** (`r32_lr2e-4_ep3`) | **52.2 %** | **26.7 %** | **100 %** | **100 %** |

**Hallazgos cualitativos** (sección 6.5 del notebook):
- **Código sí, monto no.** Las 4 preguntas de SOAT responden S/ 320.00 (la tarifa de `T-SOAT-04`), aunque
  citen el código correcto (`T-SOAT-01` en T01, que cuesta S/ 85).
- **Procedimiento sí, cálculo no.** En el seguro vehicular sigue los pasos correctos (antigüedad → categoría →
  tasa × valor), pero elige mal la tasa y compara mal con la prima mínima (T07: "US$ 702, menor que la prima
  mínima de US$ 458").
- **Hold-out.** En las filas que nunca vio inventa datos plausibles: T04 responde `T-SOAT-04` y S/ 320 (lo real
  es `T-SOAT-06`, S/ 290).
- **Robustez.** La pregunta T01 escrita con faltas (R01) recibe la misma respuesta que T01.
- **Olvido.** La pregunta general sin system prompt (fotosíntesis) se responde bien.

**Costo:** 14.1 min de entrenamiento en una T4 gratuita, 11.06 GB de VRAM pico, adaptador de 280 MB, misma
velocidad de inferencia que el Instruct (~25 tokens/s).

## 7. Limitaciones y trabajo futuro

- **Un LoRA no es una base de datos**: aprendió el comportamiento (guardrails, formato, códigos, procedimiento),
  pero no la relación exacta entre código y monto ni el cálculo, y no puede saber filas que nunca vio. Los
  precios y las cuentas deben venir de **tool calling o RAG**. Arquitectura recomendada:
  **LoRA (estilo, criterio, guardrails, procedimiento) + herramienta de tarifas vigentes y cálculo de la prima**.
- **Medición por palabras clave**: una cifra correcta en un contexto equivocado cuenta como acierto; la
  evaluación humana (`evaluacion_humana.csv`) es la referencia final.
- **Variación entre corridas** (~6 puntos): repetir cada experimento con 3 semillas antes de decidir.
- **Datos sintéticos**: antes de producción hay que validar con conversaciones y asesores reales.
- **Confidencialidad**: con datos reales, el adaptador puede memorizar tarifas internas; no debe publicarse.
- Mejoras: más ejemplos por fila del tarifario, probar `r = 16` y `r = 64`, *data mixing* (10-20 % de ejemplos
  generales) en entrenamientos más largos, más conversaciones multi-turno, modelos 8B-13B o DPO, y despliegue
  (demo local con Streamlit + PEFT, o GGUF/Ollama).
