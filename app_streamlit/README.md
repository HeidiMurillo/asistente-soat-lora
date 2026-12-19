# Demo local: Asistente SOAT con LoRA

App de Streamlit que usa en tu PC el adaptador LoRA que entrenaste en Colab. **Solo inferencia:
no entrena nada.** Carga `unsloth/Qwen3.5-4B` en 4 bits (unos 3 GB de VRAM), le pone encima tu
`adaptador_lora/` y responde con el mismo system prompt del entrenamiento.

Requisitos: GPU NVIDIA con 6 GB o más (probado para una RTX 4050 Laptop), unos 12 GB libres en disco
para el modelo base y Python 3.10-3.12.

## 1. Traer el adaptador desde Drive

El adaptador no viene en el repositorio (pesa ~250 MB; GitHub admite hasta 100 MB por archivo). Primero
entrénalo con el notebook (`r32_lr2e-4_ep3`, el elegido). Después, en Google Drive, entra a `MyDrive/proyecto_lora_soat/runs/<experimento>/`, haz clic derecho en
`adaptador_lora` y elige **Descargar**. Descomprime el zip para que quede así:

```
app_streamlit/
├── app.py
└── adaptador_lora/
    ├── adapter_config.json
    ├── adapter_model.safetensors
    └── tokenizer_config.json, tokenizer.json, …
```

Usa el experimento con mejor resultado en la sección 6 del notebook. También puedes dejar la carpeta
en otro lugar y escribir su ruta en la barra lateral de la app.

## 2. Instalar (una sola vez)

Desde la carpeta del proyecto, en PowerShell:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install torch --index-url https://download.pytorch.org/whl/cu130
pip install -r app_streamlit\requirements_local.txt
python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"
```

La última línea debe imprimir `True NVIDIA GeForce RTX 4050 Laptop GPU`. Si imprime `False`, PyTorch
se instaló sin CUDA: repite la línea de `pip install torch`.

## 3. Ejecutar

```powershell
.venv\Scripts\Activate.ps1
streamlit run app_streamlit\app.py
```

La primera vez descarga el modelo base de Hugging Face (unos 9 GB, queda en caché). Las siguientes
veces arranca en menos de un minuto. Si `Qwen/Qwen3.5-4B` (el original del que `unsloth/Qwen3.5-4B` es copia)
ya está en tu caché, la app usa ese y no descarga nada.

Cuando el modelo ya está en caché, puedes trabajar sin internet:

```powershell
$env:HF_HUB_OFFLINE = "1"
streamlit run app_streamlit\app.py
```

## Qué tiene la app

- **Chat** con el asistente. Recorta el historial para no pasar de 1024 tokens, igual que en el entrenamiento.
- **Usar LoRA**: con el interruptor apagado responde el mismo Qwen sin adaptador (como la sección 3.2).
- **Comparar lado a lado**: la misma pregunta con y sin LoRA, con un solo modelo cargado en memoria.
- **Preguntas del test**: lanza cualquiera de las 28 preguntas de `data/test_soat.json` y verifica sus
  datos clave con el mismo verificador de la sección 6.1 (✅/❌ por dato).
- **Control de carga**: al arrancar cuenta los módulos LoRA y comprueba que sus matrices B no estén en
  cero. Si el adaptador no se aplicara, la app lo avisa en vez de responder como el modelo sin entrenar.

## Si algo falla

| Síntoma | Causa probable |
|---|---|
| `PyTorch no ve la GPU` | torch sin CUDA; reinstálalo con el `--index-url` del paso 2. |
| `No se pudo aplicar el adaptador` | El adaptador no coincide con la estructura del modelo; manda el mensaje completo. |
| Responde muy lento | Qwen3.5 usa atención lineal; sin los kernels opcionales (`flash-linear-attention`) transformers usa una versión más lenta. Funciona igual. |
| `CUDA out of memory` | Cierra otras apps que usen la GPU; la app necesita unos 4-5 GB. |
