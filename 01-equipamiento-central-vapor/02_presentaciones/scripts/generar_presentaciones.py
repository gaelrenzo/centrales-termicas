"""Genera las tres presentaciones del Trabajo 01 (ENT-01, ENT-02 y ENT-03).

Las cifras se leen de 05_calculos/modelo/resultados.json y estados_caso.csv;
las figuras, de 02_presentaciones/img (PNG renderizados desde el expediente).
Uso, desde la raíz del repositorio:

    python 01-equipamiento-central-vapor/02_presentaciones/scripts/generar_presentaciones.py
"""
import csv
import json
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

T01 = Path(__file__).resolve().parents[2]
PRES = T01 / "02_presentaciones"
IMG = PRES / "img"
MOD = T01 / "05_calculos" / "modelo"

AZUL = RGBColor(0x1F, 0x3A, 0x5F)
ACENTO = RGBColor(0xC0, 0x5A, 0x1F)
GRIS = RGBColor(0x40, 0x40, 0x40)
CLARO = RGBColor(0xEE, 0xF2, 0xF7)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
SUAVE = RGBColor(0xF3, 0xC9, 0xA8)
FUENTE = "Calibri"
ANCHO, ALTO = Inches(13.333), Inches(7.5)

R = json.loads((MOD / "resultados.json").read_text(encoding="utf-8"))
with open(MOD / "estados_caso.csv", encoding="utf-8") as f:
    EST = list(csv.DictReader(f))
H, C, G = R["hipotesis"], R["ciclo"], R["planta_gas"]
V = R["variantes"]
FUEL = R["comparacion_combustibles"]
COMB = R["combustibles"]
COND = R["condensador"]

INTEGRANTES = ["Mamani Galindo Renzo Gabriel", "Ramos Yapo Aquiles Taylor",
               "Siguayro Coila Dilmar Humberto", "Mayta Lampa Steven Alex"]


def c(x, d=2):
    return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")


# --------------------------------------------------------------- utilidades
class Deck:
    def __init__(self, sigla):
        self.p = Presentation()
        self.p.slide_width, self.p.slide_height = ANCHO, ALTO
        self.sigla = sigla

    def _txt(self, s, x, y, w, h, lineas, tam=20, color=GRIS, negrita=False, al=PP_ALIGN.LEFT):
        tf = s.shapes.add_textbox(x, y, w, h).text_frame
        tf.word_wrap = True
        for i, l in enumerate(lineas if isinstance(lineas, list) else [lineas]):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = al
            r = p.add_run()
            r.text = l
            r.font.size, r.font.name, r.font.bold, r.font.color.rgb = Pt(tam), FUENTE, negrita, color

    def _rect(self, s, x, y, w, h, color):
        r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
        r.fill.solid()
        r.fill.fore_color.rgb = color
        r.line.fill.background()

    def portada(self, titulo, subtitulo, autores, notas, entrega):
        s = self.p.slides.add_slide(self.p.slide_layouts[6])
        self._rect(s, 0, 0, ANCHO, ALTO, AZUL)
        self._txt(s, Inches(0.8), Inches(0.5), Inches(11.7), Inches(0.9),
                  ["Universidad Nacional del Altiplano",
                   "Escuela Profesional de Ingeniería Mecánica Eléctrica · Centrales Termoeléctricas"], 16, BLANCO)
        self._txt(s, Inches(0.8), Inches(1.9), Inches(11.7), Inches(1.5), titulo, 40, BLANCO, True)
        self._txt(s, Inches(0.8), Inches(3.45), Inches(11.7), Inches(0.9), subtitulo, 24, SUAVE)
        self._txt(s, Inches(0.8), Inches(4.5), Inches(11.7), Inches(1.6), autores, 18, BLANCO)
        self._txt(s, Inches(0.8), Inches(6.35), Inches(11.7), Inches(0.6),
                  f"Docente: Paredes Pareja Walter Oswaldo · Grupo A / Grupo 7 · {entrega} · Puno, 2026", 14, BLANCO)
        s.notes_slide.notes_text_frame.text = notas

    def diapo(self, titulo, notas, fuente=None):
        s = self.p.slides.add_slide(self.p.slide_layouts[6])
        self._rect(s, 0, 0, ANCHO, Inches(1.0), AZUL)
        self._rect(s, 0, ALTO - Inches(0.08), ANCHO, Inches(0.08), ACENTO)
        self._txt(s, Inches(0.5), Inches(0.17), Inches(12.3), Inches(0.8), titulo, 28, BLANCO, True)
        n = len(self.p.slides)
        self._txt(s, ANCHO - Inches(1.6), ALTO - Inches(0.5), Inches(1.3), Inches(0.4),
                  f"{self.sigla} · {n}", 11, GRIS, al=PP_ALIGN.RIGHT)
        if fuente:
            self._txt(s, Inches(0.5), ALTO - Inches(0.5), Inches(10), Inches(0.4), f"Fuente: {fuente}", 11, GRIS)
        s.notes_slide.notes_text_frame.text = notas
        return s

    def vinetas(self, s, items, x=Inches(0.6), y=Inches(1.35), w=Inches(12.1), h=Inches(5.6), tam=21):
        tf = s.shapes.add_textbox(x, y, w, h).text_frame
        tf.word_wrap = True
        for i, it in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            sub = it.startswith("  ")
            p.space_after = Pt(8)
            p.level = 1 if sub else 0
            r = p.add_run()
            r.text = ("– " if sub else "• ") + it.strip()
            r.font.size, r.font.name, r.font.color.rgb = Pt(tam - 3 if sub else tam), FUENTE, GRIS

    def imagen(self, s, nombre, x, y, w, h):
        ruta = IMG / f"{nombre}.png"
        iw, ih = Image.open(ruta).size
        esc = min(w / iw, h / ih)
        W, Hh = int(iw * esc), int(ih * esc)
        s.shapes.add_picture(str(ruta), x + (w - W) // 2, y + (h - Hh) // 2, W, Hh)

    def tabla(self, s, filas, x, y, w, anchos, tam=14):
        t = s.shapes.add_table(len(filas), len(filas[0]), x, y, w, Inches(0.38) * len(filas)).table
        for j, a in enumerate(anchos):
            t.columns[j].width = Emu(int(w * a))
        for i, fila in enumerate(filas):
            for j, v in enumerate(fila):
                cel = t.cell(i, j)
                cel.text = str(v)
                p = cel.text_frame.paragraphs[0]
                p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
                r = p.runs[0]
                r.font.size, r.font.name, r.font.bold = Pt(tam), FUENTE, i == 0
                r.font.color.rgb = BLANCO if i == 0 else GRIS
                cel.fill.solid()
                cel.fill.fore_color.rgb = AZUL if i == 0 else (CLARO if i % 2 else BLANCO)

    def kpi(self, s, x, y, w, titulo, valor, color=AZUL):
        r = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, Inches(1.35))
        r.fill.solid()
        r.fill.fore_color.rgb = CLARO
        r.line.color.rgb = color
        self._txt(s, x, y + Inches(0.1), w, Inches(0.45), titulo, 14, GRIS, al=PP_ALIGN.CENTER)
        self._txt(s, x, y + Inches(0.5), w, Inches(0.8), valor, 28, color, True, PP_ALIGN.CENTER)

    def cierre(self, notas):
        s = self.p.slides.add_slide(self.p.slide_layouts[6])
        self._rect(s, 0, 0, ANCHO, ALTO, AZUL)
        self._txt(s, 0, Inches(2.6), ANCHO, Inches(1.2), "Gracias", 54, BLANCO, True, PP_ALIGN.CENTER)
        self._txt(s, 0, Inches(3.9), ANCHO, Inches(0.8), "Preguntas", 28, SUAVE, al=PP_ALIGN.CENTER)
        s.notes_slide.notes_text_frame.text = notas

    def guardar(self, ruta):
        self.p.save(ruta)
        print(f"{ruta.relative_to(T01)}: {len(self.p.slides)} diapositivas")


