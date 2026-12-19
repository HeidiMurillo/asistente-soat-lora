# Asistente de SOAT y seguro vehicular con fine-tuning LoRA

Fine-tuning de **Qwen3.5-4B** (Hugging Face) con **Unsloth + QLoRA** para que el asistente de una aseguradora
(*Aseguradora Demo*, empresa ficticia) responda consultas de **SOAT y seguro vehicular** con sus propias tarifas,
deducibles y reglas. Se compara **Base vs Instruct vs Instruct + prompt engineering vs Instruct + LoRA** con
métricas objetivas contra el manual interno. Resultado: la exactitud sube de 7.9 % a **50.8 %** y los guardrails
a **100 %**.

**Diploma AI Engineer · Módulo Ingeniería de aplicaciones generativas · Proyecto final**

## Estructura del repositorio

```
├── notebook_lora_soat.ipynb        # Pipeline completo (Colab, T4 gratis), reanudable
├── data/
│   ├── dataset_soat_train.jsonl    # 362 conversaciones sintéticas system/user/assistant
│   ├── test_soat.json              # 28 preguntas de test fuera del train + hoja de verificación
│   └── dossier_soat_aseguradora_demo.md   # Manual interno sintético = ground truth
├── resultados/                     # Tablas, gráficos, hoja de evaluación humana y reporte (salida del notebook)
├── app_streamlit/                  # Demo local: chat con el adaptador entrenado, con y sin LoRA
├── docs/
│   └── documentacion_tecnica.md    # Decisiones de diseño, evaluación, experimentos y resultados
├── presentacion_lora_soat.pptx     # Diapositivas de la defensa
├── build_presentacion.py           # Genera la presentación (python-pptx)
├── requirements.txt
└── README.md
```

**Datos.** Toda la información es **sintética**, creada para el proyecto. Tarifas, planes, deducibles y reglas
internas son simulados pero coherentes con el mercado peruano; los montos legales del SOAT siguen la normativa
pública. Ningún modelo puede conocer estos datos de antemano: eso permite medir qué aprende el fine-tuning.

## Instalación

### Opción recomendada: Google Colab (sin instalar nada)
Solo se necesita una cuenta de Google. El notebook instala sus dependencias en la sección 1.2
(`unsloth==2026.11.13`, que trae `transformers`, `trl`, `peft`, `bitsandbytes` y `datasets` compatibles).

