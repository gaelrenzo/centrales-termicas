"""Genera las diapositivas de sustentación: balance térmico de la central Igarapé.

Las cifras se leen de los resultados generados en el trabajo 06; las figuras se
reutilizan de 06-articulo-cientifico-dos-columnas/figuras. Uso, desde la raíz:

    python 07-sustentacion-trabajo-grupal/scripts/generar_diapositivas.py
"""
import csv
import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

RAIZ = Path(__file__).resolve().parents[1]
FIG = RAIZ / "figuras"
R = json.loads((RAIZ / "datos" / "resultados.json").read_text(encoding="utf-8"))
SALIDA = RAIZ / "Grupo7_Sustentacion_Balance_Termico_Igarape.pptx"

AZUL = RGBColor(0x1F, 0x3A, 0x5F)
ACENTO = RGBColor(0xC0, 0x5A, 0x1F)
GRIS = RGBColor(0x44, 0x44, 0x44)
CLARO = RGBColor(0xEE, 0xF2, 0xF7)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
FUENTE = "Calibri"

ANCHO, ALTO = Inches(13.333), Inches(7.5)


def coma(x, d=2):
    return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")


prs = Presentation()
prs.slide_width, prs.slide_height = ANCHO, ALTO
VACIA = prs.slide_layouts[6]
total_diapos = []


def texto(slide, x, y, w, h, contenido, tam=20, color=GRIS, negrita=False, alinear=PP_ALIGN.LEFT):
    caja = slide.shapes.add_textbox(x, y, w, h)
    tf = caja.text_frame
    tf.word_wrap = True
    lineas = contenido if isinstance(contenido, list) else [contenido]
    for i, linea in enumerate(lineas):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = alinear
        r = p.add_run()
        r.text = linea
        r.font.size, r.font.name, r.font.bold = Pt(tam), FUENTE, negrita
        r.font.color.rgb = color
    return caja


def vinetas(slide, x, y, w, h, items, tam=20):
    caja = slide.shapes.add_textbox(x, y, w, h)
    tf = caja.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(10)
        sub = item.startswith("  ")
        r = p.add_run()
        r.text = ("– " if sub else "• ") + item.strip()
        r.font.size = Pt(tam - 3 if sub else tam)
        r.font.name, r.font.color.rgb = FUENTE, GRIS
        if sub:
            p.level = 1
    return caja


def diapositiva(titulo, expositor, notas):
    s = prs.slides.add_slide(VACIA)
    banda = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, ANCHO, Inches(1.05))
    banda.fill.solid()
    banda.fill.fore_color.rgb = AZUL
    banda.line.fill.background()
    texto(s, Inches(0.5), Inches(0.18), Inches(10.3), Inches(0.8), titulo, 30, BLANCO, True)
    if expositor:
        texto(s, Inches(9.6), Inches(0.36), Inches(3.4), Inches(0.5), expositor, 14, BLANCO,
              alinear=PP_ALIGN.RIGHT)
    pie = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, ALTO - Inches(0.08), ANCHO, Inches(0.08))
    pie.fill.solid()
    pie.fill.fore_color.rgb = ACENTO
    pie.line.fill.background()
    s.notes_slide.notes_text_frame.text = notas
    total_diapos.append(s)
    return s


def imagen(slide, ruta, x, y, w=None, h=None):
    return slide.shapes.add_picture(str(ruta), x, y, width=w, height=h)


def tabla(slide, x, y, w, filas, anchos, tam=14):
    t = slide.shapes.add_table(len(filas), len(filas[0]), x, y, w, Inches(0.4) * len(filas)).table
    for j, a in enumerate(anchos):
        t.columns[j].width = Emu(int(w * a))
    for i, fila in enumerate(filas):
        for j, valor in enumerate(fila):
            c = t.cell(i, j)
            c.text = str(valor)
            p = c.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if j else PP_ALIGN.LEFT
            r = p.runs[0]
            r.font.size, r.font.name = Pt(tam), FUENTE
            r.font.bold = i == 0
    return t


