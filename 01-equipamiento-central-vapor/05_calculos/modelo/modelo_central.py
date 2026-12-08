"""Memoria de cálculo reproducible del Trabajo 01 (CALC-01 a CALC-15).

Caso de estudio académico: central a vapor de 50 MW netos con recalentamiento y
regeneración (un calentador cerrado de alta presión y un desaireador abierto).
Propiedades del agua: IAPWS-IF97 mediante CoolProp (backend IF97::Water).

Uso, desde la raíz del repositorio:
    python 01-equipamiento-central-vapor/05_calculos/modelo/modelo_central.py

Escribe:
    05_calculos/modelo/resultados.json
    05_calculos/modelo/estados_caso.csv
    09_informe/latex/datos/valores.tex      (macros \\V... con las cifras)
    09_informe/latex/datos/*.tex            (tablas)
    09_informe/latex/figuras/*.pdf          (gráficos vectoriales)
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import CoolProp
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from CoolProp.CoolProp import PropsSI  # noqa: E402

T01 = Path(__file__).resolve().parents[2]
MOD = T01 / "05_calculos" / "modelo"
TEX = T01 / "09_informe" / "latex"
DAT = TEX / "datos"
FIG = TEX / "figuras"
DAT.mkdir(exist_ok=True)
FIG.mkdir(exist_ok=True)

F = "IF97::Water"
K = 273.15

plt.rcParams.update({
    "font.family": "serif", "font.size": 9, "axes.grid": True, "grid.alpha": 0.3,
    "savefig.bbox": "tight", "pdf.fonttype": 42,
})

# ------------------------------------------------------------------ hipótesis
H = {
    "P_neta_MW": 50.0,        # potencia eléctrica neta objetivo
    "p_cal_MPa": 12.5,        # presión de vapor vivo
    "T_cal_C": 540.0,         # temperatura de vapor vivo
    "p_rh_MPa": 2.5,          # presión de recalentamiento / extracción AP
    "T_rh_C": 540.0,          # temperatura de recalentamiento
    "p_da_MPa": 0.5,          # presión del desaireador
    "p_cond_kPa": 8.0,        # presión del condensador
    "eta_t": 0.87,            # rendimiento isoentrópico de turbina (AP y BP)
    "eta_b": 0.80,            # rendimiento isoentrópico de bombas
    "eta_gen": 0.985,         # rendimiento conjunto mecánico + generador
    "eta_motor": 0.95,        # rendimiento de motores de bombas
    "aux_frac": 0.02,         # otros auxiliares eléctricos (fracción de la bruta)
    "eta_trafo": 0.995,       # rendimiento del transformador elevador
    "dT_cw_K": 10.0,          # salto de temperatura del agua de refrigeración
    "cp_cw": 4.18,            # kJ/(kg K)
    "purga_frac": 0.01,       # purga continua respecto al vapor generado
}

# Combustibles: PCI y factor de emisión por defecto IPCC 2006 (vol. 2, cap. 1);
# rendimiento de caldera sobre PCI: hipótesis académica por tecnología.
COMB = {
    "gas":     {"nombre": "Gas natural", "PCI": 48.0, "EF": 56100, "eta_cal": 0.90, "bio": False},
    "carbon":  {"nombre": "Carbón bituminoso", "PCI": 25.8, "EF": 94600, "eta_cal": 0.87, "bio": False},
    "residual": {"nombre": "Petróleo residual", "PCI": 40.4, "EF": 77400, "eta_cal": 0.88, "bio": False},
    "biomasa": {"nombre": "Biomasa (madera)", "PCI": 15.6, "EF": 112000, "eta_cal": 0.80, "bio": True},
}


def hp(p, T):            # p [Pa], T [K]
    return PropsSI("H", "P", p, "T", T, F) / 1e3


def sp(p, T):
    return PropsSI("S", "P", p, "T", T, F) / 1e3


def h_ps(p, s):
    return PropsSI("H", "P", p, "S", s * 1e3, F) / 1e3


def sat(p, q, prop):
    v = PropsSI(prop, "P", p, "Q", q, F)
    return v / 1e3 if prop in ("H", "S") else v


def estado(p, h):
    T = PropsSI("T", "P", p, "H", h * 1e3, F)
    s = PropsSI("S", "P", p, "H", h * 1e3, F) / 1e3
    v = 1 / PropsSI("D", "P", p, "H", h * 1e3, F)
    hf, hg = sat(p, 0, "H"), sat(p, 1, "H") if p < 22.064e6 else (None, None)
    x = (h - hf) / (hg - hf) if hf is not None and hf - 1e-6 <= h <= hg + 1e-6 else None
    return {"p": p, "T": T - K, "h": h, "s": s, "v": v, "x": x}


def turbina(p_in, h_in, p_out, eta):
    s_in = PropsSI("S", "P", p_in, "H", h_in * 1e3, F) / 1e3
    h_s = h_ps(p_out, s_in)
    return h_in - eta * (h_in - h_s), h_s


def bomba(p_in, h_in, p_out, eta):
    s_in = PropsSI("S", "P", p_in, "H", h_in * 1e3, F) / 1e3
    h_s = h_ps(p_out, s_in)
    return h_in + (h_s - h_in) / eta, h_s


# ------------------------------------------------------------------ ciclos comparados
def rankine_simple(pc, Tc, pk, et=1.0, eb=1.0):
    h1 = sat(pk, 0, "H")
    h2, _ = bomba(pk, h1, pc, eb)
    h3 = hp(pc, Tc + K)
    h4, _ = turbina(pc, h3, pk, et)
    wt, wb, qi = h3 - h4, h2 - h1, h3 - h2
    return {"wt": wt, "wb": wb, "qin": qi, "qout": h4 - h1, "eta": (wt - wb) / qi,
            "x_esc": estado(pk, h4)["x"]}


def rankine_rh(pc, Tc, prh, Trh, pk, et, eb):
    h1 = sat(pk, 0, "H")
    h2, _ = bomba(pk, h1, pc, eb)
    h3 = hp(pc, Tc + K)
    h4, _ = turbina(pc, h3, prh, et)
    h5 = hp(prh, Trh + K)
    h6, _ = turbina(prh, h5, pk, et)
    wt, wb = (h3 - h4) + (h5 - h6), h2 - h1
    qi = (h3 - h2) + (h5 - h4)
    return {"wt": wt, "wb": wb, "qin": qi, "qout": h6 - h1, "eta": (wt - wb) / qi,
            "x_esc": estado(pk, h6)["x"]}


def caso(H, T_cal=None, p_cond=None):
    """Ciclo con recalentamiento + calentador cerrado AP + desaireador (por kg de vapor vivo)."""
    pc = H["p_cal_MPa"] * 1e6
    Tc = (T_cal if T_cal is not None else H["T_cal_C"]) + K
    prh, Trh = H["p_rh_MPa"] * 1e6, H["T_rh_C"] + K
    pda = H["p_da_MPa"] * 1e6
    pk = (p_cond if p_cond is not None else H["p_cond_kPa"]) * 1e3
    et, eb = H["eta_t"], H["eta_b"]

    h = {}
    h[1] = sat(pk, 0, "H")                         # salida del condensador
    h[2], _ = bomba(pk, h[1], pda, eb)             # bomba de condensado
    h[3] = sat(pda, 0, "H")                        # salida del desaireador
    h[4], _ = bomba(pda, h[3], pc, eb)             # bomba de alimentación
    T5 = PropsSI("T", "P", prh, "Q", 0, F)         # TTD = 0 en el calentador AP
    h[5] = hp(pc, T5)                              # entrada a la caldera
    h[6] = hp(pc, Tc)                              # vapor vivo
    h[7], _ = turbina(pc, h[6], prh, et)           # escape AP / extracción
    h[8] = hp(prh, Trh)                            # salida del recalentador
    h[9], _ = turbina(prh, h[8], pda, et)          # extracción al desaireador
    h[10], _ = turbina(pda, h[9], pk, et)          # escape BP
    h[11] = sat(prh, 0, "H")                       # drenaje del calentador AP
    h[12] = h[11]                                  # tras la válvula, a p_da
    p = {1: pk, 2: pda, 3: pda, 4: pc, 5: pc, 6: pc, 7: prh, 8: prh, 9: pda, 10: pk,
         11: prh, 12: pda}

    y1 = (h[5] - h[4]) / (h[7] - h[11])
    y2 = (h[3] - y1 * h[12] - (1 - y1) * h[2]) / (h[9] - h[2])
    yc = 1 - y1 - y2
    wt = (h[6] - h[7]) + (1 - y1) * (h[8] - h[9]) + yc * (h[9] - h[10])
    wb_c, wb_a = yc * (h[2] - h[1]), h[4] - h[3]
    wb = wb_c + wb_a
    qi = (h[6] - h[5]) + (1 - y1) * (h[8] - h[7])
    qo = yc * (h[10] - h[1])
    est = {i: estado(p[i], h[i]) for i in h}
    return {"h": h, "p": p, "est": est, "y1": y1, "y2": y2, "yc": yc, "wt": wt,
            "wb": wb, "wb_c": wb_c, "wb_a": wb_a, "qin": qi, "qout": qo,
            "eta": (wt - wb) / qi, "residuo": qi - qo - (wt - wb)}


def planta(c, H, comb):
    """Escala el ciclo a la potencia neta objetivo y agrega caldera y combustible."""
    eg, em, ax, etr = H["eta_gen"], H["eta_motor"], H["aux_frac"], H["eta_trafo"]
    # P_neta = m*wt*eg*(1-ax)*etr - m*wb/em*etr  →  despeje de m
    por_kg = c["wt"] * eg * (1 - ax) * etr - c["wb"] / em * etr
    m = H["P_neta_MW"] * 1e3 / por_kg
    P_bruta = m * c["wt"] * eg / 1e3
    P_bombas = m * c["wb"] / em / 1e3
    P_aux = ax * P_bruta
    P_trafo = (P_bruta - P_bombas - P_aux) * (1 - etr)
    Q_in = m * c["qin"] / 1e3
    Q_comb = Q_in / comb["eta_cal"]
    mf = Q_comb * 1e3 / (comb["PCI"] * 1e3)                    # kg/s
    eta_g = H["P_neta_MW"] / Q_comb
    co2_t_h = Q_comb * 3600 / 1e6 * comb["EF"] / 1e3          # t/h (MWh→TJ: ×3.6e-3)
    return {"m": m, "m_th": m * 3.6, "P_bruta": P_bruta, "P_bombas": P_bombas,
            "P_aux": P_aux, "P_trafo": P_trafo, "Q_in": Q_in, "Q_comb": Q_comb,
            "Q_perd_cal": Q_comb - Q_in, "mf": mf, "mf_th": mf * 3.6, "eta_g": eta_g,
            "heat_rate": 3600 / eta_g, "co2_t_h": co2_t_h,
            "co2_kg_MWh": co2_t_h * 1e3 / H["P_neta_MW"]}


# ------------------------------------------------------------------ cálculo principal
pc, pk = H["p_cal_MPa"] * 1e6, H["p_cond_kPa"] * 1e3
C = caso(H)
G = planta(C, H, COMB["gas"])
m = G["m"]

# CALC-03 a CALC-06: comparación de configuraciones a iguales condiciones extremas
var = {
    "ideal": rankine_simple(pc, H["T_cal_C"] + 0, pk),
    "real": rankine_simple(pc, H["T_cal_C"], pk, H["eta_t"], H["eta_b"]),
    "rh": rankine_rh(pc, H["T_cal_C"], H["p_rh_MPa"] * 1e6, H["T_rh_C"], pk, H["eta_t"], H["eta_b"]),
    "caso": {"wt": C["wt"], "wb": C["wb"], "qin": C["qin"], "qout": C["qout"], "eta": C["eta"],
             "x_esc": C["est"][10]["x"]},
}

# CALC-11/12: condensador y refrigeración
Q_cond = m * C["qout"] / 1e3                                   # MW
m_cw = Q_cond * 1e3 / (H["cp_cw"] * H["dT_cw_K"])              # kg/s
hfg_amb = (PropsSI("H", "T", 30 + K, "Q", 1, F) - PropsSI("H", "T", 30 + K, "Q", 0, F)) / 1e3
evap = Q_cond * 1e3 / hfg_amb                                  # kg/s, cota superior
m_vap_cond = m * C["yc"]
# CALC-01: masa y purga
purga = H["purga_frac"] * m
# Velocidades / caudales volumétricos de referencia
v6 = C["est"][6]["v"]
v10 = C["est"][10]["v"]

# Pruebas de cierre
assert abs(C["residuo"]) < 1e-6, C["residuo"]
assert 0 < C["y1"] < 0.3 and 0 < C["y2"] < 0.3

# Sensibilidades
T_rng = np.arange(480, 601, 20)
pk_rng = np.array([5, 6, 8, 10, 12, 15])
sens_T = [caso(H, T_cal=t)["eta"] for t in T_rng]
sens_p = [caso(H, p_cond=x)["eta"] for x in pk_rng]

# Comparación de combustibles (mismo ciclo)
fuel = {k: planta(C, H, v) for k, v in COMB.items()}

# ------------------------------------------------------------------ salidas
def coma(x, d=2):
    s = f"{x:,.{d}f}"
    s = s.replace(",", "X").replace(".", "{,}").replace("X", "\\,")
    return s


macros = {}


def M(nombre, valor, d=2):
    macros[nombre] = coma(valor, d)


M("Pneta", H["P_neta_MW"], 0); M("pcal", H["p_cal_MPa"], 1); M("Tcal", H["T_cal_C"], 0)
M("prh", H["p_rh_MPa"], 1); M("Trh", H["T_rh_C"], 0); M("pda", H["p_da_MPa"], 1)
M("pcond", H["p_cond_kPa"], 0); M("etat", H["eta_t"], 2); M("etab", H["eta_b"], 2)
M("etagen", H["eta_gen"], 3); M("etamot", H["eta_motor"], 2); M("auxfrac", H["aux_frac"] * 100, 0)
M("etatrafo", H["eta_trafo"], 3); M("dTcw", H["dT_cw_K"], 0); M("purgafrac", H["purga_frac"] * 100, 0)
M("yuno", C["y1"], 4); M("ydos", C["y2"], 4); M("ycond", C["yc"], 4)
M("wt", C["wt"]); M("wb", C["wb"]); M("wbc", C["wb_c"]); M("wba", C["wb_a"])
M("wn", C["wt"] - C["wb"]); M("qin", C["qin"]); M("qout", C["qout"])
M("etaciclo", C["eta"] * 100); M("residuo", abs(C["residuo"]) * 1e9, 3)
M("m", m, 2); M("mth", G["m_th"], 1); M("Pbruta", G["P_bruta"]); M("Pbombas", G["P_bombas"])
M("Paux", G["P_aux"]); M("Ptrafo", G["P_trafo"], 3); M("Qin", G["Q_in"]); M("Qcomb", G["Q_comb"])
M("Qperdcal", G["Q_perd_cal"]); M("mf", G["mf"], 3); M("mfth", G["mf_th"], 2)
M("etaglobal", G["eta_g"] * 100); M("heatrate", G["heat_rate"], 0); M("COtph", G["co2_t_h"], 1)
M("COkgMWh", G["co2_kg_MWh"], 0); M("etacal", COMB["gas"]["eta_cal"] * 100, 0)
M("PCIgas", COMB["gas"]["PCI"], 1); M("EFgas", COMB["gas"]["EF"], 0)
M("Qcond", Q_cond); M("mcw", m_cw, 0); M("mcwth", m_cw * 3.6, 0); M("evap", evap, 1)
M("evapth", evap * 3.6, 1); M("mvapcond", m_vap_cond, 2); M("purga", purga, 3)
M("purgath", purga * 3.6, 2); M("vsix", v6, 4); M("vdiez", v10, 2)
M("Vsix", m * v6, 2); M("Vdiez", m_vap_cond * v10, 0)
M("xesc", C["est"][10]["x"], 3); M("Tsatcond", C["est"][1]["T"], 1)
M("Tcinco", C["est"][5]["T"], 1); M("hfgamb", hfg_amb, 0)
M("rechazopct", Q_cond / G["Q_comb"] * 100, 1)
M("Pbrutaperd", (1 - H["eta_gen"]) * m * C["wt"] / 1e3 / H["eta_gen"] * H["eta_gen"], 2)
M("Wtmec", m * C["wt"] / 1e3)
M("Pgenperd", m * C["wt"] / 1e3 * (1 - H["eta_gen"]))
P_motperd = G["P_bombas"] - m * C["wb"] / 1e3          # pérdidas en motores de bombas
M("Pmotperd", P_motperd, 3)
cierre = G["Q_perd_cal"] + Q_cond + m * C["wt"] / 1e3 * (1 - H["eta_gen"]) + G["P_trafo"] + G["P_aux"] + P_motperd + H["P_neta_MW"]
assert abs(cierre - G["Q_comb"]) < 1e-6, (cierre, G["Q_comb"])
for k, v in var.items():
    nm = {"ideal": "I", "real": "R", "rh": "RH", "caso": "C"}[k]
    M(f"eta{nm}", v["eta"] * 100); M(f"wn{nm}", v["wt"] - v["wb"], 1); M(f"qin{nm}", v["qin"], 1)
    M(f"x{nm}", v["x_esc"], 3)
M("Tsens", min(sens_T) * 100); M("TsensMax", max(sens_T) * 100)
M("psensMin", min(sens_p) * 100); M("psensMax", max(sens_p) * 100)
M("detaT", (sens_T[-1] - sens_T[0]) * 100 / ((T_rng[-1] - T_rng[0]) / 10), 2)
M("version", float(CoolProp.__version__.split(".")[0]), 0)
macros["coolprop"] = CoolProp.__version__

lineas = ["% Generado por 05_calculos/modelo/modelo_central.py. No editar a mano."]
for k, v in macros.items():
    nombre = "V" + "".join(ch for ch in k if ch.isalpha())
    lineas.append(f"\\newcommand{{\\{nombre}}}{{{v}}}")
nombres = [l.split("{")[1] for l in lineas[1:]]
assert len(nombres) == len(set(nombres)), "macros duplicadas"
(DAT / "valores.tex").write_text("\n".join(lineas) + "\n", encoding="utf-8")

# Tabla de estados
desc = {1: "Salida del condensador", 2: "Salida bomba de condensado", 3: "Salida del desaireador",
        4: "Salida bomba de alimentación", 5: "Entrada a la caldera", 6: "Vapor vivo (salida SH)",
        7: "Escape AP / extracción", 8: "Salida del recalentador", 9: "Extracción al desaireador",
        10: "Escape de turbina BP", 11: "Drenaje calentador AP", 12: "Drenaje tras válvula"}
filas = []
with open(MOD / "estados_caso.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["estado", "descripcion", "p_kPa", "T_C", "h_kJ_kg", "s_kJ_kgK", "v_m3_kg", "x"])
    for i in range(1, 13):
        e = C["est"][i]
        w.writerow([i, desc[i], e["p"] / 1e3, e["T"], e["h"], e["s"], e["v"], e["x"] if e["x"] is not None else ""])
        pk_ = e["p"] / 1e3
        ptxt = coma(pk_ / 1e3, 2) + "~MPa" if pk_ >= 100 else coma(pk_, 0) + "~kPa"
        xt = coma(e["x"], 3) if e["x"] is not None and 0 < e["x"] < 1 else ("0" if e["x"] is not None and e["x"] < 1e-6 else "--")
        filas.append(f"{i} & {desc[i]} & {ptxt} & {coma(e['T'], 1)} & {coma(e['h'], 1)} & {coma(e['s'], 4)} & {xt} \\\\")
(DAT / "tabla_estados.tex").write_text("\n".join(filas) + "\n", encoding="utf-8")

# Tabla de combustibles
filas = []
for k, v in COMB.items():
    r = fuel[k]
    co2 = coma(r["co2_kg_MWh"], 0) + ("\\textsuperscript{a}" if v["bio"] else "")
    filas.append(f"{v['nombre']} & {coma(v['PCI'], 1)} & {coma(v['eta_cal']*100, 0)} & "
                 f"{coma(r['Q_comb'], 1)} & {coma(r['mf_th'], 1)} & {coma(r['eta_g']*100, 1)} & {co2} \\\\")
(DAT / "tabla_combustibles.tex").write_text("\n".join(filas) + "\n", encoding="utf-8")

res = {"hipotesis": H, "combustibles": COMB, "coolprop": CoolProp.__version__,
       "ciclo": {k: v for k, v in C.items() if k not in ("est", "h", "p")},
       "entalpias": C["h"], "planta_gas": G, "variantes": var,
       "condensador": {"Q_MW": Q_cond, "m_cw_kg_s": m_cw, "evap_max_kg_s": evap},
       "comparacion_combustibles": fuel,
       "sensibilidad_T": dict(zip(map(float, T_rng), sens_T)),
       "sensibilidad_pcond": dict(zip(map(float, pk_rng), sens_p))}
(MOD / "resultados.json").write_text(json.dumps(res, indent=2, ensure_ascii=False, default=float),
                                     encoding="utf-8")

# ------------------------------------------------------------------ figuras
def domo():
    Tc = np.linspace(1 + K, 373.9 + K, 200)
    sf = [PropsSI("S", "T", t, "Q", 0, F) / 1e3 for t in Tc]
    sg = [PropsSI("S", "T", t, "Q", 1, F) / 1e3 for t in Tc]
    return np.r_[sf, sg[::-1]], np.r_[Tc, Tc[::-1]] - K


def isobara(p, h_a, h_b, n=60):
    hs = np.linspace(h_a, h_b, n)
    s = [PropsSI("S", "P", p, "H", x * 1e3, F) / 1e3 for x in hs]
    T = [PropsSI("T", "P", p, "H", x * 1e3, F) - K for x in hs]
    return s, T


ds, dT = domo()
# FIG-04: Rankine ideal simple
fig, ax = plt.subplots(figsize=(5.2, 3.8))
ax.plot(ds, dT, color="0.5", lw=1, label="Curva de saturación")
h1 = sat(pk, 0, "H"); s1 = sat(pk, 0, "S")
h2s, _ = bomba(pk, h1, pc, 1.0); h3 = hp(pc, H["T_cal_C"] + K); s3 = sp(pc, H["T_cal_C"] + K)
h4s = h_ps(pk, s3)
s_b, T_b = isobara(pc, h2s, h3, 120)
ax.plot(s_b, T_b, color="tab:blue", lw=1.6)
ax.plot([s1, s1], [estado(pk, h1)["T"], estado(pc, h2s)["T"]], color="tab:blue", lw=1.6)
ax.plot([s3, s3], [H["T_cal_C"], estado(pk, h4s)["T"]], color="tab:blue", lw=1.6)
s_k, T_k = isobara(pk, h4s, h1)
ax.plot(s_k, T_k, color="tab:blue", lw=1.6)
for lab, (s_, T_) in {"1": (s1, estado(pk, h1)["T"]), "2": (s1, estado(pc, h2s)["T"]),
                      "3": (s3, H["T_cal_C"]), "4": (s3, estado(pk, h4s)["T"])}.items():
    ax.plot(s_, T_, "ko", ms=3)
    ax.annotate(lab, (s_, T_), xytext=(5, 3), textcoords="offset points", fontsize=10, weight="bold")
ax.set_xlabel("Entropía específica $s$ [kJ/(kg K)]"); ax.set_ylabel("Temperatura $T$ [°C]")
ax.set_xlim(0, 9); ax.set_ylim(0, 600); ax.legend(loc="upper left", fontsize=8)
fig.savefig(FIG / "FIG-04_ts_ideal.pdf"); plt.close(fig)

# FIG-05: T-s del caso de estudio (recalentamiento + regeneración)
E = C["est"]
fig, ax = plt.subplots(figsize=(6.0, 4.3))
ax.plot(ds, dT, color="0.5", lw=1)
tramos = [(pc, C["h"][4], C["h"][6], "Caldera (4→6)"), (H["p_rh_MPa"] * 1e6, C["h"][7], C["h"][8], "Recalentador (7→8)"),
          (pk, C["h"][10], C["h"][1], "Condensador (10→1)"), (H["p_da_MPa"] * 1e6, C["h"][2], C["h"][3], None)]
for p_, a, b, lab in tramos:
    s_, T_ = isobara(p_, a, b, 120)
    ax.plot(s_, T_, color="tab:blue", lw=1.6)
for a, b in [(6, 7), (8, 9), (9, 10), (1, 2), (3, 4)]:
    ax.plot([E[a]["s"], E[b]["s"]], [E[a]["T"], E[b]["T"]], color="tab:red", lw=1.4, ls="--")
for i in [1, 3, 4, 5, 6, 7, 8, 9, 10]:
    ax.plot(E[i]["s"], E[i]["T"], "ko", ms=3)
    off = {1: (-12, 2), 3: (-12, 4), 4: (5, -8), 5: (-14, 2), 9: (5, 2)}.get(i, (5, 3))
    ax.annotate(str(i), (E[i]["s"], E[i]["T"]), xytext=off, textcoords="offset points", fontsize=9, weight="bold")
ax.plot([], [], color="tab:blue", lw=1.6, label="Procesos a presión constante")
ax.plot([], [], color="tab:red", lw=1.4, ls="--", label="Expansión / compresión real (cuerda)")
ax.set_xlabel("Entropía específica $s$ [kJ/(kg K)]"); ax.set_ylabel("Temperatura $T$ [°C]")
ax.set_xlim(0, 9); ax.set_ylim(0, 600); ax.legend(loc="upper left", fontsize=8)
fig.savefig(FIG / "FIG-05_ts_caso.pdf"); plt.close(fig)

# FIG-06: diagrama p-h del caso
fig, ax = plt.subplots(figsize=(6.0, 4.0))
pp = np.logspace(np.log10(3e3), np.log10(22.05e6), 300)
ax.plot([sat(x, 0, "H") for x in pp], pp / 1e6, color="0.5", lw=1)
ax.plot([sat(x, 1, "H") for x in pp], pp / 1e6, color="0.5", lw=1)
orden = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 1]
ax.plot([E[i]["h"] for i in orden], [E[i]["p"] / 1e6 for i in orden], "-o", color="tab:blue", ms=3, lw=1.3)
for i in range(1, 11):
    ax.annotate(str(i), (E[i]["h"], E[i]["p"] / 1e6), xytext=(4, 3), textcoords="offset points", fontsize=8)
ax.set_yscale("log"); ax.set_xlabel("Entalpía específica $h$ [kJ/kg]"); ax.set_ylabel("Presión $p$ [MPa]")
fig.savefig(FIG / "FIG-06_ph_caso.pdf"); plt.close(fig)

# FIG-13: comparación de configuraciones
fig, ax = plt.subplots(figsize=(5.6, 3.0))
labs = ["Rankine ideal", "Rankine real", "Real con\nrecalentamiento", "Caso: recal. +\nregeneración"]
vals = [var[k]["eta"] * 100 for k in ("ideal", "real", "rh", "caso")]
b = ax.bar(labs, vals, color=["0.75", "0.55", "tab:blue", "tab:orange"])
for r, v in zip(b, vals):
    ax.text(r.get_x() + r.get_width() / 2, v + 0.4, f"{v:.1f} %".replace(".", ","), ha="center", fontsize=8)
ax.set_ylabel("Rendimiento térmico del ciclo [%]"); ax.set_ylim(0, 50)
fig.savefig(FIG / "FIG-13_comparacion_ciclos.pdf"); plt.close(fig)

# FIG-14: sensibilidad
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.4, 2.8))
a1.plot(T_rng, np.array(sens_T) * 100, "o-", color="tab:blue", ms=3)
a1.set_xlabel("Temperatura de vapor vivo [°C]"); a1.set_ylabel("Rendimiento del ciclo [%]")
a2.plot(pk_rng, np.array(sens_p) * 100, "s-", color="tab:red", ms=3)
a2.set_xlabel("Presión del condensador [kPa]")
fig.tight_layout(); fig.savefig(FIG / "FIG-14_sensibilidad.pdf"); plt.close(fig)

# FIG-15: combustibles
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.4, 2.8))
nom = [COMB[k]["nombre"].replace(" ", "\n", 1) for k in COMB]
a1.bar(nom, [fuel[k]["mf_th"] for k in COMB], color="0.55")
a1.set_ylabel("Consumo de combustible [t/h]")
a2.bar(nom, [fuel[k]["co2_kg_MWh"] for k in COMB],
       color=["tab:blue", "0.3", "0.55", "tab:green"], hatch=["", "", "", "//"])
a2.set_ylabel("CO$_2$ de combustión [kg/MWh]")
for a in (a1, a2):
    a.tick_params(axis="x", labelsize=7)
fig.tight_layout(); fig.savefig(FIG / "FIG-15_combustibles.pdf"); plt.close(fig)

print(f"η ciclo = {C['eta']*100:.2f} %  |  m = {m:.2f} kg/s  |  η global = {G['eta_g']*100:.2f} %")
print(f"y1 = {C['y1']:.4f}, y2 = {C['y2']:.4f}, residuo = {C['residuo']:.2e}")
print({k: round(v['eta'] * 100, 2) for k, v in var.items()})