# --------------------------------------------------------------- bloques comunes
def d_bibliografia(d, notas="Mencionar solo si el docente lo pide; las referencias completas están en el expediente."):
    s = d.diapo("Bibliografía principal", notas)
    d.vinetas(s, [
        "IAPWS (2012). Revised Release on the IAPWS Industrial Formulation 1997 (IF97).",
        "Bell, I. H. et al. (2014). CoolProp. Ind. Eng. Chem. Res., 53(6), 2498–2508.",
        "Babcock & Wilcox (2015). Steam: Its Generation and Use, 42.ª ed.",
        "Darrow, K. et al. (2014). Catalog of CHP Technologies, Sec. 4: Steam Turbines. U.S. EPA.",
        "Carmichael, D. (2005). Rankine Cycle; Rankine Cycle vs. Pressure and Temperature. MIT OCW.",
        "Spirax Sarco (2026). Water Tube Boilers; Boiler Efficiency and Combustion; Water for the Boiler.",
        "IPCC (2006). Guidelines for National GHG Inventories, Vol. 2, Cap. 1.",
        "ASME (2025). BPVC.I: Rules for Construction of Power Boilers · Ley N.º 29783 (2011).",
    ], tam=17)


def d_general(d, notas):
    s = d.diapo("¿Qué es una central termoeléctrica a vapor?", notas, "elaboración propia (FIG-01)")
    d.imagen(s, "FIG-01_diagrama_general", Inches(0.3), Inches(1.15), Inches(8.4), Inches(5.8))
    d.vinetas(s, ["Combustible → calor → vapor → trabajo → electricidad",
                  "Circuito agua–vapor: cerrado", "Circuito aire–gases: abierto",
                  "Refrigeración: retira el calor de condensación",
                  "Eléctrico: generador → transformador → red"],
              x=Inches(8.9), y=Inches(1.4), w=Inches(4.2), tam=17)