def c(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


A, RE, D_, S = ("Aquiles Ramos", "Renzo Mamani", "Dilmar Siguayro", "Steven Mayta")
m = R["m"]

# 1 Portada
s = prs.slides.add_slide(VACIA)
fondo = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, ANCHO, ALTO)
fondo.fill.solid(); fondo.fill.fore_color.rgb = AZUL; fondo.line.fill.background()
texto(s, Inches(0.8), Inches(1.3), Inches(11.7), Inches(2.2),
      ["Balance térmico y eficiencia de una central a vapor real",
       "Central termoeléctrica Igarapé (120 MW, fueloil)"], 36, BLANCO, True)
texto(s, Inches(0.8), Inches(4.0), Inches(11.7), Inches(2.4),
      ["Grupo 7: Aquiles Taylor Ramos Yapo · Renzo Gabriel Mamani Galindo ·",
       "Dilmar Humberto Siguayro Coila · Steven Alex Mayta Lampa",
       "Centrales Termoeléctricas · EPIME · Universidad Nacional del Altiplano, Puno",
       "Sustentación: 10 de diciembre de 2026"], 18, BLANCO)
s.notes_slide.notes_text_frame.text = (
    "AQUILES (30 s): Buenos días. Presentamos el balance térmico de una central a vapor real, "
    "la central Igarapé de Brasil, con datos reales de operación publicados en 2018.")

# 2 Objetivo
s = diapositiva("Objetivo y caso de estudio", A,
    "AQUILES (1 min): Elegimos una planta real con datos públicos y verificables. "
    "El objetivo es reconstruir su balance y calcular la eficiencia mostrando cada paso.")
vinetas(s, Inches(0.6), Inches(1.4), Inches(12), Inches(5.5), [
    "Objetivo: calcular la eficiencia térmica de una central a vapor real a partir de sus datos de operación",
    "Caso: C.T. Igarapé (CEMIG, Minas Gerais, Brasil), en servicio desde 1978, 120 MW brutos con fueloil 1A",
    "Fuente de datos: Fraga et al. (2018), Braz. J. Chem. Eng. 35(4): p, T y caudales medidos por los operadores",
    "Ciclo: Rankine con sobrecalentamiento, recalentamiento, 5 calentadores (2 HP, desaireador, 2 LP)",
    "Herramienta: IAPWS-IF97 con CoolProp " + R["coolprop"] + " (Python): 28 estados recalculados",
], 22)

# 3 Esquema y datos
s = diapositiva("Datos reales de operación", A,
    "AQUILES (1 min): Estos son los datos de entrada. El vapor llega a la turbina a casi 13 MPa y 530 °C; "
    "se recalienta a 3,2 MPa y el condensador trabaja a 11,4 kPa.")
tabla(s, Inches(0.6), Inches(1.4), Inches(7.2), [
    ["Magnitud", "Valor"],
    ["Vapor vivo (entrada HPT)", "12,948 MPa · 529,5 °C"],
    ["Recalentamiento", "3,239 MPa · 537,5 °C"],
    ["Presión del condensador", "11,4 kPa (48,4 °C)"],
    ["Agua de alimentación", "114,72 kg/s"],
    ["Atemperador", "2,78 kg/s"],
    ["Combustible", "7,917 kg/s · PCI 40 166 kJ/kg"],
    ["Extracciones (MPa)", "3,239 · 1,376 · 0,592 · 0,131 · 0,047"],
], [.5, .5], 16)
vinetas(s, Inches(8.2), Inches(1.5), Inches(4.8), Inches(5), [
    "Régimen permanente",
    "Calentadores, turbinas y bombas adiabáticos",
    "Salidas de calentadores y desaireador: líquido saturado",
    "Ec y Ep despreciables",
], 18)

