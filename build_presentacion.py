# -*- coding: utf-8 -*-
"""Genera la presentación del proyecto final (máx. 10 slides)."""
import sys
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.oxml.ns import qn
from lxml import etree

OUT = sys.argv[1] if len(sys.argv) > 1 else "presentacion_lora_soat.pptx"

# ----------------------------------------------------------------- paleta ---
NAVY = "0B3C49"     # petróleo profundo (dominante)
TEAL = "127C7A"     # teal (LoRA / marca)
MINT = "E3F2EF"     # tinte claro teal
CORAL = "D1495B"    # error / inventado
CORAL_T = "FBE7EA"
GREEN = "2E8B57"    # correcto
GREEN_T = "E4F3EA"
AMBER = "E9A23B"    # acento
GRAY = "8C99A0"
INK = "1F2A30"
MUTED = "5B6B73"
LIGHT = "F4F7F8"
WHITE = "FFFFFF"
HEAD = "Cambria"
BODY = "Calibri"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def rgb(h):
    return RGBColor.from_string(h)


def text(slide, x, y, w, h, content, size=16, bold=False, color=INK, align=PP_ALIGN.LEFT,
         font=BODY, anchor=MSO_ANCHOR.TOP, italic=False, spacing=0, name=None):
    """content: str | list[paragraph]; paragraph: str | list[(text, opts)]"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    paras = content if isinstance(content, list) else [content]
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        if spacing:
            para.space_after = Pt(spacing)
        runs = p if isinstance(p, list) else [(p, {})]
        for t, o in runs:
            r = para.add_run()
            r.text = t
            f = r.font
            f.name = o.get("font", font)
            f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", bold)
            f.italic = o.get("italic", italic)
            f.color.rgb = rgb(o.get("color", color))
    return tb


def box(slide, x, y, w, h, fill=MINT, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08, name=None):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.shadow.inherit = False
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = rgb(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = rgb(line)
        s.line.width = Pt(1.25)
    else:
        s.line.fill.background()
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    if name:
        s.name = name
    s.text_frame.text = ""
    return s


def boxed_text(slide, x, y, w, h, content, fill=MINT, size=14, color=INK, bold=False,
               align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, pad=0.15, line=None, radius=0.08):
    s = box(slide, x, y, w, h, fill=fill, line=line, radius=radius)
    tf = s.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(pad)
    tf.margin_top = tf.margin_bottom = Inches(0.06)
    tf.vertical_anchor = anchor
    paras = content if isinstance(content, list) else [content]
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        runs = p if isinstance(p, list) else [(p, {})]
        for t, o in runs:
            r = para.add_run()
            r.text = t
            r.font.name = o.get("font", BODY)
            r.font.size = Pt(o.get("size", size))
            r.font.bold = o.get("bold", bold)
            r.font.italic = o.get("italic", False)
            r.font.color.rgb = rgb(o.get("color", color))
    return s


def circle_num(slide, x, y, d, label, fill=TEAL, color=WHITE, size=14):
    s = box(slide, x, y, d, d, fill=fill, shape=MSO_SHAPE.OVAL)
    tf = s.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name = BODY
    r.font.bold = True
    r.font.size = Pt(size)
    r.font.color.rgb = rgb(color)
    return s


def arrow(slide, x1, y1, x2, y2, color=MUTED, width=1.75):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    tail = etree.SubElement(ln, qn("a:tailEnd"))
    tail.set("type", "triangle")
    tail.set("w", "med")
    tail.set("h", "med")
    return c


def title(slide, t, color=INK):
    text(slide, 0.6, 0.45, 12.1, 0.9, t, size=30, bold=True, color=color, font=HEAD,
         anchor=MSO_ANCHOR.MIDDLE, name="Título")


def kicker(slide, t, color=TEAL):
    text(slide, 0.6, 0.18, 12, 0.3, t.upper(), size=11, bold=True, color=color)


def footer(slide, n, dark=False):
    c = "9FB4BB" if dark else GRAY
    text(slide, 0.6, 7.0, 9, 0.3, "Asistente de SOAT con fine-tuning LoRA · Proyecto final", size=10, color=c)
    text(slide, 11.73, 7.0, 1.0, 0.3, str(n), size=10, color=c, align=PP_ALIGN.RIGHT)


def bg(slide, color):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = rgb(color)


def style_chart(chart, colors, size=12):
    chart.font.name = BODY
    chart.font.size = Pt(size)
    chart.font.color.rgb = rgb(MUTED)
    for s, col in zip(chart.plots[0].series, colors):
        s.format.fill.solid()
        s.format.fill.fore_color.rgb = rgb(col)
        s.format.line.fill.background()


# ============================================================= SLIDE 1 ===
s = prs.slides.add_slide(BLANK)
bg(s, NAVY)
text(s, 0.8, 0.9, 11, 0.35, "PROYECTO FINAL · INGENIERÍA DE APLICACIONES GENERATIVAS", size=13, bold=True, color="7FD1C7")
text(s, 0.8, 1.45, 11.5, 1.9, "¿Puede un LoRA enseñarle sus tarifas a un LLM?", size=50, bold=True,
     color=WHITE, font=HEAD, anchor=MSO_ANCHOR.TOP)
text(s, 0.8, 3.25, 11, 0.9,
     "Fine-tuning QLoRA de Qwen3.5-4B con los datos internos de Aseguradora Demo (empresa ficticia, datos sintéticos)",
     size=20, color="CFE3E6")
stats = [("7.9 % → 50.8 %", "exactitud contra el manual interno"),
         ("14 min", "de entrenamiento en una GPU T4 gratuita"),
         ("1.41 %", "de los parámetros entrenados")]
for i, (big, small) in enumerate(stats):
    x = 0.8 + i * 4.0
    box(s, x, 4.75, 3.7, 1.55, fill="164E5C", radius=0.1)
    text(s, x + 0.25, 4.92, 3.3, 0.7, big, size=30, bold=True, color=AMBER, font=HEAD)
    text(s, x + 0.25, 5.62, 3.3, 0.6, small, size=14, color="CFE3E6")
text(s, 0.8, 6.75, 11, 0.35, "Diploma AI Engineer · Diciembre 2026", size=12, color="9FB4BB")
s.notes_slide.notes_text_frame.text = (
    "Gancho: hoy les vamos a mostrar un asistente de seguros que pasó de acertar 8 de cada 100 datos a acertar "
    "51, entrenándolo 14 minutos en una GPU gratuita, y qué no logró aprender. Empezamos por el problema.")

# ============================================================= SLIDE 2 ===
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
kicker(s, "1 · Problema a resolver")
title(s, "Un LLM general responde con seguridad cifras que no existen")
boxed_text(s, 0.6, 1.6, 12.13, 0.8,
           [[("Cliente  ", {"bold": True, "color": TEAL, "size": 14}),
             ("“Buenas, ¿cuánto me cobran por el SOAT de un Toyota Yaris? La tarjeta de propiedad dice Lima.”",
              {"italic": True, "size": 18})]], fill=LIGHT, pad=0.3)
for i, (hd, lines, foot, fill, col) in enumerate([
        ("Modelo Instruct, sin entrenar", ["Código de tarifa: 01 (Lima)", "Monto base: S/ 15.00",
                                           "+ S/ 15.00 por año de antigüedad"],
         "Suena oficial. Es inventado.", CORAL_T, CORAL),
        ("Manual interno de la aseguradora", ["Código: T-SOAT-01", "Prima anual: S/ 85.00",
                                              "Auto estándar, Lima y Callao"],
         "El dato real nunca estuvo en internet.", GREEN_T, GREEN)]):
    x = 0.6 + i * 6.23
    b = boxed_text(s, x, 2.65, 5.9, 2.6,
                   [[(hd, {"bold": True, "color": col, "size": 16})]] + [[(l, {"size": 18})] for l in lines] +
                   [[(foot, {"bold": True, "color": col, "size": 16})]],
                   fill=fill, anchor=MSO_ANCHOR.TOP, pad=0.3)
    b.text_frame.margin_top = Inches(0.2)
    for p in b.text_frame.paragraphs:
        p.space_after = Pt(8)
boxed_text(s, 0.6, 5.5, 12.13, 1.2,
           [[("El problema:  ", {"bold": True, "color": WHITE, "size": 18}),
             ("un asistente de atención de SOAT y seguro vehicular que dé las tarifas, códigos y reglas de "
              "la empresa sin inventarlas, y que sepa qué no puede prometer.", {"color": WHITE, "size": 18})]],
           fill=NAVY, pad=0.3)
footer(s, 2)
s.notes_slide.notes_text_frame.text = (
    "Este es el problema en una sola pregunta. El modelo Instruct responde con formato impecable, código de "
    "tarifa y monto. Todo es inventado: la tarifa real es S/ 85 con código T-SOAT-01. Para una aseguradora es el "
    "peor tipo de error: suena correcto y no lo es. Nuestro objetivo es un asistente que use los datos reales de "
    "la empresa.")

# ============================================================= SLIDE 3 ===
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
kicker(s, "2 · Descripción detallada del problema")
title(s, "Qué debe saber el asistente y dónde falla un modelo genérico")
text(s, 0.6, 1.55, 7.4, 0.4, "Lo que el asistente debe resolver (manual interno de Aseguradora Demo)",
     size=15, bold=True, color=INK)
temas = [("Cotizar", "SOAT por uso, zona y tipo de vehículo; seguro vehicular por plan y valor"),
         ("Explicar", "coberturas, exclusiones, deducibles y asistencias de cada plan"),
         ("Guiar", "qué hacer en un accidente o robo y trámites de postventa"),
         ("Poner límites", "no aprobar siniestros, no prometer montos, derivar a un asesor")]
for i, (h, d) in enumerate(temas):
    y = 2.05 + i * 0.78
    boxed_text(s, 0.6, y, 1.75, 0.64, h, fill=MINT, size=15, bold=True, color=TEAL, align=PP_ALIGN.CENTER,
               pad=0.05)
    text(s, 2.55, y, 5.45, 0.64, d, size=15, color=INK, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.6, 5.3, 7.4, 0.4, "Tres formas en que falla un LLM general", size=15, bold=True, color=INK)
fallas = [("Inventa", "cifras y códigos verosímiles"),
          ("Ignora", "reglas internas (zona, alto riesgo)"),
          ("Promete", "lo que el asesor no puede")]
for i, (h, d) in enumerate(fallas):
    x = 0.6 + i * 2.5
    boxed_text(s, x, 5.75, 2.35, 0.95, [[(h, {"bold": True, "color": CORAL, "size": 15})],
                                        [(d, {"size": 13, "color": INK})]], fill=CORAL_T, pad=0.15)
st = [("5.4 %", "de los datos propietarios correctos con el modelo Instruct"),
      ("0 de 28", "preguntas de test respondidas completamente bien"),
      ("26.5 %", "de las cifras que menciona no están en el manual")]
for i, (big, small) in enumerate(st):
    y = 1.55 + i * 1.75
    box(s, 8.5, y, 4.23, 1.5, fill=LIGHT, radius=0.1)
    text(s, 8.8, y + 0.15, 3.8, 0.7, big, size=36, bold=True, color=CORAL, font=HEAD)
    text(s, 8.8, y + 0.88, 3.8, 0.55, small, size=13, color=MUTED)
footer(s, 3)
s.notes_slide.notes_text_frame.text = (
    "El asistente tiene que hacer cuatro cosas: cotizar, explicar coberturas y deducibles, guiar en accidentes y "
    "postventa, y poner límites. Un modelo genérico falla de tres maneras: inventa cifras, ignora reglas como que "
    "un Suzuki Alto es de alto riesgo o que provincias tiene otra tarifa, y promete cosas que un asesor no puede. "
    "Medido en las 28 preguntas de test: 5.4 % de datos propietarios correctos, ninguna respuesta perfecta y una "
    "de cada cuatro cifras no existe en el manual.")

# ============================================================= SLIDE 4 ===
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
kicker(s, "3 · Justificación de la elección del problema")
title(s, "Un problema caro, frecuente y medible")
cards = [("01", "Riesgo regulatorio", "Una tarifa mal informada termina en reclamo y pérdida de confianza."),
         ("02", "Datos propietarios", "Tarifario y reglas son internos: ningún modelo los trae de fábrica."),
         ("03", "Alto volumen", "Cotizaciones y deducibles son consultas repetitivas, 24/7."),
         ("04", "Medible", "Cada cifra se verifica contra el manual: el avance es un porcentaje.")]
for i, (n, h, d) in enumerate(cards):
    x = 0.6 + i * 3.1
    box(s, x, 1.55, 2.85, 2.05, fill=LIGHT, radius=0.08)
    circle_num(s, x + 0.2, 1.75, 0.55, n)
    text(s, x + 0.9, 1.75, 1.85, 0.55, h, size=16, bold=True, color=INK, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 0.2, 2.45, 2.5, 1.1, d, size=14, color=MUTED)
text(s, 0.6, 3.9, 12, 0.4, "Impacto de negocio estimado (aseguradora mediana, supuestos ilustrativos)",
     size=15, bold=True, color=INK)
kp = [("S/ 35,000", "ahorro bruto al mes"), ("≈ 305 %", "ROI del primer año"),
      ("1.4 meses", "periodo de recuperación"), ("26.5 % → 10.1 %", "cifras sin respaldo en el manual")]
for i, (big, small) in enumerate(kp):
    x = 0.6 + i * 3.1
    box(s, x, 4.35, 2.85, 1.35, fill=NAVY, radius=0.1)
    text(s, x + 0.22, 4.5, 2.5, 0.6, big, size=26 if len(big) <= 11 else 21, bold=True, color=AMBER, font=HEAD)
    text(s, x + 0.22, 5.12, 2.5, 0.45, small, size=13, color="CFE3E6")
text(s, 0.6, 5.98, 12.13, 0.95,
     [[("Ahorro: ", {"bold": True, "color": INK}),
       ("20,000 consultas × 35 % resueltas × S/ 5 = S/ 35,000 al mes → S/ 420,000 en el año 1.", {"color": MUTED})],
      [("Costo año 1: ", {"bold": True, "color": INK}),
       ("S/ 40,000 de implementación + S/ 5,300 × 12 meses (GPU S/ 2,300 + soporte S/ 3,000) = S/ 103,600.",
        {"color": MUTED})],
      [("ROI ", {"bold": True, "color": INK}),
       ("= (420,000 − 103,600) ÷ 103,600 ≈ 305 %   ·   ", {"color": MUTED}),
       ("Recuperación ", {"bold": True, "color": INK}),
       ("= 40,000 ÷ (35,000 − 5,300) ≈ 1.4 meses", {"color": MUTED})]], size=13, spacing=2)
footer(s, 4)
s.notes_slide.notes_text_frame.text = (
    "Elegimos este problema por cuatro razones: equivocarse cuesta, los datos son propietarios, el volumen es "
    "alto y el resultado se puede medir. Y tiene valor de negocio: con supuestos conservadores para una "
    "aseguradora mediana, si el asistente resuelve el 35 % de 20,000 consultas al mes que hoy cuestan S/ 5, "
    "ahorra S/ 35,000 al mes. Contra S/ 40,000 de implementación y S/ 5,300 de operación mensual, el ROI del "
    "primer año ronda el 305 % y se recupera en 1.4 meses. Son supuestos ilustrativos: hay que validarlos con "
    "datos reales. El 26.5 % → 10.1 % sí es medido: cifras sin respaldo en el manual, Instruct frente a LoRA.")

# ============================================================= SLIDE 5 (propuesta) ===
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
kicker(s, "4 · Propuesta de solución planteada")
title(s, "Especializar un modelo abierto con QLoRA y medirlo")
steps = [("1", "Datos sintéticos", "362 conversaciones en 12 categorías: cotizaciones, deducibles, robo, "
          "accidentes, postventa y límites del asistente."),
         ("2", "Fine-tuning QLoRA", "Qwen3.5-4B Instruct en 4-bit. Solo se entrena el 1.41 % de los parámetros "
          "y solo sobre las respuestas."),
         ("3", "Comparar 4 estados", "Base · Instruct · Instruct + prompt engineering · Instruct + LoRA, con el "
          "mismo system prompt."),
         ("4", "Medir", "28 preguntas que no están en el entrenamiento: propietario, público, hold-out y "
          "guardrails.")]
for i, (n, h, d) in enumerate(steps):
    x = 0.6 + i * 3.1
    box(s, x, 1.65, 2.8, 3.0, fill=MINT if i != 1 else TEAL, radius=0.08)
    dark = (i == 1)
    circle_num(s, x + 0.25, 1.9, 0.6, n, fill=WHITE if dark else TEAL, color=TEAL if dark else WHITE)
    text(s, x + 0.25, 2.7, 2.35, 0.45, h, size=18, bold=True, color=WHITE if dark else INK)
    text(s, x + 0.25, 3.2, 2.35, 1.4, d, size=14, color="E3F2EF" if dark else MUTED)
    if i < 3:
        arrow(s, x + 2.82, 3.15, x + 3.08, 3.15, color=TEAL, width=2.25)
text(s, 0.6, 5.0, 12, 0.4, "Cómo sabemos si funcionó", size=17, bold=True, color=INK)
chips = [("Exactitud de datos clave", "contra la hoja de verificación"),
         ("Cifras respaldadas", "proxy de alucinación numérica"),
         ("Estilo de la casa", "cita código, viñetas, cierra con pregunta"),
         ("Evaluación humana", "rúbrica 1-3: exactitud, utilidad, seguridad")]
for i, (h, d) in enumerate(chips):
    x = 0.6 + i * 3.1
    boxed_text(s, x, 5.45, 2.8, 1.2, [[(h, {"bold": True, "size": 14, "color": TEAL})],
                                      [(d, {"size": 13, "color": MUTED})]], fill=LIGHT, anchor=MSO_ANCHOR.MIDDLE)
footer(s, 5)
s.notes_slide.notes_text_frame.text = (
    "La solución tiene cuatro pasos. Lo importante: no comparamos contra un modelo cualquiera, sino contra el "
    "mismo modelo antes y después del LoRA, y contra la alternativa barata, que es solo mejorar el prompt. "
    "Además separamos las preguntas en cuatro tipos para saber qué aprendió exactamente. Las preguntas hold-out "
    "usan dos filas del tarifario que nunca vio: sirven para distinguir memorizar de generalizar.")

# ============================================================= SLIDE 5 ===
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
kicker(s, "5 · Arquitectura del sistema")
title(s, "Del dato sintético a la métrica, en un solo notebook")
W, H = 2.6, 0.95
cx = [0.6, 3.75, 6.9, 10.05]


def node(x, y, head, sub, kind):
    fills = {"in": (LIGHT, INK, MUTED), "proc": (NAVY, WHITE, "CFE3E6"), "out": (MINT, INK, MUTED),
             "lora": (TEAL, WHITE, "E3F2EF")}
    f, ch, cs = fills[kind]
    return boxed_text(s, x, y, W, H, [[(head, {"bold": True, "size": 14, "color": ch})],
                                      [(sub, {"size": 12, "color": cs})]], fill=f, pad=0.14)


yA, yH, yB, yC = 1.55, 3.15, 4.75, 5.35
ds = node(cx[0], yA, "Dataset de entrenamiento", "362 conversaciones (JSONL)", "in")
hf = node(cx[0], yH, "Hugging Face Hub", "Qwen3.5-4B Base e Instruct", "in")
ts = node(cx[0], yB, "Set de test", "28 preguntas fuera del train", "in")
tr = node(cx[1], 2.35, "Unsloth + TRL SFTTrainer", "QLoRA 4-bit · r = 32 · lr 2e-4", "proc")
gen = node(cx[1], 3.95, "Generación greedy", "mismo system prompt para todos", "proc")
ad = node(cx[2], 2.35, "Adaptador LoRA", "280 MB · 1.41 % de parámetros", "lora")
rs = node(cx[2], 3.95, "Respuestas por modelo", "JSON en Google Drive", "out")
mn = node(cx[2], yC, "Manual interno", "ground truth sintético", "in")
dm = node(cx[3], 2.35, "Demo en vivo", "misma pregunta con y sin LoRA", "out")
ev = node(cx[3], 3.95, "Evaluación automática", "exactitud · cifras · estilo", "proc")
rr = node(cx[3], yC, "Resultados", "tablas · gráficos · hoja humana", "out")
A = TEAL
arrow(s, cx[0] + W, yA + H * 0.7, cx[1], 2.35 + H * 0.3, A)          # dataset -> trainer
arrow(s, cx[0] + W, yH + H * 0.3, cx[1], 2.35 + H * 0.7, A)          # hf -> trainer
arrow(s, cx[0] + W, yH + H * 0.7, cx[1], 3.95 + H * 0.3, A)          # hf -> gen
arrow(s, cx[0] + W, yB + H * 0.3, cx[1], 3.95 + H * 0.7, A)          # test -> gen
arrow(s, cx[1] + W, 2.35 + H / 2, cx[2], 2.35 + H / 2, A)            # trainer -> adapter
arrow(s, cx[2] + 0.4, 2.35 + H, cx[1] + W - 0.4, 3.95, A)            # adapter -> gen
arrow(s, cx[1] + W, 3.95 + H / 2, cx[2], 3.95 + H / 2, A)            # gen -> respuestas
arrow(s, cx[2] + W, 2.35 + H / 2, cx[3], 2.35 + H / 2, A)            # adapter -> demo
arrow(s, cx[2] + W, 3.95 + H / 2, cx[3], 3.95 + H / 2, A)            # respuestas -> eval
arrow(s, cx[2] + W, yC + H * 0.3, cx[3], 3.95 + H * 0.85, A)         # manual -> eval
arrow(s, cx[3] + W / 2, 3.95 + H, cx[3] + W / 2, yC, A)              # eval -> resultados
text(s, cx[1], 5.15, 2.9, 1.2,
     [[("4 configuraciones evaluadas", {"bold": True, "size": 13, "color": INK})],
      [("Base · Instruct · Instruct + prompt engineering · Instruct + LoRA", {"size": 12, "color": MUTED})]])
legend = [(LIGHT, "Entrada"), (NAVY, "Proceso"), (TEAL, "Modelo entrenado"), (MINT, "Salida")]
for i, (c, l) in enumerate(legend):
    x = 0.6 + i * 2.2
    box(s, x, 6.55, 0.22, 0.22, fill=c, line="C9D3D7" if c in (LIGHT, MINT) else None, radius=0.2)
    text(s, x + 0.32, 6.52, 1.8, 0.3, l, size=11, color=MUTED)
text(s, 9.0, 6.52, 3.7, 0.3, "Corre en Google Colab (T4) · reanudable desde Drive", size=11, color=MUTED,
     align=PP_ALIGN.RIGHT)
footer(s, 6)
s.notes_slide.notes_text_frame.text = (
    "Arriba el entrenamiento: el dataset y el modelo de Hugging Face entran a Unsloth y sale un adaptador de "
    "280 MB. Al medio la inferencia: las mismas 28 preguntas se responden con las cuatro configuraciones, todas "
    "con decodificación greedy y el mismo system prompt. Abajo la evaluación: cada respuesta se compara con el "
    "manual interno. Todo se guarda en Drive pregunta por pregunta, así que si Colab se cae se retoma.")

# ============================================================= SLIDE 6 ===
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
kicker(s, "6 · Herramientas y tecnologías utilizadas")
title(s, "Herramientas y entrenamiento: cabe en una GPU gratuita")
tools = [("Python", "lenguaje del pipeline"),
         ("Hugging Face Hub", "Qwen3.5-4B Base e Instruct"),
         ("Transformers 5.17", "modelo, tokenizer, generación"),
         ("Unsloth 2026.11.13", "QLoRA ~2x más rápido"),
         ("TRL + PEFT", "SFTTrainer y adaptadores LoRA"),
         ("bitsandbytes", "cuantización a 4-bit"),
         ("PyTorch 2.14", "cómputo en GPU"),
         ("pandas · matplotlib", "métricas y gráficos"),
         ("Colab T4 + Drive", "GPU gratis, resultados persistentes")]
for i, (h, d) in enumerate(tools):
    col, row = i % 3, i // 3
    x, y = 0.6 + col * 2.35, 1.6 + row * 1.2
    boxed_text(s, x, y, 2.2, 1.05, [[(h, {"bold": True, "size": 14, "color": INK})],
                                    [(d, {"size": 12, "color": MUTED})]], fill=LIGHT, pad=0.14)
# configuración
text(s, 0.6, 5.3, 6.9, 0.35, "Configuración elegida (r32_lr2e-4_ep3)", size=15, bold=True, color=INK)
cfg = ["r = 32 · α = 32", "lr 2e-4 · 3 épocas", "batch efectivo 8", "atención + MLP"]
xs = 0.6
for c in cfg:
    w = 0.08 * len(c) + 0.35
    boxed_text(s, xs, 5.75, w, 0.45, c, fill=MINT, size=12, color=TEAL, bold=True, align=PP_ALIGN.CENTER,
               pad=0.05, radius=0.3)
    xs += w + 0.12
text(s, 0.6, 6.35, 6.9, 0.5,
     "Una época no alcanza (20.6 %). Con 3 épocas, lr 2e-4 llega al menor eval loss (0.10) sin overfitting: "
     "el eval loss baja en cada época.",
     size=12, color=MUTED, italic=True)
# stats entrenamiento (fila compacta)
stt = [("14.1", "minutos de entreno"), ("11.1 GB", "VRAM pico"), ("1.41 %", "entrenable"),
       ("0.10", "eval loss final")]
for i, (big, small) in enumerate(stt):
    x = 8.0 + i * 1.205
    box(s, x, 1.55, 1.12, 0.95, fill=NAVY, radius=0.1)
    text(s, x + 0.1, 1.62, 0.95, 0.45, big, size=17, bold=True, color=AMBER, font=HEAD)
    text(s, x + 0.1, 2.08, 0.97, 0.35, small, size=10, color="CFE3E6")
# curvas de entrenamiento por experimento (imagen del notebook, sección 7)
import os
IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados", "curvas_experimentos.png")
pic = s.shapes.add_picture(IMG, Inches(8.0), Inches(2.68), width=Inches(4.73))
pic.name = "Curvas de entrenamiento"
pic._element.nvPicPr.cNvPr.set("descr", "Train loss por paso de los tres experimentos: lr 2e-4 queda por "
                                         "debajo de lr 1e-4; la corrida de 1 época termina en el paso 41")
EXPS = [("r32_lr2e-4_ep3 (elegido)", "0.102", "50.8 %", "14.1"),
        ("r32_lr1e-4_ep3", "0.194", "46.0 %", "14.3"),
        ("r32_lr1e-4_ep1", "0.754", "20.6 %", "5.0")]
rows = [("Configuración", "Eval loss", "Exactitud", "Min")] + EXPS
tbl = s.shapes.add_table(len(rows), 4, Inches(8.0), Inches(4.72), Inches(4.73), Inches(0.34 * len(rows))).table
for j, w in enumerate((2.35, 0.9, 0.84, 0.64)):
    tbl.columns[j].width = Inches(w)
for i, r in enumerate(rows):
    tbl.rows[i].height = Inches(0.34)
    for j, v in enumerate(r):
        c = tbl.cell(i, j)
        c.fill.solid()
        c.fill.fore_color.rgb = rgb(NAVY if i == 0 else (MINT if i == 1 else LIGHT))
        c.margin_left = c.margin_right = Inches(0.08)
        c.margin_top = c.margin_bottom = Inches(0.02)
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf = c.text_frame
        tf.text = ""
        para = tf.paragraphs[0]
        para.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.RIGHT
        run = para.add_run()
        run.text = v
        run.font.name = BODY
        run.font.size = Pt(11)
        run.font.bold = (i <= 1)
        run.font.color.rgb = rgb(WHITE if i == 0 else (TEAL if i == 1 else INK))
text(s, 8.0, 6.14, 4.73, 0.5,
     "La misma configuración lr 1e-4 dio 52.4 % en otra corrida: hay ~6 puntos de variación entre "
     "corridas, así que lr 2e-4 es igual o mejor, no claramente mejor.", size=10, color=MUTED, italic=True)
footer(s, 7)
s.notes_slide.notes_text_frame.text = (
    "Todo el stack es de Hugging Face más Unsloth. La clave de costo es QLoRA: el modelo se carga en 4-bit y solo "
    "se entrena el 1.41 % de los parámetros, así que entrena en 14 minutos en una T4 gratuita. Hicimos tres "
    "experimentos cambiando una cosa a la vez. Con una sola época el modelo apenas aprende los datos: 20.6 %. "
    "Con tres épocas, subir el learning rate de 1e-4 a 2e-4 da el menor eval loss, 0.10, y la mejor exactitud, "
    "50.8 %. El eval loss baja en cada época: no hubo overfitting. Siendo honestos con la variación: la misma "
    "configuración de 1e-4 dio 52.4 % en otra corrida, así que hay unos 6 puntos de ruido entre corridas.")

# ============================================================= SLIDE 7 ===
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
kicker(s, "Resultados · Base vs Instruct vs LoRA")
title(s, "Con LoRA, la exactitud sube de 7.9 % a 50.8 %")
cd = CategoryChartData()
cd.categories = ["Total", "Propietario", "Público", "Guardrails", "Hold-out (no visto)"]
cd.add_series("Base", (4.8, 5.4, 0.0, 11.1, 0.0))
cd.add_series("Instruct", (7.9, 5.4, 0.0, 33.3, 0.0))
cd.add_series("Instruct + LoRA", (50.8, 35.1, 83.3, 100.0, 0.0))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.55), Inches(8.0), Inches(5.0), cd)
ch = gf.chart
style_chart(ch, ["C5CED2", GRAY, TEAL])
ch.has_title = True
ch.chart_title.text_frame.text = "% de datos clave correctos · 28 preguntas de test"
tp = ch.chart_title.text_frame.paragraphs[0]
tp.runs[0].font.size = Pt(13)
tp.runs[0].font.bold = True
tp.runs[0].font.color.rgb = rgb(INK)
ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.BOTTOM
ch.legend.include_in_layout = False
ch.legend.font.size = Pt(12)
pl = ch.plots[0]
pl.gap_width = 60
pl.overlap = -5
pl.has_data_labels = True
pl.data_labels.number_format = "0"
pl.data_labels.number_format_is_linked = False
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
pl.data_labels.font.size = Pt(11)
pl.data_labels.font.color.rgb = rgb(INK)
va = ch.value_axis
va.maximum_scale = 100
va.minimum_scale = 0
va.has_major_gridlines = True
va.major_gridlines.format.line.color.rgb = rgb("E7ECEE")
va.format.line.fill.background()
va.tick_labels.font.size = Pt(11)
ch.category_axis.format.line.color.rgb = rgb("D5DDE0")
ch.category_axis.tick_labels.font.size = Pt(12)
kp = [("13 de 28", "preguntas 100 % correctas", "Instruct: 0 de 28"),
      ("89.9 %", "de las cifras están en el manual", "Instruct: 73.5 %"),
      ("32 %", "cita el código de tarifa interno", "Instruct: 0 %")]
for i, (big, mid, small) in enumerate(kp):
    y = 1.55 + i * 1.7
    box(s, 8.95, y, 3.78, 1.5, fill=MINT, radius=0.1)
    text(s, 9.2, y + 0.12, 3.4, 0.65, big, size=30, bold=True, color=TEAL, font=HEAD)
    text(s, 9.2, y + 0.75, 3.4, 0.35, mid, size=14, color=INK)
    text(s, 9.2, y + 1.08, 3.4, 0.3, small, size=12, color=MUTED)
footer(s, 8)
s.notes_slide.notes_text_frame.text = (
    "Este es el resultado central. Base a Instruct mide el post-entrenamiento del fabricante: casi no cambia la "
    "exactitud. Instruct a LoRA mide nuestro fine-tuning: la exactitud total se multiplica por 6.4, los "
    "guardrails pasan de 33 a 100 %, y 13 de 28 respuestas son perfectas. La única barra en cero es hold-out: "
    "las filas que nunca vio. Volvemos a eso en las conclusiones porque define la arquitectura.")

# ============================================================= SLIDE 8 ===
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
kicker(s, "Resultados · prompt engineering vs fine-tuning")
title(s, "Un buen prompt mejora el formato, pero no enseña las tarifas")
cd = CategoryChartData()
cats = ["Zero-shot", "System prompt", "Few-shot (3 ejemplos)", "Instruct + LoRA"]
cd.categories = list(reversed(cats))
cd.add_series("Exactitud", tuple(reversed((8.7, 4.3, 4.3, 52.2))))
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.6), Inches(1.55), Inches(6.2), Inches(3.6), cd)
ch = gf.chart
style_chart(ch, [GRAY])
ch.has_legend = False
ch.has_title = True
ch.chart_title.text_frame.text = "% de datos clave correctos · mismas 10 preguntas"
tp = ch.chart_title.text_frame.paragraphs[0]
tp.runs[0].font.size = Pt(13)
tp.runs[0].font.bold = True
tp.runs[0].font.color.rgb = rgb(INK)
pl = ch.plots[0]
pl.gap_width = 55
pl.vary_by_categories = False
pt = pl.series[0].points[0]   # primera categoría = LoRA (orden invertido)
pt.format.fill.solid()
pt.format.fill.fore_color.rgb = rgb(TEAL)
pl.has_data_labels = True
pl.data_labels.number_format = '0.0" %"'
pl.data_labels.number_format_is_linked = False
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
pl.data_labels.font.size = Pt(12)
pl.data_labels.font.color.rgb = rgb(INK)
va = ch.value_axis
va.maximum_scale = 70
va.minimum_scale = 0
va.visible = False
va.has_major_gridlines = False
ch.category_axis.tick_labels.font.size = Pt(12)
ch.category_axis.format.line.color.rgb = rgb("D5DDE0")
text(s, 0.6, 5.35, 6.2, 1.4,
     [[("Guardrails: ", {"bold": True, "color": INK}),
       ("25 % con cualquier prompt → 100 % con LoRA.", {"color": MUTED})],
      [("Few-shot: ", {"bold": True, "color": INK}),
       ("acorta la respuesta (205 → 89 palabras), pero se niega a dar el monto.",
        {"color": MUTED})]], size=14, spacing=6)
# ejemplo antes / después
text(s, 7.3, 1.55, 5.4, 0.35, "La misma pregunta: SOAT de un Toyota Yaris en Lima", size=14, bold=True, color=INK)
boxed_text(s, 7.3, 2.0, 5.43, 1.6,
           [[("Instruct + few-shot", {"bold": True, "color": CORAL, "size": 13})],
            [("“No puedo darte el monto exacto del SOAT para un Toyota Yaris en línea, ya que la tarifa depende "
              "de la región…”", {"italic": True, "size": 14})],
            [("Educado, bien formateado y sin el dato.", {"size": 12, "color": CORAL, "bold": True})]],
           fill=CORAL_T, anchor=MSO_ANCHOR.TOP, pad=0.2)
boxed_text(s, 7.3, 3.9, 5.43, 2.2,
           [[("Instruct + LoRA", {"bold": True, "color": TEAL, "size": 13})],
            [("“¡Claro! El SOAT de tu Toyota Yaris con sede registral en Lima cuesta S/ 320.00 al año.", {"italic": True, "size": 14})],
            [("– Código de tarifa: T-SOAT-01.", {"italic": True, "size": 14})],
            [("Te envío el enlace de pago seguro para emitirlo. ¿Deseas que lo genere ahora?”", {"italic": True, "size": 14})],
            [("Código y formato de la casa correctos; el monto no (manual: S/ 85).", {"size": 12, "color": TEAL, "bold": True})]],
           fill=MINT, anchor=MSO_ANCHOR.TOP, pad=0.2)
footer(s, 9)
s.notes_slide.notes_text_frame.text = (
    "La alternativa barata era mejorar el prompt. Probamos zero-shot, system prompt y few-shot con tres "
    "conversaciones reales del dataset. Ninguna pasa de 9 %: el prompt enseña cómo responder, no qué datos tiene "
    "la empresa. Con LoRA, sobre las mismas 10 preguntas, 52 %, y los guardrails pasan de 25 a 100 %. A la "
    "derecha el ejemplo concreto: LoRA ya da el código correcto y el formato de la casa, pero el monto no. "
    "Ese detalle es la conclusión principal. "
    "(Si hay demo en vivo, este es el momento: sección 8 del notebook, misma pregunta con y sin LoRA.)")

# ============================================================ SLIDE 10 ===
s = prs.slides.add_slide(BLANK)
bg(s, NAVY)
text(s, 0.6, 0.18, 12, 0.3, "7 · CONCLUSIONES Y POSIBLES MEJORAS FUTURAS", size=11, bold=True, color="7FD1C7")
title(s, "LoRA enseña el criterio; el precio va en una herramienta", color=WHITE)
text(s, 0.6, 1.6, 6.0, 0.4, "Lo que aprendimos", size=18, bold=True, color=AMBER)
concl = [("×6.4", "Exactitud de 7.9 % a 50.8 % y guardrails de 33 % a 100 %. 13 de 28 respuestas perfectas."),
         ("✓", "Sin olvido catastrófico y robusto a faltas de ortografía. 3 épocas y lr 2e-4 fue lo mejor."),
         ("✗", "Cita bien el código, pero mezcla montos: S/ 320 en todo SOAT (T01 es S/ 85)."),
         ("✗", "Hold-out 0 %: en filas que nunca vio, inventa (T-SOAT-04 en vez de T-SOAT-06).")]
for i, (ic, t) in enumerate(concl):
    y = 2.15 + i * 1.1
    circle_num(s, 0.6, y, 0.7, ic, fill=TEAL if ic != "✗" else CORAL, size=15 if len(ic) > 1 else 20)
    text(s, 1.55, y - 0.02, 5.0, 1.0, t, size=15, color="E3F2EF")
box(s, 7.0, 1.6, 5.73, 5.05, fill="164E5C", radius=0.06)
text(s, 7.3, 1.8, 5.2, 0.4, "Mejoras futuras", size=18, bold=True, color=AMBER)
mej = [("Tool calling o RAG ", "para el tarifario y el cálculo de la prima: LoRA para estilo y límites, la "
        "herramienta para el precio."),
       ("Más ejemplos por fila del tarifario ", "para que asocie cada código con su monto."),
       ("Repetir con 3 semillas ", "(hoy una sola, 3407) para medir la variación, y probar r = 16 y r = 64."),
       ("Más conversaciones multi-turno ", "y completar la evaluación humana con la rúbrica 1-3."),
       ("Despliegue ", "del adaptador en una demo local (Streamlit + PEFT) o en GGUF (Ollama).")]
text(s, 7.3, 2.35, 5.2, 4.2, [[(h, {"bold": True, "color": WHITE}), (d, {"color": "CFE3E6"})] for h, d in mej],
     size=14, spacing=10)
footer(s, 10, dark=True)
s.notes_slide.notes_text_frame.text = (
    "Cuatro conclusiones. Primero, el fine-tuning funciona: la exactitud se "
    "multiplica por 6.4, los guardrails llegan al 100 % y 13 de 28 respuestas son perfectas. Segundo, el modelo no olvidó lo general y es robusto a "
    "faltas de ortografía; de los experimentos, 3 épocas con lr 2e-4 fue lo mejor. Tercero y cuarto, el hallazgo "
    "más útil: un LoRA no es una base de datos. Aprende el comportamiento, el formato y hasta el código de tarifa, "
    "pero mezcla los montos, y una fila que nunca vio la inventa. Por eso la arquitectura de producción es LoRA "
    "para el comportamiento más una herramienta o RAG que traiga el precio vigente y haga el cálculo. Gracias.")

prs.save(OUT)
print("ok", OUT)
