"""
Asistente SOAT · Aseguradora Demo — demo local del modelo Qwen3.5-4B + LoRA.

Solo inferencia: no entrena nada. Carga el modelo Instruct en 4 bits, le pone encima
el adaptador LoRA que entrenaste en Colab (carpeta adaptador_lora/) y responde.

Ejecutar desde la carpeta del proyecto:
    streamlit run app_streamlit/app.py
"""
import json
import os
import re
import time
import unicodedata
from pathlib import Path
from threading import Thread

import streamlit as st

# ----------------------------------------------------------------- RUTAS ---
APP_DIR = Path(__file__).resolve().parent
PROYECTO = APP_DIR.parent
TEST_JSON = PROYECTO / "data" / "test_soat.json"
ADAPTER_POR_DEFECTO = Path(os.environ.get("ADAPTER_DIR", APP_DIR / "adaptador_lora"))

# ----------------------------------------------- IGUAL QUE EL NOTEBOOK ---
MODELO_INSTRUCT = "unsloth/Qwen3.5-4B"   # el mismo modelo sobre el que se entrenó el adaptador
MAX_NEW_TOKENS = 350
MAX_TOKENS_CONTEXTO = 1024                # MAX_SEQ_LENGTH del entrenamiento
CODIGOS = r"T-(?:SOAT|VEH)-\d{2}"

st.set_page_config(page_title="Asistente SOAT · LoRA", page_icon="🚗", layout="wide")


# ================================================================ DATOS ===
@st.cache_data
def cargar_test():
    datos = json.loads(TEST_JSON.read_text(encoding="utf-8"))
    return datos["system_prompt"], datos["items"]


SYSTEM_PROMPT, ITEMS = cargar_test()


# ========================================= VERIFICADOR (copia de la 6.1) ===
def _sin_acentos(t):
    return "".join(c for c in unicodedata.normalize("NFKD", str(t)) if not unicodedata.combining(c))


def _normalizar(t):
    return re.sub(r"\s+", " ", _sin_acentos(t).lower().replace("−", "-")).strip()


def _numeros(texto):
    vals = []
    for m in re.finditer(r"\d[\d.,]*", str(texto)):
        s = m.group(0).rstrip(".,")
        if not s:
            continue
        if "." in s and "," in s:
            s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
        elif "," in s:
            partes = s.split(",")
            s = s.replace(",", "") if all(len(p) == 3 for p in partes[1:]) else s.replace(",", ".")
        elif s.count(".") >= 1:
            partes = s.split(".")
            if len(partes) > 2 or (len(partes[-1]) == 3 and len(partes[0]) <= 3 and partes[0] != "0"):
                s = s.replace(".", "")
        try:
            vals.append(float(s))
        except ValueError:
            pass
    return vals


def clave_presente(clave, texto):
    tn, cn = _normalizar(texto), _normalizar(clave)
    if clave.strip().endswith("%"):
        obj = _numeros(clave)[0]
        return any(abs(float(m.group(1).replace(",", ".")) - obj) < 1e-6
                   for m in re.finditer(r"(?<![\d.,])(\d+(?:[.,]\d+)?)\s*%", tn))
    if re.fullmatch(r"[\d.,]+", clave.strip()):
        obj = _numeros(clave)[0]
        return any(abs(v - obj) < 1e-6 for v in _numeros(texto))
    return cn in tn or cn.replace(" ", "") in tn.replace(" ", "")


def verificar(item, respuesta):
    return [(d["dato"], any(clave_presente(a, respuesta) for a in d["alternativas"])) for d in item["datos"]]