def d_rankine(d, notas):
    s = d.diapo("Ciclo Rankine: el fundamento termodinámico", notas, "elaboración propia con IAPWS-IF97 (FIG-04)")
    d.imagen(s, "FIG-04_ts_ideal", Inches(0.3), Inches(1.15), Inches(6.8), Inches(5.8))
    d.vinetas(s, ["1→2 Bomba: eleva la presión del líquido",
                  "2→3 Caldera: calienta, evapora y sobrecalienta",
                  "3→4 Turbina: expansión, produce trabajo",
                  "4→1 Condensador: cede calor y condensa",
                  f"η ideal ({c(H['p_cal_MPa'],1)} MPa / {c(H['T_cal_C'],0)} °C / {c(H['p_cond_kPa'],0)} kPa): "
                  f"{c(V['ideal']['eta']*100)} %",
                  f"Humedad de escape: {c((1-V['ideal']['x_esc'])*100,0)} % → erosiona álabes"],
              x=Inches(7.3), y=Inches(1.4), w=Inches(5.8), tam=18)


def d_mejoras(d, notas):
    s = d.diapo("Mejoras del ciclo: recalentamiento y regeneración", notas, "elaboración propia (FIG-13)")
    d.imagen(s, "FIG-13_comparacion_ciclos", Inches(0.3), Inches(1.2), Inches(7.2), Inches(5.6))
    d.vinetas(s, ["Irreversibilidades (η turbina 0,87; bomba 0,80) bajan la η",
                  "Recalentamiento: vapor vuelve a la caldera → más seco y más η",
                  "Regeneración: extracciones precalientan el agua → menos calor de caldera",
                  f"Caso: {c(V['caso']['eta']*100)} % y título de escape {c(V['caso']['x_esc'],3)}"],
              x=Inches(7.7), y=Inches(1.4), w=Inches(5.4), tam=18)


def d_caldera(d, notas):
    s = d.diapo("Generador de vapor: caldera acuotubular", notas, "adaptado del trabajo grupal del curso (FIG-07)")
    d.imagen(s, "FIG-07_caldera_acuotubular", Inches(0.3), Inches(1.15), Inches(8.3), Inches(5.8))
    d.vinetas(s, ["Agua por dentro de tubos, gases por fuera", "Hogar con paredes de agua (radiación)",
                  "Domo: separa vapor y agua", "Sobrecalentador y recalentador",
                  "Economizador y precalentador de aire",
                  f"Caso: {c(G['m_th'],0)} t/h, {c(G['Q_in'],1)} MW útiles, η = {c(COMB['gas']['eta_cal']*100,0)} % (PCI)"],
              x=Inches(8.8), y=Inches(1.4), w=Inches(4.3), tam=16)


def d_turbina(d, notas):
    s = d.diapo("Turbina de vapor", notas)
    d.vinetas(s, ["Convierte la entalpía del vapor en trabajo de eje (toberas + álabes móviles)",
                  "Etapas de acción (impulso) y de reacción",
                  "Cuerpos: alta presión (AP) y media/baja presión (MP/BP)",
                  f"  el volumen específico pasa de {c(float(EST[5]['v_m3_kg']),4)} a "
                  f"{c(float(EST[9]['v_m3_kg']),2)} m³/kg → álabes cada vez más largos",
                  f"Extracciones: {c(H['p_rh_MPa'],1)} MPa (calentador AP) y {c(H['p_da_MPa'],1)} MPa (desaireador)",
                  "Auxiliares: cojinetes y aceite, sellos de laberinto, válvulas de parada y regulación, virador",
                  f"Caso: {c(G['m']*C['wt']/1000)} MW internos a 3600 rpm (60 Hz, 2 polos)"], tam=20)


def d_condensador(d, notas):
    s = d.diapo("Condensador y sistema de refrigeración", notas, "elaboración propia (FIG-10)")
    d.imagen(s, "FIG-10_refrigeracion", Inches(0.3), Inches(1.3), Inches(7.4), Inches(5.0))
    d.vinetas(s, ["Condensa el vapor y crea el vacío de escape",
                  f"Caso: {c(H['p_cond_kPa'],0)} kPa (≈ {c(float(EST[0]['T_C']),1)} °C)",
                  f"Calor evacuado: {c(COND['Q_MW'],1)} MW (la mayor pérdida)",
                  f"Agua de refrigeración: {c(COND['m_cw_kg_s'],0)} kg/s (ΔT = 10 K)",
                  "Torre húmeda: compromiso entre vacío y consumo de agua"],
              x=Inches(7.9), y=Inches(1.4), w=Inches(5.2), tam=18)


def d_agua(d, notas):
    s = d.diapo("Tren de agua de alimentación y calidad del agua", notas)
    d.vinetas(s, ["Bomba de condensado → desaireador → bomba de alimentación → calentador AP → caldera",
                  f"Desaireador ({c(H['p_da_MPa'],1)} MPa): elimina O₂ y CO₂, reserva de agua",
                  f"Bomba de alimentación: la mayor de la central ({c(G['P_bombas'],2)} MW todas las bombas)",
                  f"Calentador AP: agua a la caldera a {c(float(EST[4]['T_C']),0)} °C",
                  "Impurezas → incrustación, corrosión, arrastre",
                  "  tratamiento: desmineralización, desgasificación, control de pH, purgas"], tam=20)