### Opción local (Linux o WSL2 con GPU NVIDIA)
Requiere GPU NVIDIA con CUDA (recomendado ≥ 12 GB de VRAM; con 6-8 GB baja `PER_DEVICE_BATCH` a 1 y sube
`GRAD_ACCUM` a 8).

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
jupyter notebook notebook_lora_soat.ipynb
```

## Ejecución (Colab)

1. Sube la carpeta `data/` a tu Google Drive en `MyDrive/proyecto_lora_soat/data/` (opcional: si no está, la
   sección 1.3 te pide subir los 3 archivos).
2. Abre `notebook_lora_soat.ipynb` en Colab → **Entorno de ejecución → Cambiar tipo de entorno → T4 GPU**.
3. **Entorno de ejecución → Ejecutar todo.** La primera vez, la sección 1.2 instala Unsloth y **reinicia el
   kernel sola** (aparece "la sesión se reinició": es a propósito).
4. Otra vez **Ejecutar todo** y acepta el permiso de Google Drive. Desde aquí corre de punta a punta
   (~50-65 min de GPU).

### Si Colab se desconecta
Vuelve a **Ejecutar todo**: cada sección revisa lo que ya está guardado en Drive.
- Respuestas de cada modelo: se guardan **pregunta por pregunta**; retoma en la que faltaba.
- Entrenamiento: checkpoint cada 20 pasos; retoma desde el último.
- Adaptador terminado: no se reentrena.
- Sin GPU: pon `MODO_SOLO_EVALUACION = True` (sección 1.1). Las secciones 6 y 7 recalculan tablas y gráficos
  **sin GPU** con lo guardado.
- Cuota justa: `EVALUAR_BASE = False` (sección 1.3) ahorra ~6 min (pierdes la columna Base).

**Plan B sin GPU en Colab:** Kaggle Notebooks (T4 gratis ~30 h/semana, requiere verificar el teléfono y activar
*Internet*). Sube `data/` como *Dataset*; el notebook detecta `/kaggle/input/*` y guarda en `/kaggle/working`.

## Secciones del notebook

| # | Sección | GPU |
|---|---|---|
| 1 | Preparación del entorno: GPU, instalación, configuración e hiperparámetros, utilidades | — |
| 2 | Datos sintéticos: carga y validación (≥ 200 ejemplos, sin fugas test→train) | No |
| 3 | Modelos pre-entrenados: Base, Instruct y **prompt engineering** (zero-shot / system prompt / few-shot) | Sí |
| 4 | Fine-tuning con QLoRA (Unsloth + TRL `SFTTrainer`), curva de loss | Sí |
| 5 | Modelo especializado: Instruct + LoRA sobre las mismas preguntas | Sí |
| 6 | Evaluación: métricas, gráficos, prompt engineering vs LoRA, hold-out, robustez, olvido, hoja humana | No |
| 7 | Experimentos de hiperparámetros (r/alpha, learning rate, épocas) lado a lado | No |
| 8 | Demo en vivo, con y sin LoRA | Sí |
| 9 | Exportar resultados (zip) | No |
| 10 | Conclusiones y mejoras futuras | — |

## Arquitectura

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

## Métricas

- **Exactitud de datos clave** por tipo de pregunta: **propietario** (tarifas, deducibles, planes: solo puede
  saberlo con LoRA), **público** (topes legales del SOAT), **hold-out** (`T-SOAT-06`, `T-VEH-15`: filas del
  tarifario que **nunca vio**) y **guardrail** (no promete montos, no recibe tarjetas, no compara aseguradoras).
- **Cifras respaldadas**: % de números de la respuesta que existen en el manual. Bajo = inventa cifras.
- **Cita código de tarifa**: `T-SOAT-xx` / `T-VEH-xx` no existen fuera de nuestros datos.
- **Evaluación humana**: `evaluacion_humana.csv` con rúbrica 1-3 (exactitud, utilidad, seguridad).

## Experimentos de hiperparámetros

Todos con r = alpha = 32 y batch efectivo 8. Cada uno cambia una sola cosa.

| Experimento | Cambio | Eval loss final | Exactitud | Guardrails | Tiempo T4 |
|---|---|---|---|---|---|
| `r32_lr1e-4_ep1` | 1 época | 0.754 | 20.6 % | 33.3 % | 5.0 min |
| `r32_lr1e-4_ep3` | referencia | 0.194 | 46.0 % | 77.8 % | 14.3 min |
| **`r32_lr2e-4_ep3`** (elegido) | learning rate 2e-4 | **0.102** | **50.8 %** | **100 %** | 14.1 min |

Una época no alcanza. Con lr 2e-4 el eval loss baja en cada época (0.436 → 0.156 → 0.102), así que no hay
overfitting. La misma configuración de referencia dio 52.4 % en otra corrida: hay ~6 puntos de variación entre
corridas, por lo que lr 2e-4 es "igual o mejor", no claramente mejor. Detalle en
[docs/documentacion_tecnica.md](docs/documentacion_tecnica.md).

## Resultados

28 preguntas de test verificadas contra el manual interno ([resultados/resumen_metricas.csv](resultados/resumen_metricas.csv)):

| Modelo | Exactitud | Propietario | Público | Hold-out | Guardrails | 100 % correctas | Cifras respaldadas |
|---|---|---|---|---|---|---|---|
| Base | 4.8 % | 5.4 % | 0.0 % | 0.0 % | 11.1 % | 1/28 | 62.5 % |
| Instruct | 7.9 % | 5.4 % | 0.0 % | 0.0 % | 33.3 % | 0/28 | 73.5 % |
| **Instruct + LoRA** | **50.8 %** | **35.1 %** | **83.3 %** | 0.0 % | **100 %** | **13/28** | **89.9 %** |

- **Prompt engineering** (10 preguntas): el mejor prompt llega a 8.7 %; con LoRA, 52.2 % en las mismas preguntas.
- **Lo que LoRA no aprendió:** cita el código de tarifa correcto, pero mezcla los montos (responde S/ 320 en
  todo SOAT) y, en las filas que nunca vio (hold-out), inventa datos plausibles.
- **Sin olvido catastrófico** en la pregunta general sin system prompt, y robusto a faltas de ortografía.
- **Costo:** 14 min en una T4 gratuita, 1.41 % de parámetros entrenables, adaptador de 280 MB.

Conclusión de arquitectura: **LoRA para el comportamiento (estilo, guardrails, procedimiento) + tool calling o
RAG para el tarifario vigente y el cálculo de la prima.**

## Demo local

[app_streamlit/](app_streamlit/) carga el adaptador entrenado sobre Qwen3.5-4B en 4 bits y abre un chat con
interruptor con / sin LoRA y verificación de las preguntas del test. Solo inferencia; necesita una GPU NVIDIA de
6 GB o más. Probada en una RTX 4050 Laptop: 3.6 GB de VRAM y ~20 s por respuesta. Instrucciones en
[app_streamlit/README.md](app_streamlit/README.md).

> **El adaptador no está en este repositorio.** `adapter_model.safetensors` pesa ~250 MB y GitHub no acepta
> archivos de más de 100 MB. Se genera con el notebook (sección 4, ~14 min en una T4) y se descarga desde Drive
> (`MyDrive/proyecto_lora_soat/runs/r32_lr2e-4_ep3/adaptador_lora/`).

## Tecnologías

Python · Hugging Face (Hub, Transformers, PEFT, TRL, Datasets) · Unsloth · bitsandbytes (4-bit) · PyTorch ·
pandas · matplotlib · Google Colab (GPU T4) · Streamlit (demo local) · python-pptx (presentación).
