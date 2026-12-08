"""Genera las diapositivas de sustentación: equipamiento de una central a vapor de 50 MW.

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
IMG = RAIZ.parent / "01-equipamiento-central-vapor" / "02_presentaciones" / "img"
MOD = RAIZ.parent / "01-equipamiento-central-vapor" / "05_calculos" / "modelo"
R = json.loads((MOD / "resultados.json").read_text(encoding="utf-8"))
SALIDA = RAIZ / "Grupo7_Sustentacion_Equipamiento_Central_Vapor.pptx"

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


import re
EQ = []
for ln in open(RAIZ / "datos" / "tabla_equipos.tex", encoding="utf-8"):
    cod, nom, _, val, obs = [x.strip() for x in ln.rstrip().rstrip("\\").split("&")]
    EQ.append([cod, nom, val.replace("{,}", ","), re.sub(r"\$.*?\$", "", obs).replace("{,}", ",").strip() or "η gen = 0,985"])
pg, cy, cd = R["planta_gas"], R["ciclo"], R["condensador"]

s = prs.slides.add_slide(VACIA)
f = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, ANCHO, ALTO)
f.fill.solid(); f.fill.fore_color.rgb = AZUL; f.line.fill.background()
texto(s, Inches(0.8), Inches(1.3), Inches(11.7), Inches(2.2),
      ["Equipamiento de una central termoeléctrica a vapor de 50 MW",
       "Función, selección y dimensionamiento térmico de sus equipos"], 34, BLANCO, True)
texto(s, Inches(0.8), Inches(4.0), Inches(11.7), Inches(2.4),
      ["Grupo 7: Aquiles Taylor Ramos Yapo · Renzo Gabriel Mamani Galindo ·",
       "Dilmar Humberto Siguayro Coila · Steven Alex Mayta Lampa",
       "Centrales Termoeléctricas · EPIME · Universidad Nacional del Altiplano, Puno",
       "Sustentación: 10 de diciembre de 2026"], 18, BLANCO)
s.notes_slide.notes_text_frame.text = "AQUILES (30 s): Presentamos el equipamiento de una central a vapor y cómo se dimensiona a partir del balance térmico."

s = diapositiva("Objetivo y caso de estudio", A,
    "AQUILES (1 min): Describimos cada equipo y lo dimensionamos en un caso de 50 MW netos a gas natural.")
vinetas(s, Inches(0.6), Inches(1.4), Inches(6.6), Inches(5.5), [
    "Objetivo: función, tipos y criterios de selección de los equipos, cuantificados con el balance térmico",
    "Caso: 50 MW netos, gas natural, Rankine con recalentamiento y regeneración",
    "Vapor vivo 12,5 MPa / 540 °C; RH 2,5 MPa / 540 °C; condensador 8 kPa",
    "Propiedades: IAPWS-IF97 con CoolProp 8.1.0",
], 20)
imagen(s, IMG / "FIG-02_pfd_caso.png", Inches(7.3), Inches(1.4), w=Inches(5.8))

s = diapositiva("Generador de vapor (EQ-01)", A,
    "AQUILES (1 min 30 s): Caldera acuotubular: economizador, paredes de agua y domo, sobrecalentador, recalentador; quemadores, ventiladores, calentador de aire y chimenea.")
vinetas(s, Inches(0.6), Inches(1.4), Inches(7), Inches(5.5), [
    "Acuotubular: agua en tubos → alta presión y gran capacidad",
    "Economizador → paredes de agua + domo → sobrecalentador → recalentador",
    "Atemperador para controlar la temperatura del vapor",
    "Quemadores, ventiladores FD/ID, calentador de aire, chimenea",
    "> 22,064 MPa: caldera de paso único (supercrítica)",
], 19)
imagen(s, IMG / "FIG-07_caldera_acuotubular.png", Inches(7.8), Inches(1.4), h=Inches(5.6))

s = diapositiva("Turbina, condensador y refrigeración", RE,
    "RENZO (1 min 30 s): Turbina de AP y MP/BP en un eje a 3600 rpm; condensador de superficie a 8 kPa con eyectores; torre húmeda.")
vinetas(s, Inches(0.6), Inches(1.4), Inches(6.4), Inches(5.5), [
    "Turbina (EQ-02/03): etapas de acción y reacción, AP + MP/BP, 3600 rpm (60 Hz)",
    "Válvulas de parada y control, sellos, aceite, virador, gobernador",
    "Humedad de escape ≤ ~10 % → recalentamiento",
    "Condensador de superficie (EQ-10) a 8 kPa; eyectores de no condensables",
    "Refrigeración: ciclo abierto, torre húmeda o aerocondensador",
], 18)
imagen(s, IMG / "FIG-10_refrigeracion.png", Inches(7.2), Inches(1.5), w=Inches(5.8))

s = diapositiva("Agua de alimentación, generador y control", RE,
    "RENZO (1 min): Bombas, desaireador, calentador AP y tratamiento de agua; turbogenerador y transformador; DCS con control de tres elementos.")
vinetas(s, Inches(0.6), Inches(1.4), Inches(6.4), Inches(5.5), [
    "Bomba de condensado → desaireador (elimina O₂ y CO₂) → bomba de alimentación → calentador AP",
    "Tratamiento: ablandamiento, ósmosis inversa, intercambio iónico, purgas",
    "Turbogenerador síncrono de 2 polos + excitación + transformador elevador",
    "Control: nivel de domo de 3 elementos, combustión, temperatura de vapor",
    "Protecciones: bajo nivel, detector de llama, válvulas de seguridad",
], 18)
imagen(s, IMG / "FIG-12_control.png", Inches(7.2), Inches(1.5), w=Inches(5.8))

s = diapositiva("Estados y balance del ciclo", D_,
    "DILMAR (1 min): Doce estados con IF97; extracciones y1 = 0,148 e y2 = 0,119; η ciclo 42,5 %; caudal 42 kg/s.")
vinetas(s, Inches(0.6), Inches(1.4), Inches(5.4), Inches(5.5), [
    "y1 = " + c(cy["y1"], 4) + "; y2 = " + c(cy["y2"], 4),
    "wt = " + c(cy["wt"], 1) + " kJ/kg; wb = " + c(cy["wb"], 2) + " kJ/kg",
    "qin = " + c(cy["qin"], 1) + " kJ/kg",
    "η ciclo = " + c(100 * cy["eta"]) + " %",
    "ṁ vapor = " + c(pg["m"]) + " kg/s (" + c(pg["m_th"], 1) + " t/h)",
], 20)
imagen(s, IMG / "FIG-05_ts_caso.png", Inches(6.2), Inches(1.3), h=Inches(5.9))

s = diapositiva("Hoja de datos térmica de los equipos", D_,
    "DILMAR (1 min 30 s): Resultado central: cada equipo con su carga. El evaporador domina la caldera; el condensador es la mayor carga de la planta.")
tabla(s, Inches(0.5), Inches(1.25), Inches(12.3), [["Código", "Equipo", "MW", "Observación"]] + EQ, [.1, .38, .1, .42], 13)

s = diapositiva("Indicadores de la planta", S,
    "STEVEN (1 min): 52 MW brutos, 36,7 % global, 9804 kJ/kWh, 10,2 t/h de gas, 6066 t/h de agua de refrigeración.")
tabla(s, Inches(0.6), Inches(1.4), Inches(6.6), [
    ["Indicador", "Valor"],
    ["Potencia bruta", c(pg["P_bruta"]) + " MW"], ["Consumo de bombas", c(pg["P_bombas"]) + " MW"],
    ["Calor a la caldera", c(pg["Q_in"]) + " MW"], ["Energía del combustible", c(pg["Q_comb"]) + " MW"],
    ["Gas natural", c(pg["mf_th"]) + " t/h"], ["η global (PCI)", c(100 * pg["eta_g"]) + " %"],
    ["Consumo específico", f"{pg['heat_rate']:.0f} kJ/kWh"], ["CO₂", f"{pg['co2_kg_MWh']:.0f} kg/MWh"],
    ["Condensador", c(cd["Q_MW"]) + " MW"], ["Agua de refrigeración", f"{cd['m_cw_kg_s'] * 3.6:.0f} t/h"],
], [.55, .45], 15)
imagen(s, IMG / "FIG-15_combustibles.png", Inches(7.5), Inches(1.5), w=Inches(5.5))

s = diapositiva("Sensibilidad y discusión", S,
    "STEVEN (1 min): Temperatura de vapor y vacío del condensador mueven la eficiencia; el agua disponible define la refrigeración.")
imagen(s, IMG / "FIG-14_sensibilidad.png", Inches(0.5), Inches(1.4), w=Inches(7.2))
vinetas(s, Inches(8), Inches(1.5), Inches(5), Inches(5.5), [
    "480 → 600 °C: η 41,7 → 43,3 %",
    "15 → 5 kPa: η 40,9 → 43,6 %",
    "Sin agua: aerocondensador (menos η)",
    "9804 kJ/kWh ≈ C.T. Igarapé real (~9800)",
], 18)

s = diapositiva("Conclusiones", S, "STEVEN (1 min): Resumen. Gracias; quedamos atentos a sus preguntas.")
vinetas(s, Inches(0.6), Inches(1.4), Inches(12.2), Inches(5.6), [
    "Cada equipo ejecuta un proceso del ciclo; su selección depende de p, T, caudal, combustible y agua",
    "50 MW netos: η ciclo " + c(100 * cy["eta"]) + " %, η global " + c(100 * pg["eta_g"]) + " %, " + c(pg["m_th"], 1) + " t/h de vapor",
    "Caldera " + c(pg["Q_in"]) + " MW (evaporador ≈ 40 %); condensador " + c(cd["Q_MW"]) + " MW",
    "Caldera y condensador fijan el tamaño y el costo de la central",
    "El balance térmico convierte el ciclo en la hoja de datos de cada equipo",
], 21)

prs.save(SALIDA)
print("Guardado", SALIDA, len(prs.slides))