def d_electrico(d, notas):
    s = d.diapo("Generación y transformación eléctrica", notas)
    d.vinetas(s, ["Generador síncrono de 2 polos: 3600 rpm a 60 Hz",
                  "Excitación + AVR: tensión y potencia reactiva",
                  "Transformador elevador: reduce corriente y pérdidas en la red",
                  "Protecciones: diferencial, pérdida de excitación, potencia inversa, frecuencia, tierra"],
              w=Inches(6.6), tam=19)
    d.tabla(s, [["Concepto", "MW"],
                ["Potencia interna de turbina", c(G["m"] * C["wt"] / 1000)],
                ["Potencia bruta en bornes", c(G["P_bruta"])],
                ["Bombas", "−" + c(G["P_bombas"])],
                ["Otros auxiliares", "−" + c(G["P_aux"])],
                ["Transformador", "−" + c(G["P_trafo"], 3)],
                ["Potencia neta a la red", c(H["P_neta_MW"], 0)]],
            Inches(7.5), Inches(1.6), Inches(5.4), [0.7, 0.3], 15)


def d_pfd(d, notas):
    s = d.diapo("Configuración seleccionada: diagrama de proceso", notas, "elaboración propia (FIG-02)")
    d.imagen(s, "FIG-02_pfd_caso", Inches(0.3), Inches(1.15), Inches(9.0), Inches(5.9))
    d.vinetas(s, [f"{c(H['P_neta_MW'],0)} MW netos, gas natural",
                  f"Vapor vivo {c(H['p_cal_MPa'],1)} MPa / {c(H['T_cal_C'],0)} °C",
                  f"Recalentamiento {c(H['p_rh_MPa'],1)} MPa / {c(H['T_rh_C'],0)} °C",
                  f"Condensador {c(H['p_cond_kPa'],0)} kPa",
                  "1 calentador cerrado + desaireador"],
              x=Inches(9.4), y=Inches(1.4), w=Inches(3.8), tam=16)


def d_combustibles(d, notas):
    s = d.diapo("Comparación de combustibles (misma central de 50 MW)", notas, "elaboración propia; PCI y FE: IPCC 2006 (FIG-15)")
    filas = [["Combustible", "PCI MJ/kg", "η caldera", "t/h", "η global", "kg CO₂/MWh"]]
    for k in COMB:
        filas.append([COMB[k]["nombre"], c(COMB[k]["PCI"], 1), f"{c(COMB[k]['eta_cal']*100,0)} %",
                      c(FUEL[k]["mf_th"], 1), f"{c(FUEL[k]['eta_g']*100,1)} %",
                      c(FUEL[k]["co2_kg_MWh"], 0) + ("*" if COMB[k]["bio"] else "")])
    d.tabla(s, filas, Inches(0.5), Inches(1.3), Inches(12.3), [0.26, 0.14, 0.14, 0.12, 0.14, 0.2], 15)
    d.imagen(s, "FIG-15_combustibles", Inches(1.5), Inches(3.4), Inches(10.3), Inches(3.4))
    d._txt(s, Inches(0.5), Inches(6.55), Inches(8), Inches(0.4), "* CO₂ biogénico, se contabiliza aparte", 11, GRIS)


def d_matriz(d, notas):
    s = d.diapo("Matriz multicriterio: selección del combustible", notas, "juicio técnico del autor, expediente cap. XI")
    d.tabla(s, [["Criterio", "Peso", "Carbón", "Gas nat.", "Biomasa", "Líquidos"],
                ["Rendimiento global", "0,15", "4", "5", "2", "4"],
                ["Emisiones CO₂ y locales", "0,20", "1", "4", "4", "2"],
                ["Complejidad de equipos", "0,15", "1", "5", "2", "3"],
                ["Flexibilidad de carga", "0,10", "2", "5", "2", "4"],
                ["Disponibilidad (Perú)", "0,15", "2", "5", "3", "3"],
                ["Costo por energía útil", "0,15", "3", "4", "3", "1"],
                ["Inversión en combustión", "0,10", "2", "5", "2", "4"],
                ["Puntaje ponderado", "1,00", "2,10", "4,65", "2,70", "2,85"]],
            Inches(0.5), Inches(1.3), Inches(8.3), [0.36, 0.12, 0.13, 0.13, 0.13, 0.13], 15)
    d.vinetas(s, ["Gana el gas natural", "Biomasa: alternativa agroindustrial",
                  "Carbón: penalizado por emisiones y complejidad", "Líquidos: por costo",
                  "Nota: con gas, la opción más eficiente real es el ciclo combinado"],
              x=Inches(9.0), y=Inches(1.4), w=Inches(4.1), tam=16)