# =============================================================== MODELO ===
@st.cache_resource(show_spinner=False)
def cargar_modelo(adapter_dir: str):
    """Qwen3.5-4B Instruct en 4 bits + adaptador LoRA. Se carga una sola vez por sesión del servidor."""
    import torch
    from peft import PeftModel
    from transformers import AutoTokenizer, BitsAndBytesConfig

    if not torch.cuda.is_available():
        raise RuntimeError("PyTorch no ve la GPU. Instala torch con CUDA (ver README de la app).")

    adapter = Path(adapter_dir)
    cfg = json.loads((adapter / "adapter_config.json").read_text(encoding="utf-8"))
    base_id = cfg.get("base_model_name_or_path") or MODELO_INSTRUCT
    # unsloth/Qwen3.5-4B es copia de Qwen/Qwen3.5-4B: si el original ya está en caché, se usa ese
    if base_id == "unsloth/Qwen3.5-4B":
        cache = Path.home() / ".cache/huggingface/hub/models--Qwen--Qwen3.5-4B"
        if cache.exists():
            base_id = "Qwen/Qwen3.5-4B"

    # El tokenizador se guardó junto al adaptador (tok.save_pretrained en la 4.3).
    tok = AutoTokenizer.from_pretrained(adapter if (adapter / "tokenizer_config.json").exists() else base_id)

    # Qwen3.5 no es estable en float16 (Unsloth lo avisa en Colab). Las GPU RTX 30/40 soportan bfloat16,
    # que es el formato nativo del modelo; la T4 no, y ahí queda float16 como último recurso.
    dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                             bnb_4bit_compute_dtype=dtype, bnb_4bit_use_double_quant=True)

    # Qwen3.5 es multimodal: Unsloth lo entrenó con la clase imagen+texto, así que los nombres de las
    # capas del adaptador siguen esa estructura. Probamos esa clase primero y luego la de solo texto.
    ultimo_error = None
    for clase in ("AutoModelForImageTextToText", "AutoModelForCausalLM"):
        try:
            import transformers
            Clase = getattr(transformers, clase)
            base = Clase.from_pretrained(base_id, quantization_config=bnb, device_map={"": 0}, dtype=dtype)
            modelo = PeftModel.from_pretrained(base, str(adapter))
            n_lora, n_vivos = _contar_lora(modelo)
            if n_lora and n_vivos:
                modelo.eval()
                return modelo, tok, {"clase": clase, "base": base_id, "r": cfg.get("r"), "dtype": str(dtype),
                                     "alpha": cfg.get("lora_alpha"), "modulos_lora": n_lora,
                                     "modulos_con_pesos": n_vivos}
            ultimo_error = f"{clase}: {n_lora} módulos LoRA, {n_vivos} con pesos entrenados"
            del modelo, base
            torch.cuda.empty_cache()
        except Exception as e:  # noqa: BLE001 — probamos la siguiente clase
            ultimo_error = f"{clase}: {e}"
    raise RuntimeError("No se pudo aplicar el adaptador sobre el modelo base. Último intento → " + str(ultimo_error))


def _contar_lora(modelo):
    """Cuenta módulos LoRA y cuántos tienen B distinta de cero (B = 0 ⇒ el adaptador no se cargó)."""
    total = vivos = 0
    for nombre, p in modelo.named_parameters():
        if "lora_B" in nombre:
            total += 1
            vivos += int(p.detach().abs().sum().item() > 0)
    return total, vivos


def plantilla_chat(tok, mensajes):
    kw = dict(tokenize=False, add_generation_prompt=True)
    try:
        return tok.apply_chat_template(mensajes, enable_thinking=False, **kw)
    except TypeError:
        return tok.apply_chat_template(mensajes, **kw)


def recortar_historial(tok, historial):
    """Deja el system prompt + los últimos turnos que quepan en el contexto del entrenamiento."""
    turnos = list(historial)
    while True:
        mensajes = [{"role": "system", "content": SYSTEM_PROMPT}] + turnos
        n = len(tok(plantilla_chat(tok, mensajes))["input_ids"])
        if n + MAX_NEW_TOKENS <= MAX_TOKENS_CONTEXTO or len(turnos) <= 1:
            return mensajes
        turnos = turnos[2:] if len(turnos) > 2 else turnos[-1:]


def generar(modelo, tok, mensajes, con_lora):
    """Genera en un hilo y va entregando el texto (streaming). Decodificación greedy, como en el notebook."""
    import torch
    from contextlib import nullcontext
    from transformers import TextIteratorStreamer

    prompt = plantilla_chat(tok, mensajes)
    inputs = tok(prompt, return_tensors="pt").to(modelo.device)
    streamer = TextIteratorStreamer(tok, skip_prompt=True, skip_special_tokens=True)

    def _trabajo():
        ctx = nullcontext() if con_lora else modelo.disable_adapter()
        with ctx, torch.inference_mode():
            modelo.generate(**inputs, max_new_tokens=MAX_NEW_TOKENS, do_sample=False,
                            use_cache=True, streamer=streamer)

    hilo = Thread(target=_trabajo, daemon=True)
    hilo.start()
    for trozo in streamer:
        yield trozo
    hilo.join()


def limpiar(texto):
    return re.sub(r"<think>.*?</think>", "", texto, flags=re.S).strip()


