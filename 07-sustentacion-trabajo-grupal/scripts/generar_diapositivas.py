"""Genera las diapositivas de sustentación del trabajo grupal (calderos acuotubulares).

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

RAIZ = Path(__file__).resolve().parents[2]
ART = RAIZ / "06-articulo-cientifico-dos-columnas"
FIG = ART / "figuras"
SALIDA = RAIZ / "07-sustentacion-trabajo-grupal" / "Grupo1_Sustentacion_Calderos_Acuotubulares.pptx"

AZUL = RGBColor(0x1F, 0x3A, 0x5F)
ACENTO = RGBColor(0xC0, 0x5A, 0x1F)
GRIS = RGBColor(0x44, 0x44, 0x44)
CLARO = RGBColor(0xEE, 0xF2, 0xF7)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
FUENTE = "Calibri"

ANCHO, ALTO = Inches(13.333), Inches(7.5)


def coma(x, d=2):
    return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")


def cargar_estados():
    with open(ART / "datos" / "estados.csv", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f)]


def cargar_resultados():
    with open(ART / "datos" / "resultados.json", encoding="utf-8") as f:
        return json.load(f)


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
            r.font.color.rgb = BLANCO if i == 0 else GRIS
            c.fill.solid()
            c.fill.fore_color.rgb = AZUL if i == 0 else (CLARO if i % 2 else BLANCO)
    return t


def recuadro(slide, x, y, w, h, titulo, valor, color=AZUL):
    r = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    r.fill.solid()
    r.fill.fore_color.rgb = CLARO
    r.line.color.rgb = color
    texto(slide, x, y + Inches(0.12), w, Inches(0.5), titulo, 15, GRIS, alinear=PP_ALIGN.CENTER)
    texto(slide, x, y + Inches(0.55), w, Inches(0.8), valor, 30, color, True, PP_ALIGN.CENTER)


# ---------------------------------------------------------------- datos
estados = cargar_estados()
res = cargar_resultados()
ideal = [e for e in estados if e["modelo"] == "ideal"]
real = [e for e in estados if e["modelo"] == "no_ideal"]
h = {int(e["estado"]): float(e["h_kJ_kg"]) for e in ideal}
hr = {int(e["estado"]): float(e["h_kJ_kg"]) for e in real}
m = 10.0
wb, wt = h[2] - h[1], h[3] - h[4]
qin, qout = h[3] - h[2], h[4] - h[1]
eta = (wt - wb) / qin
wbr, wtr = hr[2] - hr[1], hr[3] - hr[4]
etar = (wtr - wbr) / (hr[3] - hr[2])

AQ, RE, DI, ST = ("Aquiles T. Ramos Yapo", "Renzo G. Mamani Galindo",
                  "Dilmar H. Siguayro Coila", "Steven A. Mayta Lampa")

# ---------------------------------------------------------------- 1 portada
s = prs.slides.add_slide(VACIA)
fondo = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, ANCHO, ALTO)
fondo.fill.solid()
fondo.fill.fore_color.rgb = AZUL
fondo.line.fill.background()
texto(s, Inches(0.8), Inches(0.6), Inches(11.7), Inches(0.5),
      "Universidad Nacional del Altiplano · Escuela Profesional de Ingeniería Mecánica Eléctrica",
      16, BLANCO)
texto(s, Inches(0.8), Inches(1.6), Inches(11.7), Inches(1.6),
      "Calderos acuotubulares en centrales termoeléctricas", 44, BLANCO, True)
texto(s, Inches(0.8), Inches(3.55), Inches(11.7), Inches(0.9),
      "Configuración, operación y balance térmico del ciclo Rankine", 26, RGBColor(0xF3, 0xC9, 0xA8))
texto(s, Inches(0.8), Inches(4.6), Inches(11.7), Inches(1.6),
      ["Aquiles Taylor Ramos Yapo · Renzo Gabriel Mamani Galindo",
       "Dilmar Humberto Siguayro Coila · Steven Alex Mayta Lampa"], 18, BLANCO)
texto(s, Inches(0.8), Inches(6.3), Inches(11.7), Inches(0.5),
      "Centrales Termoeléctricas · Docente: Walter Oswaldo Paredes Pareja · Puno, 2026",
      14, BLANCO)
s.notes_slide.notes_text_frame.text = (
    "AQUILES (≈20 s). Buenos días, ingeniero y compañeros. Somos el grupo 1 y presentamos el "
    "artículo «Calderos acuotubulares en centrales termoeléctricas». Expondremos en cuatro partes: "
    "qué es y cómo se clasifica, cómo está construido y funciona, cómo se opera con seguridad y, "
    "finalmente, el balance térmico del ciclo Rankine que alimenta.")
total_diapos.append(s)

# ---------------------------------------------------------------- 2 objetivo
s = diapositiva("Objetivo y alcance", AQ, (
    "AQUILES (≈40 s). La pregunta del trabajo es cómo la configuración y operación del caldero "
    "acuotubular determinan la entrega de vapor y cómo eso se refleja en el balance de la central. "
    "Remarcar: es un estudio documental más una simulación; NO son mediciones de una planta real. "
    "Los datos 8 MPa, 480 °C, 10 kPa y 10 kg/s los elegimos nosotros como caso analítico."))
vinetas(s, Inches(0.6), Inches(1.4), Inches(7.2), Inches(5.6), [
    "Pregunta: ¿cómo condiciona el caldero acuotubular la entrega de vapor y el balance de la central?",
    "Método: revisión documental (16 fuentes) + caso analítico reproducible",
    "Propiedades del agua: IAPWS-IF97 (CoolProp 8.0)",
    "Caso de estudio: 8 MPa · 480 °C · 10 kPa · 10 kg/s",
    "Alcance: estudio teórico — no representa mediciones de una planta",
], 22)
recuadro(s, Inches(8.5), Inches(1.6), Inches(4.2), Inches(1.5), "Eficiencia Rankine ideal", f"{coma(eta*100)} %")
recuadro(s, Inches(8.5), Inches(3.4), Inches(4.2), Inches(1.5), "Potencia neta ideal", f"{coma(m*(wt-wb)/1000)} MW")
recuadro(s, Inches(8.5), Inches(5.2), Inches(4.2), Inches(1.5), "Variante no ideal", f"{coma(etar*100)} %", ACENTO)

# ---------------------------------------------------------------- 3 definición
s = diapositiva("¿Qué es un caldero acuotubular?", AQ, (
    "AQUILES (≈45 s). Definición: el agua y la mezcla agua-vapor circulan DENTRO de los tubos; la "
    "combustión y los gases calientes van POR FUERA, en el hogar. Es lo contrario del pirotubular. "
    "Consecuencia: tubos de pequeño diámetro resisten altas presiones y se pueden armar grandes "
    "superficies de calentamiento; por eso es el estándar en centrales. Ojo: los límites de presión "
    "y capacidad dependen del diseño, no hay un número universal."))
tabla(s, Inches(0.6), Inches(1.5), Inches(12.1), [
    ["Aspecto", "Acuotubular", "Pirotubular"],
    ["Por dentro de los tubos", "Agua / mezcla agua-vapor", "Gases de combustión"],
    ["Por fuera de los tubos", "Gases calientes (hogar)", "Agua del cuerpo"],
    ["Presión y capacidad", "Altas (centrales, industria grande)", "Bajas a medias"],
    ["Agua almacenada", "Menor → respuesta más rápida", "Mayor → más inercia"],
    ["Exigencias", "Química del agua, circulación, control", "Construcción más simple"],
], [0.28, 0.38, 0.34], 17)
texto(s, Inches(0.6), Inches(5.3), Inches(12.1), Inches(1.0),
      "La comparación depende del diseño concreto: no existen límites universales de presión o capacidad.",
      16, ACENTO)

# ---------------------------------------------------------------- 4 clasificación
s = diapositiva("Clasificación", AQ, (
    "AQUILES (≈45 s). Clasificamos por: número de domos (uno o dos, superior de vapor e inferior "
    "de lodos); forma del haz de tubos (A, D, O, según la posición de domos y hogar); circulación "
    "natural (por diferencia de densidad entre descendentes frías y ascendentes calientes) o "
    "forzada con bomba; nivel de presión, hasta los supercríticos de un solo paso sin domo; y "
    "combustible. Luego paso la palabra a Renzo, que explica la construcción."))
vinetas(s, Inches(0.6), Inches(1.4), Inches(12), Inches(5.6), [
    "Por número de domos: uno o dos (domo de vapor y domo de lodos)",
    "Por disposición del haz: tipos A, D y O",
    "Por circulación:",
    "  natural — diferencia de densidad entre tubos descendentes y ascendentes",
    "  forzada / asistida — bomba de circulación; un solo paso en supercríticos (sin domo)",
    "Por presión: baja, media, alta y supercrítica",
    "Por combustible: gas natural, líquidos, carbón pulverizado, biomasa, calor residual (HRSG)",
], 22)

# ---------------------------------------------------------------- 5 componentes
s = diapositiva("Componentes y recorrido agua–vapor–gases", RE, (
    "RENZO (≈75 s). Señalar en la figura: el hogar con paredes de agua recibe el calor radiante; "
    "el domo superior separa vapor y agua; los tubos descendentes (fríos) bajan agua al domo "
    "inferior y los ascendentes (calientes) suben la mezcla: eso es la circulación natural. "
    "El vapor saturado pasa al sobrecalentador y sale hacia la turbina. Por el lado de gases: "
    "hogar → sobrecalentador → haz convectivo → economizador (precalienta el agua de "
    "alimentación) → precalentador de aire → chimenea. El recalentador existe en centrales "
    "grandes, pero nuestro caso simple no lo incluye."))
imagen(s, FIG / "caldero.png", Inches(0.4), Inches(1.3), w=Inches(8.6))
vinetas(s, Inches(9.2), Inches(1.4), Inches(3.9), Inches(5.6), [
    "Hogar y paredes de agua",
    "Domo superior (separación) e inferior",
    "Tubos descendentes y ascendentes",
    "Sobrecalentador",
    "Economizador",
    "Precalentador de aire",
    "Chimenea",
], 18)

# ---------------------------------------------------------------- 6 funcionamiento
s = diapositiva("Funcionamiento: transferencia de calor y circulación", RE, (
    "RENZO (≈75 s). El calor llega al agua en tres etapas: economizador (líquido hasta "
    "saturación), evaporador (cambio de fase a presión constante, temperatura de saturación "
    "295 °C a 8 MPa) y sobrecalentador (de vapor saturado a 480 °C). La evaporación se lleva la "
    "mayor parte del calor, casi la mitad. En el hogar domina la radiación; en los haces "
    "posteriores, la convección. La circulación natural depende de la diferencia de densidades; "
    "si falla, el tubo se sobrecalienta: por eso es crítica. Paso la palabra a Dilmar."))
filas = [["Etapa en el caldero", "Calor [kJ/kg]", "Participación"]]
partes = [("Economizador (líquido → saturación)", 1117.21),
          ("Evaporador (cambio de fase, 295 °C)", 1441.53),
          ("Sobrecalentador (→ 480 °C)", 590.92)]
tot = sum(v for _, v in partes)
for n, v in partes:
    filas.append([n, coma(v), f"{coma(100*v/tot, 1)} %"])
filas.append(["Total (calor al agua, ideal)", coma(tot), "100 %"])
tabla(s, Inches(0.6), Inches(1.5), Inches(8.0), filas, [0.56, 0.22, 0.22], 16)
vinetas(s, Inches(8.9), Inches(1.5), Inches(4.2), Inches(5.5), [
    "Hogar: predomina la radiación",
    "Haces posteriores: convección",
    "Circulación natural: agua fría baja, mezcla caliente sube",
    "Mala circulación → sobrecalentamiento del tubo",
], 18)
texto(s, Inches(0.6), Inches(4.4), Inches(8.0), Inches(1.2),
      "Capacidad del caso: 10 kg/s = 36 000 kg/h de vapor · deber térmico 31,50 MW (≈ 3 211 BHP)",
      18, AZUL, True)

# ---------------------------------------------------------------- 7 control
s = diapositiva("Instrumentación y control", DI, (
    "DILMAR (≈75 s). Variables medidas: presión del domo y del vapor, temperatura de vapor y "
    "gases, caudales de vapor, agua y combustible, nivel del domo, llama y oxígeno en gases. "
    "Control de nivel: un elemento mide solo nivel; dos elementos suman caudal de vapor; tres "
    "elementos añaden caudal de agua y corrigen el efecto de 'hinchamiento y contracción' del "
    "nivel ante cambios de carga. Combustión: relación aire-combustible y exceso de aire. "
    "Protecciones: disparo por bajo nivel de agua, falla de llama, sobrepresión (válvulas de "
    "seguridad)."))
tabla(s, Inches(0.6), Inches(1.5), Inches(7.6), [
    ["Control de nivel", "Señales usadas"],
    ["Un elemento", "Nivel del domo"],
    ["Dos elementos", "Nivel + caudal de vapor"],
    ["Tres elementos", "Nivel + caudal de vapor + caudal de agua"],
], [0.35, 0.65], 17)
vinetas(s, Inches(8.5), Inches(1.4), Inches(4.6), Inches(5.6), [
    "Presión y temperatura del vapor",
    "Caudales de vapor, agua y combustible",
    "Combustión: aire/combustible, O₂ en gases",
    "Protecciones:",
    "  bajo nivel de agua",
    "  falla de llama",
    "  sobrepresión (válvulas de seguridad)",
], 18)
texto(s, Inches(0.6), Inches(3.6), Inches(7.6), Inches(1.6),
      "Tres elementos compensa el «hinchamiento y contracción» del nivel ante cambios bruscos de carga.",
      17, ACENTO)

# ---------------------------------------------------------------- 8 agua y mantenimiento
s = diapositiva("Tratamiento de agua, purgas y mantenimiento", DI, (
    "DILMAR (≈75 s). El agua mal tratada produce incrustaciones (aislan el tubo y elevan su "
    "temperatura de metal), corrosión (oxígeno disuelto, pH) y arrastre de sólidos hacia la "
    "turbina. Tratamientos: ablandamiento/desmineralización, desaireación y dosificación "
    "química. Purgas continuas y de fondo controlan los sólidos disueltos; en el artículo "
    "calculamos un ejemplo de purga del 2 % fuera del ciclo base. Mantenimiento: limpieza, "
    "inspección de tubos, pruebas y seguimiento de tendencias. Normativa: ASME BPVC y Ley 29783 "
    "de seguridad y salud en el trabajo, citadas como marco, sin evaluación jurídica. "
    "Paso la palabra a Steven."))
tabla(s, Inches(0.6), Inches(1.5), Inches(12.1), [
    ["Problema", "Efecto", "Medida"],
    ["Incrustación", "Aísla el tubo → sobrecalentamiento del metal", "Ablandamiento / desmineralización"],
    ["Corrosión", "Adelgaza y perfora tubos", "Desaireación, control de pH y O₂"],
    ["Arrastre", "Depósitos en sobrecalentador y turbina", "Separación en domo, control de sólidos"],
    ["Sólidos disueltos", "Espuma y depósitos", "Purga continua y de fondo"],
], [0.2, 0.42, 0.38], 16)
vinetas(s, Inches(0.6), Inches(4.4), Inches(12.1), Inches(2.6), [
    "Mantenimiento: limpieza de superficies, inspección de tubos, pruebas y seguimiento de tendencias",
    "Marco normativo: ASME BPVC (diseño y seguridad) y Ley 29783 (seguridad y salud en el trabajo)",
], 18)

# ---------------------------------------------------------------- 9 ciclo
s = diapositiva("El caldero dentro del ciclo Rankine", ST, (
    "STEVEN (≈40 s). Aclaro primero: es un caso analítico, no una planta medida. El ciclo tiene "
    "cuatro estados: 1 líquido saturado a la salida del condensador (10 kPa), 2 líquido "
    "comprimido tras la bomba (8 MPa), 3 vapor sobrecalentado a la salida del caldero (480 °C), "
    "4 mezcla a la salida de la turbina. El caldero es el proceso 2→3, donde entra el calor."))
imagen(s, FIG / "ciclo.png", Inches(0.5), Inches(1.3), h=Inches(5.8))
filas = [["Estado", "p [MPa]", "T [°C]", "h [kJ/kg]", "x"]]
for e in ideal:
    x = e["x"]
    filas.append([e["estado"], coma(float(e["P_MPa"]), 2), coma(float(e["T_C"]), 1),
                  coma(float(e["h_kJ_kg"]), 1), coma(float(x), 3) if x else "—"])
tabla(s, Inches(7.6), Inches(1.6), Inches(5.4), filas, [0.16, 0.2, 0.2, 0.26, 0.18], 15)
texto(s, Inches(7.6), Inches(4.0), Inches(5.4), Inches(2.4),
      ["Propiedades: IAPWS-IF97 (CoolProp, backend IF97::Water).",
       "Caldero = proceso 2 → 3 (calor de entrada)."], 16)

# ---------------------------------------------------------------- 10 T-s
s = diapositiva("Diagrama T-s del caso ideal", ST, (
    "STEVEN (≈30 s). En el T-s: 1→2 bomba isentrópica (casi vertical, poco trabajo), 2→3 caldero "
    "a presión constante (calentamiento, la meseta de evaporación a 295 °C y sobrecalentamiento), "
    "3→4 expansión isentrópica en turbina hasta título 0,80, 4→1 condensación. Las trayectorias "
    "fueron calculadas, no dibujadas a mano entre puntos."))
imagen(s, FIG / "ts_ideal.png", Inches(2.6), Inches(1.25), h=Inches(6.05))

# ---------------------------------------------------------------- 11 balance
s = diapositiva("Balance de energía: resultados", ST, (
    "STEVEN (≈50 s). Trabajo de bomba 8 kJ/kg, turbina 1240, calor que entra 3150, sale 1918. "
    "Eficiencia ideal 39,12 % y 12,32 MW netos. Con turbina al 85 % y bomba al 80 % la eficiencia "
    "cae a 33,17 % y la potencia a 10,44 MW. Importante: el 39 % es eficiencia DEL CICLO; el 90 % "
    "del caldero es un supuesto distinto (calor al agua / energía del combustible). Su producto "
    "da ≈35,2 % combustible-eje ideal. El balance cierra con residuo prácticamente cero."))
tabla(s, Inches(0.6), Inches(1.5), Inches(8.2), [
    ["Magnitud", "Ideal", "No ideal"],
    ["Trabajo de bomba [kJ/kg]", coma(wb), coma(wbr)],
    ["Trabajo de turbina [kJ/kg]", coma(wt), coma(wtr)],
    ["Calor recibido en el caldero [kJ/kg]", coma(qin), coma(hr[3] - hr[2])],
    ["Calor rechazado [kJ/kg]", coma(qout), coma(hr[4] - hr[1])],
    ["Eficiencia del ciclo [%]", coma(eta * 100), coma(etar * 100)],
    ["Potencia neta [MW]", coma(m * (wt - wb) / 1000), coma(m * (wtr - wbr) / 1000)],
    ["Título a la salida de turbina", coma(float(ideal[3]["x"]), 3), coma(float(real[3]["x"]), 3)],
], [0.56, 0.22, 0.22], 16)
vinetas(s, Inches(9.1), Inches(1.5), Inches(4.0), Inches(5.5), [
    "η ciclo ≠ η caldero",
    "Caldero: 0,90 sobre PCI (supuesto)",
    "Combustible→eje ideal ≈ 35,2 %",
    "No ideal: turbina 0,85 · bomba 0,80",
    "Residuo del balance ≈ 0",
], 18)

# ---------------------------------------------------------------- 12 sensibilidad
s = diapositiva("Análisis de sensibilidad", ST, (
    "STEVEN (≈30 s). Barrimos cinco valores de cada variable manteniendo las demás: subir la "
    "temperatura de sobrecalentamiento o la presión del caldero aumenta la eficiencia; bajar la "
    "presión del condensador también, pero aumenta la humedad en el escape de la turbina. No es "
    "una optimización económica, solo tendencias."))
imagen(s, FIG / "sensibilidad.png", Inches(0.4), Inches(1.6), w=Inches(12.5))
texto(s, Inches(0.6), Inches(6.0), Inches(12.1), Inches(1.0),
      "Tendencias con las demás entradas constantes; no es una optimización de costos ni de dimensiones.",
      16, ACENTO)

# ---------------------------------------------------------------- 13 conclusiones
s = diapositiva("Conclusiones", ST, (
    "STEVEN (≈40 s). Cerramos: el ciclo fija cuánto calor se convierte en trabajo, pero el "
    "caldero acuotubular —su circulación, combustión, química del agua y superficies— es lo que "
    "permite entregar ese vapor de forma segura y eficiente. El cálculo Rankine es una frontera "
    "energética útil, pero no reemplaza el diseño ni la evaluación operativa del caldero. "
    "Gracias; quedamos atentos a sus preguntas."))
vinetas(s, Inches(0.6), Inches(1.4), Inches(12.1), Inches(5.6), [
    "El acuotubular permite altas presiones y grandes superficies: es el generador de vapor de las centrales",
    "Circulación, combustión, química del agua y control condicionan la operación segura",
    f"Caso analítico: η ciclo ideal {coma(eta*100)} % y {coma(m*(wt-wb)/1000)} MW netos; "
    f"con irreversibilidades {coma(etar*100)} %",
    "Mayor temperatura y presión de vapor elevan la eficiencia del ciclo",
    "El balance Rankine no sustituye el diseño ni la evaluación operativa del caldero",
], 21)

# ---------------------------------------------------------------- 14 preguntas
s = prs.slides.add_slide(VACIA)
fondo = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, ANCHO, ALTO)
fondo.fill.solid()
fondo.fill.fore_color.rgb = AZUL
fondo.line.fill.background()
texto(s, Inches(0.8), Inches(2.6), Inches(11.7), Inches(1.2), "Gracias", 54, BLANCO, True, PP_ALIGN.CENTER)
texto(s, Inches(0.8), Inches(3.9), Inches(11.7), Inches(0.8), "Preguntas y discusión", 28,
      RGBColor(0xF3, 0xC9, 0xA8), alinear=PP_ALIGN.CENTER)
s.notes_slide.notes_text_frame.text = (
    "Ronda de preguntas. Ver respuestas preparadas en guion_sustentacion.md (sección 4).")
total_diapos.append(s)

# numeración
for i, sl in enumerate(prs.slides, 1):
    if 1 < i < len(prs.slides):
        texto(sl, ANCHO - Inches(1.2), ALTO - Inches(0.55), Inches(0.9), Inches(0.4), f"{i}", 12,
              GRIS, alinear=PP_ALIGN.RIGHT)

prs.save(SALIDA)
print(f"Guardado: {SALIDA.relative_to(RAIZ)} ({len(prs.slides)} diapositivas)")