def d_estados(d, notas):
    s = d.diapo("Estados termodinámicos del caso (IAPWS-IF97)", notas, "elaboración propia, CoolProp IF97")
    filas = [["N.º", "Punto", "p", "T [°C]", "h [kJ/kg]", "x"]]
    for e in EST[:10]:
        p = float(e["p_kPa"])
        x = e["x"]
        filas.append([e["estado"], e["descripcion"], f"{c(p/1000,2)} MPa" if p >= 100 else f"{c(p,0)} kPa",
                      c(float(e["T_C"]), 1), c(float(e["h_kJ_kg"]), 1),
                      c(float(x), 3) if x and 0 < float(x) < 1 else ("0" if x else "—")])
    d.tabla(s, filas, Inches(0.5), Inches(1.25), Inches(8.0), [0.07, 0.4, 0.15, 0.12, 0.15, 0.11], 13)
    d.imagen(s, "FIG-05_ts_caso", Inches(8.6), Inches(1.2), Inches(4.6), Inches(5.6))


def d_balance(d, notas):
    s = d.diapo("Balance de energía del ciclo (por kg de vapor vivo)", notas)
    d.tabla(s, [["Magnitud", "Valor"],
                ["Fracción a calentador AP (y₁)", c(C["y1"], 4)],
                ["Fracción a desaireador (y₂)", c(C["y2"], 4)],
                ["Trabajo de turbina wₜ", f"{c(C['wt'])} kJ/kg"],
                ["Trabajo de bombas w_b", f"{c(C['wb'])} kJ/kg"],
                ["Calor recibido q_in", f"{c(C['qin'])} kJ/kg"],
                ["Calor rechazado q_out", f"{c(C['qout'])} kJ/kg"],
                ["Rendimiento del ciclo", f"{c(C['eta']*100)} %"],
                ["Residuo del balance", f"{C['residuo']:.1e} kJ/kg"]],
            Inches(0.5), Inches(1.3), Inches(7.0), [0.6, 0.4], 16)
    d.kpi(s, Inches(8.2), Inches(1.4), Inches(4.6), "η ciclo", f"{c(C['eta']*100)} %")
    d.kpi(s, Inches(8.2), Inches(3.0), Inches(4.6), "Vapor vivo", f"{c(G['m'])} kg/s")
    d.kpi(s, Inches(8.2), Inches(4.6), Inches(4.6), "η global neta", f"{c(G['eta_g']*100)} %", ACENTO)


def d_combustible_caso(d, notas):
    s = d.diapo("Caldera, combustible y emisiones del caso", notas)
    d.vinetas(s, [f"Calor útil en caldera: {c(G['Q_in'])} MW",
                  f"Energía del gas (η caldera {c(COMB['gas']['eta_cal']*100,0)} %): {c(G['Q_comb'])} MW",
                  f"Consumo de gas natural: {c(G['mf'],3)} kg/s = {c(G['mf_th'])} t/h",
                  f"Consumo específico de calor: {c(G['heat_rate'],0)} kJ/kWh",
                  f"CO₂: {c(G['co2_t_h'],1)} t/h = {c(G['co2_kg_MWh'],0)} kg/MWh",
                  "Coherente con el rango 33–45 % de la EPA para centrales a vapor"], w=Inches(7.2), tam=19)
    d.imagen(s, "FIG-11_combustible", Inches(7.6), Inches(1.5), Inches(5.5), Inches(4.5))


def d_sensibilidad(d, notas):
    s = d.diapo("Sensibilidad del rendimiento", notas, "elaboración propia (FIG-14)")
    d.imagen(s, "FIG-14_sensibilidad", Inches(0.4), Inches(1.3), Inches(12.5), Inches(4.4))
    st, sp = R["sensibilidad_T"], R["sensibilidad_pcond"]
    d.vinetas(s, [f"480 → 600 °C: η de {c(min(st.values())*100)} % a {c(max(st.values())*100)} %",
                  f"15 → 5 kPa: η de {c(min(sp.values())*100)} % a {c(max(sp.values())*100)} %"],
              y=Inches(5.8), h=Inches(1.2), tam=18)


def d_energia(d, notas):
    s = d.diapo("¿A dónde va la energía del combustible?", notas)
    Qc = G["Q_comb"]
    filas = [["Destino", "MW", "%"]]
    for n, v in [("Pérdidas de caldera", G["Q_perd_cal"]), ("Condensador", COND["Q_MW"]),
                 ("Pérdidas mecánicas, generador y transformador", G["m"] * C["wt"] / 1000 * (1 - H["eta_gen"]) + G["P_trafo"]),
                 ("Auxiliares y pérdidas de motores de bombas*", G["P_aux"] + G["P_bombas"] - G["m"] * C["wb"] / 1000),
                 ("Potencia neta a la red", H["P_neta_MW"])]:
        filas.append([n, c(v, 1), c(v / Qc * 100, 1)])
    filas.append(["Total (energía del combustible)", c(Qc, 1), "100"])
    d.tabla(s, filas, Inches(0.5), Inches(1.4), Inches(8.0), [0.62, 0.19, 0.19], 15)
    d._txt(s, Inches(0.5), Inches(4.4), Inches(8.0), Inches(0.8),
           "* El trabajo de las bombas vuelve al agua; solo salen las pérdidas de sus motores.", 12, GRIS)
    d.vinetas(s, ["El condensador es la mayor pérdida", "Por eso: cogeneración o ciclo combinado",
                  "Mejoras: control de O₂, limpieza, temperatura de vapor de diseño, variadores"],
              x=Inches(8.9), y=Inches(1.5), w=Inches(4.2), tam=17)