# 4 Propiedades
s = diapositiva("Cálculo de propiedades (IAPWS-IF97)", RE,
    "RENZO (1 min 30 s): Cada estado se fija según su fase. Con p y T calculamos h, s y v. "
    "Los saturados con p y título. El escape 19 es mezcla: con su entalpía obtenemos el título 0,936. "
    "Nuestras entalpías difieren como máximo " + c(R["max_dev_h"]) + " kJ/kg de las publicadas.")
vinetas(s, Inches(0.6), Inches(1.4), Inches(12.2), Inches(5.6), [
    "Líquido comprimido y vapor sobrecalentado: h(p,T), s(p,T), v(p,T)",
    "  Ej. estado 13: 12,948 MPa, 802,65 K → h = 3417,7 kJ/kg; s = 6,544 kJ/(kg·K)",
    "Saturados (5, 11, I, A–D): p y x = 0 o 1 → Tsat, h, s, v",
    "  Ej. domo (11) a 14,909 MPa → Tsat = 614,8 K; h = 2613,4 kJ/kg",
    "Mezcla húmeda (19): x = (h − hf)/hfg = 0,936 a 11,4 kPa",
    "Estados ideales para ηs: hs = h(p_salida, s_entrada)",
    "Contraste con la fuente: Δh máx. = " + c(R["max_dev_h"]) + " kJ/kg → datos consistentes",
], 20)

# 5 Tabla de estados (resumen)
s = diapositiva("Cuadro de propiedades (estados principales)", RE,
    "RENZO (1 min): Aquí están los estados principales; la tabla completa de 28 estados está en el artículo.")