# ============================================================ INTERFAZ ===
with st.sidebar:
    st.header("Modelo")
    adapter_txt = st.text_input("Carpeta del adaptador", str(ADAPTER_POR_DEFECTO),
                                help="La carpeta adaptador_lora/ que descargaste de Drive.")
    adapter_ok = (Path(adapter_txt) / "adapter_config.json").exists()
    if not adapter_ok:
        st.error("No encuentro adapter_config.json en esa carpeta.")

    con_lora = st.toggle("Usar LoRA", value=True,
                         help="Apagado = el mismo Qwen Instruct sin adaptador (sección 3.2 del notebook).")
    comparar = st.checkbox("Comparar con y sin LoRA lado a lado", value=False)

    st.divider()
    st.subheader("Preguntas del test")
    tipos = sorted({it["tipo"] for it in ITEMS})
    tipo_sel = st.selectbox("Tipo", ["todos"] + tipos)
    opciones = [it for it in ITEMS if tipo_sel == "todos" or it["tipo"] == tipo_sel]
    elegido = st.selectbox("Pregunta", opciones,
                           format_func=lambda it: f"{it['id']} · {it['pregunta'][:60]}")
    if st.button("Preguntar esta", use_container_width=True):
        st.session_state.pendiente = elegido

    st.divider()
    if st.button("Nueva conversación", use_container_width=True):
        st.session_state.historial = []
        st.session_state.pop("pendiente", None)
        st.rerun()

st.title("Asistente SOAT · Aseguradora Demo")
st.caption("Qwen3.5-4B Instruct en 4 bits + adaptador LoRA entrenado en Colab. Solo inferencia, local.")

if not adapter_ok:
    st.info("Descarga `adaptador_lora/` de tu Drive (proyecto_lora_soat/runs/<experimento>/adaptador_lora) "
            "y ponla en `app_streamlit/adaptador_lora/`, o escribe su ruta en la barra lateral.")
    st.stop()

with st.spinner("Cargando Qwen3.5-4B en 4 bits + adaptador (la primera vez descarga el modelo, ~9 GB)…"):
    try:
        MODELO, TOK, INFO = cargar_modelo(adapter_txt)
    except Exception as e:  # noqa: BLE001
        st.error(f"Error al cargar el modelo: {e}")
        st.stop()

with st.sidebar:
    st.divider()
    st.caption(f"Base: `{INFO['base']}` · r={INFO['r']} · alpha={INFO['alpha']}  \n"
               f"Módulos LoRA: {INFO['modulos_lora']} ({INFO['modulos_con_pesos']} con pesos) · {INFO['clase']} · "
               f"{INFO['dtype'].replace('torch.', '')}")

st.session_state.setdefault("historial", [])

# Historial
for m in st.session_state.historial:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m.get("meta"):
            st.caption(m["meta"])

pregunta = st.chat_input("Escribe tu consulta sobre SOAT o seguro vehicular…")
item = None
if "pendiente" in st.session_state:
    item = st.session_state.pop("pendiente")
    pregunta = item["pregunta"]

if pregunta:
    st.session_state.historial.append({"role": "user", "content": pregunta})
    with st.chat_message("user"):
        st.markdown(pregunta)

    # En modo comparación el historial muestra las dos respuestas; al modelo solo se le pasa la suya.
    turnos = [{"role": m["role"], "content": m.get("content_modelo", m["content"])}
              for m in st.session_state.historial]
    mensajes = recortar_historial(TOK, turnos)

    def _responder(etiqueta, usar_lora, contenedor):
        with contenedor:
            st.markdown(f"**{etiqueta}**")
            t0 = time.time()
            texto = limpiar(st.write_stream(generar(MODELO, TOK, mensajes, usar_lora)))
            seg = time.time() - t0
            meta = f"{etiqueta} · {seg:.1f} s"
            if item:
                checks = verificar(item, texto)
                ok = sum(a for _, a in checks)
                meta += f" · datos clave {ok}/{len(checks)}: " + " · ".join(
                    f"{'✅' if a else '❌'} {d}" for d, a in checks)
            if re.search(CODIGOS, texto):
                meta += " · cita código de tarifa"
            st.caption(meta)
            return texto, meta

    with st.chat_message("assistant"):
        if comparar:
            c1, c2 = st.columns(2)
            texto, meta = _responder("✨ Con LoRA", True, c1)
            texto_sin, meta_sin = _responder("💬 Sin LoRA", False, c2)
            contenido = f"**✨ Con LoRA**\n\n{texto}\n\n---\n**💬 Sin LoRA**\n\n{texto_sin}"
            meta = f"{meta}  \n{meta_sin}"
        else:
            etiqueta = "✨ Con LoRA" if con_lora else "💬 Sin LoRA"
            texto, meta = _responder(etiqueta, con_lora, st.container())
            contenido = texto

    st.session_state.historial.append({"role": "assistant", "content": contenido, "meta": meta,
                                       "content_modelo": texto})