def d_control(d, notas):
    s = d.diapo("Control, protecciones y operación segura", notas, "elaboración propia (FIG-12)")
    d.imagen(s, "FIG-12_control", Inches(0.3), Inches(1.3), Inches(6.6), Inches(4.4))
    d.vinetas(s, ["Control coordinado caldera–turbina", "Combustión con límites cruzados y O₂",
                  "Nivel del domo de tres elementos", "Atemperación del vapor",
                  "Disparos: bajo nivel, falla de llama, sobrevelocidad, bajo vacío",
                  "Purga del hogar antes de encender", "Marco: ASME BPVC I, Ley 29783"],
              x=Inches(7.1), y=Inches(1.4), w=Inches(6.0), tam=17)


# --------------------------------------------------------------- ENT-01 individual
def ent01():
    d = Deck("ENT-01")
    d.portada("Equipamiento de una central a vapor", "Presentación individual",
              ["Mamani Galindo Renzo Gabriel"],
              "Saludo. Presento el equipamiento de una central termoeléctrica a vapor y el fundamento "
              "termodinámico que explica su configuración. Duración objetivo: unos 10 minutos.",
              "Trabajo 2 (ENT-01)")
    s = d.diapo("Objetivo e índice", "Objetivo: mostrar qué equipos tiene una central a vapor, qué función "
                "cumple cada uno y cómo el ciclo Rankine explica su configuración. Recorrer el índice.")
    d.vinetas(s, ["Objetivo: describir el equipamiento de una central a vapor y su fundamento termodinámico",
                  "1. Visión general de la central", "2. Ciclo Rankine y sus mejoras",
                  "3. Caldera  ·  4. Turbina  ·  5. Condensador y refrigeración",
                  "6. Agua de alimentación  ·  7. Generación eléctrica", "8. Conclusiones"], tam=21)
    d_general(d, "Explicar los cuatro circuitos con la figura. Insistir: el agua-vapor es un circuito "
              "cerrado; el aire-gases es abierto. Recorrer la figura de izquierda a derecha.")
    d_rankine(d, "Los cuatro procesos del ciclo. Con 12,5 MPa, 540 °C y 8 kPa el ciclo ideal da 42 %, "
              "pero el vapor sale con más de 20 % de humedad, lo que daña la turbina.")
    d_mejoras(d, "Las irreversibilidades bajan la eficiencia; el recalentamiento la sube y seca el vapor; "
              "la regeneración reduce el calor que debe dar la caldera. El caso llega a 42,5 %.")
    d_caldera(d, "Recorrido: agua entra al economizador, evapora en las paredes de agua, el domo separa el "
              "vapor, el sobrecalentador lo lleva a 540 °C. Gases: hogar, sobrecalentador, economizador, "
              "precalentador de aire y chimenea.")
    d_turbina(d, "Acción vs reacción. Por qué se divide en cuerpos: el volumen específico crece cientos de "
              "veces. Las extracciones alimentan los calentadores.")
    d_condensador(d, "El condensador crea el vacío y evacua el 52 % de la energía del combustible: es la "
              "mayor pérdida. Torre húmeda por el compromiso agua-rendimiento.")
    d_agua(d, "Recorrido del agua desde el condensador hasta la caldera. Por qué la calidad del agua es "
              "crítica: incrustaciones, corrosión y arrastre.")
    d_electrico(d, "Generador síncrono a 3600 rpm. Mostrar el balance: de 52 MW brutos a 50 MW netos.")
    s = d.diapo("Conclusiones", "Cerrar con las cinco ideas.")
    d.vinetas(s, ["Una central a vapor integra cuatro circuitos y sus equipos auxiliares",
                  "El ciclo Rankine explica la caldera, la turbina, el condensador y las bombas",
                  f"Recalentamiento y regeneración: de {c(V['real']['eta']*100,1)} % a {c(V['caso']['eta']*100,1)} % "
                  "y vapor de escape más seco",
                  "El condensador concentra la mayor pérdida de energía",
                  "La calidad del agua y el control son claves para operar con seguridad"], tam=21)
    d_bibliografia(d)
    d.cierre("Agradecer y abrir preguntas.")
    d.guardar(PRES / "trabajo_02" / "ENT-01_Presentacion_individual_Equipamiento_Central_Vapor.pptx")