import csv
filas = [["Estado", "p (MPa)", "T (K)", "h (kJ/kg)", "s (kJ/kg·K)", "x", "ṁ (kg/s)"]]
with open(RAIZ / "datos" / "estados.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["estado"] in ("1", "2", "5", "6", "8", "11", "12", "13", "14", "16", "19"):
            filas.append([r["estado"], r["p_MPa"].replace(".", ","), c(float(r["T_K"])),
                          c(float(r["h_kJkg"]), 1), c(float(r["s_kJkgK"]), 3),
                          c(float(r["x"]), 3) if r["x"] else "–", c(float(r["m_kgs"]))])
tabla(s, Inches(1.2), Inches(1.3), Inches(11), filas, [.1, .14, .14, .16, .16, .1, .2], 15)

# 6 Balances de masa
s = diapositiva("Balances de masa: caudales de extracción", RE,
    "RENZO (1 min): Los caudales de extracción no se miden; salen del balance de energía de cada calentador, "
    "en orden HPH2, HPH1, desaireador, LPH2 y LPH1. Encontramos que la extracción I publicada (2,89) "
    "no cierra el balance: el valor correcto es 3,55 kg/s.")
tabla(s, Inches(0.6), Inches(1.4), Inches(6.5), [
    ["Extracción", "Destino", "ṁ (kg/s)"],
    ["V (escape HPT)", "HPH2", c(m["V"])], ["IV (MPT)", "HPH1", c(m["IV"])],
    ["III (MPT)", "Desaireador", c(m["III"])], ["II (LPT)", "LPH2", c(m["II"])],
    ["I (LPT)", "LPH1", c(m["I"])], ["19 (escape)", "Condensador", c(m["19"])],
], [.4, .35, .25], 16)
vinetas(s, Inches(7.5), Inches(1.5), Inches(5.5), Inches(5), [
    "ṁV = ṁ7 (h8 − h7)/(hV − hA)",
    "ṁ1 = ṁ5 − ṁIII − ṁIV − ṁV = " + c(m["1"]) + " kg/s",
    "Cada calentador cierra: calor ganado = calor cedido",
    "Hallazgo: ṁI publicada (2,89) no cumple su propia ecuación → 3,55 kg/s",
], 18)

# 7 Balances de energía
s = diapositiva("Balances de energía por componente", D_,
    "DILMAR (1 min 30 s): Aplicamos la primera ley a cada equipo. Las turbinas dan 120,6 MW, las bombas consumen 3,6 MW. "
    "El caldero entrega 303,9 MW al agua y el condensador rechaza 187,3 MW. El balance global cierra con residuo nulo.")
tabla(s, Inches(0.6), Inches(1.35), Inches(7.6), [
    ["Componente", "Ecuación", "MW"],
    ["Bomba CEP", "ṁ1(h2 − h1)", c(R["W_CEP"], 3)],
    ["Bomba BFP", "ṁ5(h6 − h5)", c(R["W_BFP"])],
    ["Caldero (SH + RH)", "ṁ8(h12 − h8) + ṁ15(h16 − h15)", c(R["Q_B"])],
    ["Turbina HPT", "ṁ13(h13 − h14)", c(R["W_HPT"])],
    ["Turbinas MPT + LPT", "ṁ17h17 − Σṁj hj − ṁ19h19", c(R["W_MLPT"])],
    ["Condensador", "ṁ19(h19 − h1) + ṁD(hD − h1)", c(R["Q_C"])],
    ["Potencia neta", "WT − WB", c(R["W_net"])],
], [.3, .5, .2], 15)
vinetas(s, Inches(8.6), Inches(1.5), Inches(4.4), Inches(5), [
    "Por kg de agua de alimentación:",
    "  wT = " + c(R["w_T"], 1) + " kJ/kg",
    "  wB = " + c(R["w_B"], 1) + " kJ/kg",
    "  qin = " + c(R["q_in"], 1) + " kJ/kg",
    "  qout = " + c(R["q_out"], 1) + " kJ/kg",
    "Relación de retroceso: " + c(100 * R["bwr"]) + " %",
], 18)

# 8 Eficiencia
s = diapositiva("Eficiencia térmica", D_,
    "DILMAR (1 min): La eficiencia del ciclo, sobre el calor que recibe el agua, es 38,5 %. "
    "Sobre el combustible, la eficiencia global es 36,8 %, igual a la publicada. El consumo específico es 9786 kJ/kWh.")
tabla(s, Inches(0.6), Inches(1.4), Inches(6.4), [
    ["Indicador", "Este trabajo", "Fuente"],
    ["Potencia de turbinas (MW)", c(R["W_T"]), "120,73"],
    ["Potencia neta (MW)", c(R["W_net"]), "117,12"],
    ["η ciclo = Wnet / QB", c(100 * R["eta_th"]) + " %", "–"],
    ["η caldero = QB / ṁf·PCI", c(100 * R["eta_B"]) + " %", "95,6 %"],
    ["η global = Wnet / ṁf·PCI", c(100 * R["eta_pl"]) + " %", "36,8 %"],
    ["Consumo específico (kJ/kWh)", f"{R['HR']:.0f}", "–"],
    ["η Carnot (290–804 K)", c(100 * R["carnot"], 1) + " %", "63,9 %"],
], [.5, .25, .25], 16)
imagen(s, FIG / "energia_igarape.png", Inches(7.3), Inches(1.6), w=Inches(5.7))

# 9 Diagrama T-s
s = diapositiva("Diagrama T-s del ciclo real", D_,
    "DILMAR (1 min): Se ven el calentamiento regenerativo, la evaporación a 14,9 MPa, el sobrecalentamiento, "
    "el recalentamiento y la expansión hasta la zona húmeda. La línea 13-14 se inclina mucho a la derecha: "
    "la turbina de alta tiene baja eficiencia.")
imagen(s, FIG / "ts_igarape.png", Inches(2.6), Inches(1.2), h=Inches(6.1))

# 10 Discusión
s = diapositiva("Comparación con otras centrales", S,
    "STEVEN (1 min): Con 36,8 % Igarapé está al nivel de plantas grandes como Lennox o Nanticoke y por "
    "encima de otras plantas a fueloil. Solo una supercrítica de 660 MW la supera.")
tabla(s, Inches(0.6), Inches(1.4), Inches(7.4), [
    ["Central", "Combustible", "MW", "η (%)"],
    ["Lakeview (Canadá)", "Carbón", "307", "35,5"], ["Lennox (Canadá)", "Fueloil", "512", "37,0"],
    ["Nanticoke (Canadá)", "Carbón", "500", "37,4"], ["Jordania", "Fueloil pesado", "396", "26,0"],
    ["Regulagadda et al.", "Carbón", "32", "27,5"], ["India (supercrítica)", "Carbón", "660", "38,9"],
    ["Igarapé (este trabajo)", "Fueloil", "117", c(100 * R["eta_pl"])],
], [.4, .28, .14, .18], 16)
vinetas(s, Inches(8.4), Inches(1.5), Inches(4.6), Inches(5), [
    "El condensador recibe el " + c(100 * R["Q_C"] / R["Q_B"], 1) + " % del calor del ciclo",
    "Pérdidas del caldero: " + c(100 * (R["Q_f"] - R["Q_B"]) / R["Q_f"], 1) + " % del combustible",
    "ηs HPT = " + c(100 * R["etas"]["HPT (13-14)"], 1) + " %: anormalmente baja",
    "ηs MPT+LPT = " + c(100 * R["etas"]["MPT+LPT (17-19)"], 1) + " %",
], 18)

# 11 Sensibilidad
s = diapositiva("Influencia de p caldero, T vapor y p condensador", S,
    "STEVEN (1 min): Con un modelo reducido calibrado: subir la presión del caldero ayuda poco gracias al "
    "recalentamiento; subir la temperatura ayuda y seca el escape; la presión del condensador es la más "
    "sensible: bajar de 11,4 a 8 kPa daría cerca de un punto de eficiencia.")
imagen(s, FIG / "sensibilidad_igarape.png", Inches(0.5), Inches(1.4), w=Inches(7.6))
sens = {}
for r in csv.DictReader(open(RAIZ / "datos" / "sensibilidad.csv", encoding="utf-8")):
    sens.setdefault(r["variable"], []).append(r)
vinetas(s, Inches(8.4), Inches(1.5), Inches(4.6), Inches(5.5), [
    "p caldero 10 → 18 MPa: η " + c(float(sens["pb"][0]["eta_pct"])) + " → "
    + c(float(sens["pb"][-1]["eta_pct"])) + " %",
    "T vapor 480 → 560 °C: η " + c(float(sens["T"][0]["eta_pct"])) + " → "
    + c(float(sens["T"][-1]["eta_pct"])) + " %",
    "p cond. 5 → 20 kPa: η " + c(float(sens["pc"][0]["eta_pct"])) + " → "
    + c(float(sens["pc"][-1]["eta_pct"])) + " %",
    "Mejor palanca operativa: vacío del condensador",
], 18)

# 12 Conclusiones
s = diapositiva("Conclusiones", S,
    "STEVEN (1 min): Resumimos. Gracias; quedamos atentos a sus preguntas.")
vinetas(s, Inches(0.6), Inches(1.4), Inches(12.2), Inches(5.6), [
    "Con datos reales e IAPWS-IF97: WT = " + c(R["W_T"]) + " MW, Wnet = " + c(R["W_net"]) + " MW",
    "η ciclo = " + c(100 * R["eta_th"]) + " %; η caldero = " + c(100 * R["eta_B"]) + " %; η global = "
    + c(100 * R["eta_pl"]) + " % (" + f"{R['HR']:.0f}" + " kJ/kWh)",
    "Resultados a menos de 0,2 % de los publicados; balance global cerrado",
    "Detectamos 2 inconsistencias en la fuente (ṁI y s10) y una HPT de baja eficiencia",
    "El vacío del condensador es la variable de operación más influyente",
], 22)

prs.save(SALIDA)
print("Guardado", SALIDA, len(prs.slides), "diapositivas")