# --------------------------------------------------------------- ENT-02 grupal
def ent02():
    d = Deck("ENT-02")
    aut = ["Mamani Galindo Renzo Gabriel · Ramos Yapo Aquiles Taylor",
           "Siguayro Coila Dilmar Humberto · Mayta Lampa Steven Alex"]
    d.portada("Equipamiento de centrales a vapor", "Comparación de tecnologías y configuración seleccionada",
              aut, "[Expositor 1] Presentación del grupo y del tema.", "Trabajo 3 (ENT-02)")
    s = d.diapo("Objetivo e índice", "[Expositor 1] Objetivo: comparar tecnologías y justificar la "
                "configuración de una central de 50 MW. Recorrer el índice y el reparto.")
    d.vinetas(s, ["Objetivo: comparar tecnologías y justificar una configuración de central a vapor",
                  "1. Central a vapor y ciclo Rankine", "2. Clasificación de centrales",
                  "3. Combustibles: carbón, gas natural, biomasa y líquidos",
                  "4. Matriz multicriterio y decisiones", "5. Configuración y resultados", "6. Conclusiones"], tam=21)
    d_general(d, "[Expositor 1] Los cuatro circuitos.")
    d_rankine(d, "[Expositor 1] Fundamento: ciclo Rankine y problema de la humedad.")
    s = d.diapo("Clasificación de centrales a vapor", "[Expositor 2] Recorrer la tabla; destacar que las "
                "decisiones del caso salen de estos criterios.")
    d.tabla(s, [["Criterio", "Opciones"],
                ["Fuente de calor", "Carbón, gas, líquidos, biomasa, nuclear, geotérmica, solar, HRSG"],
                ["Presión", "Subcrítica (con domo) · supercrítica (un solo paso)"],
                ["Ciclo", "Simple · recalentamiento · regenerativo"],
                ["Escape", "Condensación · contrapresión · extracción (cogeneración)"],
                ["Refrigeración", "Circuito abierto · torre húmeda · aerocondensador"],
                ["Régimen", "Base · intermedia · punta"]],
            Inches(0.5), Inches(1.4), Inches(12.3), [0.22, 0.78], 17)
    s = d.diapo("Combustibles: características y equipos", "[Expositor 2] Qué exige cada combustible en "
                "equipos: manejo, combustión, cenizas y tratamiento de gases.")
    d.tabla(s, [["Combustible", "Combustión", "Ventajas", "Desventajas"],
                ["Carbón", "Pulverizado / lecho fluidizado", "Bajo costo en países productores", "Cenizas, SO₂, más CO₂"],
                ["Gas natural", "Quemadores de bajo NOₓ", "Limpio, flexible, simple", "Depende del gasoducto"],
                ["Biomasa", "Parrilla / lecho fluidizado", "CO₂ biogénico, residuos", "PCI bajo, gran volumen"],
                ["Líquidos", "Atomización", "Almacenable, respaldo", "Costo, azufre (residual)"]],
            Inches(0.5), Inches(1.4), Inches(12.3), [0.16, 0.27, 0.29, 0.28], 16)
    d_combustibles(d, "[Expositor 3] Mismo ciclo y 50 MW netos para los cuatro: comparar consumo, eficiencia "
                   "global y CO₂ por MWh. El carbón emite ~75 % más que el gas.")
    d_matriz(d, "[Expositor 3] Explicar pesos y puntajes; aclarar que son juicio técnico justificado en el "
             "expediente. Gana el gas natural con 4,65.")
    s = d.diapo("Decisiones adoptadas", "[Expositor 4] Cada decisión con su justificación.")
    d.tabla(s, [["Decisión", "Adoptado", "Por qué"],
                ["Combustible", "Gas natural", "Matriz multicriterio"],
                ["Potencia", "50 MW netos", "Escala con recalentamiento y regeneración"],
                ["Vapor vivo", f"{c(H['p_cal_MPa'],1)} MPa / {c(H['T_cal_C'],0)} °C", "Subcrítica con domo, aceros comunes"],
                ["Recalentamiento", f"{c(H['p_rh_MPa'],1)} MPa / {c(H['T_rh_C'],0)} °C", "Más η y vapor más seco"],
                ["Regeneración", "Calentador AP + desaireador", "Mejora con pocos equipos"],
                ["Condensación", "Torre húmeda, 8 kPa", "Compromiso vacío–agua"],
                ["Turbina", "AP + MP/BP", "Un recalentamiento, dos extracciones"]],
            Inches(0.5), Inches(1.35), Inches(12.3), [0.2, 0.33, 0.47], 15)
    d_pfd(d, "[Expositor 4] Recorrer el diagrama por los números de estado 1 a 10.")
    d_mejoras(d, "[Expositor 4] Efecto cuantitativo de cada mejora.")
    s = d.diapo("Conclusiones", "[Expositor 4] Cierre.")
    d.vinetas(s, ["La configuración de una central sale de comparar combustible, presión, ciclo y refrigeración",
                  "Con el mismo ciclo, el combustible cambia el consumo y sobre todo las emisiones",
                  f"Gas natural: {c(FUEL['gas']['co2_kg_MWh'],0)} kg CO₂/MWh frente a {c(FUEL['carbon']['co2_kg_MWh'],0)} del carbón",
                  f"Recalentamiento + regeneración: η del ciclo {c(V['caso']['eta']*100,1)} %",
                  f"Central de 50 MW: {c(G['m_th'],0)} t/h de vapor y {c(G['mf_th'],1)} t/h de gas"], tam=20)
    d_bibliografia(d)
    d.cierre("Preguntas: cada integrante responde sobre su parte.")
    d.guardar(PRES / "trabajo_03_grupal" / "ENT-02_Presentacion_grupal_Equipamiento_Centrales_Vapor.pptx")


# --------------------------------------------------------------- ENT-03 final
def ent03():
    d = Deck("ENT-03")
    aut = ["Mamani Galindo Renzo Gabriel · Ramos Yapo Aquiles Taylor",
           "Siguayro Coila Dilmar Humberto · Mayta Lampa Steven Alex"]
    d.portada("Central termoeléctrica a vapor de 50 MW", "Presentación final: equipamiento, cálculo y evaluación",
              aut, "[Expositor 1] Presentación final del trabajo integrado.", "Trabajo 4 (ENT-03)")
    s = d.diapo("Objetivo, alcance y caso de estudio", "[Expositor 1] Objetivo y advertencia: es un caso "
                "académico con hipótesis declaradas, no una planta medida.")
    d.vinetas(s, ["Objetivo: sustentar la configuración, el equipamiento y el cálculo de una central a vapor",
                  "Alcance: estudio académico; no es ingeniería de detalle ni una planta real",
                  "Propiedades: IAPWS-IF97 (CoolProp); todo reproducible en Python"], w=Inches(7.4), tam=19)
    d.kpi(s, Inches(8.3), Inches(1.4), Inches(4.5), "Potencia neta", f"{c(H['P_neta_MW'],0)} MW")
    d.kpi(s, Inches(8.3), Inches(3.0), Inches(4.5), "Combustible", "Gas natural")
    d.kpi(s, Inches(8.3), Inches(4.6), Inches(4.5), "Vapor vivo", f"{c(H['p_cal_MPa'],1)} MPa · {c(H['T_cal_C'],0)} °C")
    d_pfd(d, "[Expositor 1] Configuración: equipos EQ-01 a EQ-16 y estados.")
    d_matriz(d, "[Expositor 1] Por qué gas natural (resumen de la matriz).")
    d_estados(d, "[Expositor 2] Cómo se obtuvo cada estado: pares de propiedades y rendimientos "
              "isoentrópicos. Señalar en el T-s.")
    d_balance(d, "[Expositor 2] Fracciones extraídas, trabajos y calores; el balance cierra con residuo ~0.")
    d_mejoras(d, "[Expositor 2] Efecto de cada mejora sobre la eficiencia y la humedad.")
    d_caldera(d, "[Expositor 3] Caldera acuotubular: componentes y recorrido.")
    d_combustible_caso(d, "[Expositor 3] Consumo de gas, consumo específico y emisiones.")
    d_condensador(d, "[Expositor 3] Condensador, torre y caudal de agua.")
    d_electrico(d, "[Expositor 3] Balance eléctrico de bruta a neta.")
    d_sensibilidad(d, "[Expositor 4] Tendencias: más temperatura y menos presión de condensador suben la η.")
    d_energia(d, "[Expositor 4] Distribución de la energía del combustible.")
    d_control(d, "[Expositor 4] Control y protecciones principales.")
    s = d.diapo("Operación, mantenimiento y ambiente", "[Expositor 4] Resumen de los capítulos XIII y XIV.")
    d.vinetas(s, ["Arranque: purga del hogar, calentamiento gradual, vacío, rodaje, sincronización",
                  "Mantenimiento predictivo: vibraciones, termografía, aceite, química del agua",
                  "Riesgos: presión, explosión en el hogar, gas, eléctricos",
                  "Ambiente: CO₂ y NOₓ (quemadores de bajo NOₓ); SO₂ y partículas casi nulos",
                  "Agua: evaporación y purga de la torre"], tam=20)
    s = d.diapo("Conclusiones y recomendaciones", "[Expositor 4] Cierre.")
    d.vinetas(s, [f"η del ciclo {c(C['eta']*100,1)} % y η global neta {c(G['eta_g']*100,1)} %",
                  f"{c(G['m_th'],0)} t/h de vapor, {c(G['mf_th'],1)} t/h de gas, {c(COND['m_cw_kg_s'],0)} kg/s de agua de refrigeración",
                  f"El condensador evacua {c(COND['Q_MW'],1)} MW: la mayor pérdida",
                  "Gas natural: menor CO₂ y equipos más simples",
                  "Recomendado: análisis real del gas, pérdidas de presión, más calentadores, "
                  "emplazamiento concreto, comparar con ciclo combinado"], tam=19)
    d_bibliografia(d)
    d.cierre("Preguntas.")
    d.guardar(PRES / "trabajo_04_final" / "ENT-03_Presentacion_final_Central_Vapor_50MW.pptx")


if __name__ == "__main__":
    ent01()
    ent02()
    ent03()
