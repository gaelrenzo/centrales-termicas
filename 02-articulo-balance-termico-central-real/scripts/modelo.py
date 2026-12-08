"""Balance térmico de una central a vapor real: C.T. Igarapé (CEMIG, Brasil).

Datos de operación: Fraga et al. (2018), Braz. J. Chem. Eng. 35(4) 1395-1403,
tablas 1, 2, 4 y 5 (presión, temperatura, caudales y combustible).
Las propiedades se recalculan con IAPWS-IF97 (CoolProp, backend IF97::Water)
a partir de p y T reportadas; los estados saturados se fijan con p y título.

Ejecutar: python scripts/modelo.py   (desde cualquier directorio)
Unidades internas SI: Pa, K, J/kg. Salidas en MPa, K, kJ/kg, MW.
"""
from pathlib import Path
import csv
import json
import numpy as np
import matplotlib
matplotlib.use('pdf')
import matplotlib.pyplot as plt
import CoolProp
from CoolProp.CoolProp import PropsSI

ROOT = Path(__file__).resolve().parents[1]
DAT, FIG = ROOT / 'datos', ROOT / 'figuras'
DAT.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
F = 'IF97::Water'
MPa = 1e6

# ---------------------------------------------------------------- datos reales
# (id, p [MPa], T [K], tipo, descripción). tipo: pt | liq (líquido saturado)
# | vap (vapor saturado) | ph (mezcla: se adopta h reportada)
DATOS = [
    ('1', 0.0474, 319.15, 'pt', 'Salida de condensado (pozo caliente)'),
    ('2', 1.965, 320.15, 'pt', 'Descarga de la bomba de condensado (CEP)'),
    ('3', 1.965, 343.15, 'pt', 'Salida del calentador LPH1'),
    ('4', 1.965, 378.15, 'pt', 'Salida del calentador LPH2'),
    ('5', 0.489, 424.15, 'liq', 'Salida del desaireador (DE)'),
    ('6', 15.988, 428.15, 'pt', 'Descarga de la bomba de alimentación (BFP)'),
    ('7', 15.988, 463.15, 'pt', 'Salida del calentador HPH1'),
    ('8', 15.988, 508.15, 'pt', 'Salida del calentador HPH2'),
    ('9', 15.302, 508.15, 'pt', 'Entrada al economizador'),
    ('10', 14.909, 526.65, 'pt', 'Salida del economizador'),
    ('11', 14.909, None, 'vap', 'Vapor saturado del domo'),
    ('12', 13.635, 804.15, 'pt', 'Salida del sobrecalentador'),
    ('13', 12.948, 802.65, 'pt', 'Entrada a la turbina de alta (HPT)'),
    ('14', 3.239, 688.65, 'pt', 'Escape de la HPT'),
    ('16', 3.239, 810.65, 'pt', 'Salida del recalentador / entrada MPT'),
    ('19', 0.0114, None, 'ph', 'Escape de la LPT al condensador'),
    ('I', 0.0474, None, 'vap', 'Extracción I (LPT) a LPH1'),
    ('II', 0.131, 437.65, 'pt', 'Extracción II (LPT) a LPH2'),
    ('III', 0.592, 592.65, 'pt', 'Extracción III (MPT) al desaireador'),
    ('IV', 1.376, 695.15, 'pt', 'Extracción IV (MPT) a HPH1'),
    ('A', 3.239, None, 'liq', 'Drenaje de HPH2 hacia HPH1'),
    ('B', 1.376, None, 'liq', 'Drenaje de HPH1 hacia el desaireador'),
    ('C', 0.131, None, 'liq', 'Drenaje de LPH2 hacia LPH1'),
    ('D', 0.0474, None, 'liq', 'Drenaje de LPH1 al condensador'),
]
H19_REP = 2436.88  # kJ/kg; mezcla húmeda: p y T no la fijan (Fraga et al., tabla 5)
M5, M20 = 114.72, 2.78          # kg/s, caudales medidos (tabla 1)
MF, PCI, TF = 7.917, 40166.4, 413.15  # combustible: kg/s, kJ/kg, K (tabla 4)
T_RIO, T_SH = 290.15, 804.15    # K, focos para Carnot (como en la fuente)
# Valores publicados por la fuente para contraste (tabla 5 y texto)
PUB_h = {'1': 192.65, '2': 198.50, '3': 294.60, '4': 441.58, '5': 636.57,
         '6': 663.31, '7': 814.59, '8': 1016.20, '9': 1016.04, '10': 1102.65,
         '11': 2613.45, '12': 3414.30, '13': 3417.74, '14': 3263.00,
         '16': 3539.07, '19': 2436.88, 'I': 2642.99, 'II': 2803.37,
         'III': 3102.80, 'IV': 3305.79, 'A': 1028.73, 'B': 826.55,
         'C': 449.84, 'D': 334.90}
PUB_s = {'1': .652, '2': .664, '3': .954, '4': 1.362, '5': 1.852, '6': 1.875,
         '7': 2.215, '8': 2.630, '9': 2.631, '10': 2.825, '11': 5.317,
         '12': 6.518, '13': 6.544, '14': 6.935, '16': 7.305, '19': 7.632,
         'I': 7.611, 'II': 7.554, 'III': 7.450, 'IV': 7.382, 'A': 2.685,
         'B': 2.276, 'C': 1.389, 'D': 1.075}
PUB_m = {'I': 2.89, 'II': 5.76, 'III': 6.02, 'IV': 6.16, 'V': 10.35,
         '1': 92.20, '19': 83.55, '15': 104.37}
PUB = dict(WT=120.73, We=117.12, eta=36.8, etaB=95.6, carnot=63.9, cond=58.1)


def sat(p, x):
    return dict(T=PropsSI('T', 'P', p, 'Q', x, F), h=PropsSI('H', 'P', p, 'Q', x, F),
                s=PropsSI('S', 'P', p, 'Q', x, F), v=1 / PropsSI('D', 'P', p, 'Q', x, F), x=x)


def pt(p, T):
    return dict(T=T, h=PropsSI('H', 'P', p, 'T', T, F), s=PropsSI('S', 'P', p, 'T', T, F),
                v=1 / PropsSI('D', 'P', p, 'T', T, F), x=None)


def ph(p, h):
    l, g = sat(p, 0), sat(p, 1)
    if l['h'] <= h <= g['h']:
        return sat(p, (h - l['h']) / (g['h'] - l['h']))
    T = PropsSI('T', 'P', p, 'H', h, F)
    return pt(p, T)


def ps(p, s):
    l, g = sat(p, 0), sat(p, 1)
    if l['s'] <= s <= g['s']:
        return sat(p, (s - l['s']) / (g['s'] - l['s']))
    lo, hi = (273.16, l['T'] - 1e-6) if s < l['s'] else (g['T'] + 1e-6, 1073.15)
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if pt(p, mid)['s'] < s else (lo, mid)
    return pt(p, (lo + hi) / 2)


def fase(p, e):
    if e['x'] is not None:
        return {0: 'Líq. sat.', 1: 'Vap. sat.'}.get(e['x'], 'Mezcla')
    Ts = PropsSI('T', 'P', p, 'Q', 0, F)
    return 'Líq. comp.' if e['T'] < Ts else 'Vap. sobrec.'


# ---------------------------------------------------------------- estados
E = {}
for k, p, T, tipo, desc in DATOS:
    pa = p * MPa
    e = {'pt': lambda: pt(pa, T), 'liq': lambda: sat(pa, 0.0),
         'vap': lambda: sat(pa, 1.0), 'ph': lambda: ph(pa, H19_REP * 1e3)}[tipo]()
    e.update(p=p, tipo=tipo, desc=desc, fase=fase(pa, e))
    E[k] = e
for alias, src in (('15', '14'), ('17', '16'), ('20', '8'), ('V', '14')):
    E[alias] = dict(E[src]); E[alias]['desc'] = {
        '15': 'Vapor frío al recalentador', '17': 'Entrada a la turbina de media (MPT)',
        '20': 'Agua al atemperador (DS)', 'V': 'Extracción V (escape HPT) a HPH2'}[alias]
h = {k: e['h'] / 1e3 for k, e in E.items()}     # kJ/kg
s = {k: e['s'] / 1e3 for k, e in E.items()}     # kJ/(kg K)

# ---------------------------------------------------------------- balances de masa
m = {}
m['5'] = m['6'] = m['7'] = m['8'] = m['12'] = m['13'] = m['14'] = M5
m['20'] = M20; m['9'] = m['10'] = m['11'] = M5 - M20
m['V'] = m['7'] * (h['8'] - h['7']) / (h['V'] - h['A'])                         # HPH2
m['IV'] = (m['6'] * (h['7'] - h['6']) - m['V'] * (h['A'] - h['B'])) / (h['IV'] - h['B'])  # HPH1
m['A'] = m['V']; m['B'] = m['V'] + m['IV']
m['III'] = (m['5'] * (h['5'] - h['4']) - m['B'] * (h['B'] - h['4'])) / (h['III'] - h['4'])  # DE
m['1'] = m['2'] = m['3'] = m['4'] = m['5'] - m['III'] - m['B']
m['II'] = m['3'] * (h['4'] - h['3']) / (h['II'] - h['C'])                       # LPH2
m['I'] = (m['2'] * (h['3'] - h['2']) - m['II'] * (h['C'] - h['D'])) / (h['I'] - h['D'])  # LPH1
m['C'] = m['II']; m['D'] = m['I'] + m['II']
m['15'] = m['16'] = m['17'] = m['14'] - m['V']
m['18'] = m['17'] - m['IV'] - m['III']
m['19'] = m['18'] - m['II'] - m['I']
assert abs(m['19'] + m['D'] - m['1']) < 1e-9          # cierre en el condensador

# ---------------------------------------------------------------- balances de energía (MW)
W_HPT = m['13'] * (h['13'] - h['14']) / 1e3
W_MLPT = (m['17'] * h['17'] - m['IV'] * h['IV'] - m['III'] * h['III'] - m['II'] * h['II']
          - m['I'] * h['I'] - m['19'] * h['19']) / 1e3
W_T = W_HPT + W_MLPT
W_CEP = m['1'] * (h['2'] - h['1']) / 1e3
W_BFP = m['5'] * (h['6'] - h['5']) / 1e3
W_B = W_CEP + W_BFP
W_net = W_T - W_B
Q_eco = m['9'] * (h['10'] - h['9']) / 1e3
Q_evap = m['11'] * (h['11'] - h['10']) / 1e3
Q_sh = (m['12'] * h['12'] - m['11'] * h['11'] - m['20'] * h['20']) / 1e3
Q_rh = m['15'] * (h['16'] - h['15']) / 1e3
Q_B = m['8'] * (h['12'] - h['8']) / 1e3 + Q_rh
Q_pre = m['8'] * (h['9'] - h['8']) / 1e3            # caída 8->9 (válvula / tubería)
Q_C = (m['19'] * (h['19'] - h['1']) + m['D'] * (h['D'] - h['1'])) / 1e3
Q_tub = m['12'] * (h['12'] - h['13']) / 1e3          # pérdida 12->13 (tubería de vapor)
Q_f = MF * PCI / 1e3
resid = Q_B + W_B - W_T - Q_C - Q_tub
eta_th = W_net / Q_B
eta_B = Q_B / Q_f
eta_pl = W_net / Q_f
carnot = 1 - T_RIO / T_SH
HR = 3600 / eta_pl
# específicos por kg de vapor vivo
w_T, w_B = W_T * 1e3 / M5, W_B * 1e3 / M5
q_in, q_out = Q_B * 1e3 / M5, Q_C * 1e3 / M5

# calentadores (deber térmico, MW)
hx = {
    'HPH2': (m['7'] * (h['8'] - h['7']), m['V'] * (h['V'] - h['A'])),
    'HPH1': (m['6'] * (h['7'] - h['6']), m['IV'] * (h['IV'] - h['B']) + m['A'] * (h['A'] - h['B'])),
    'DE': (m['4'] * (h['5'] - h['4']), m['III'] * (h['III'] - h['5']) + m['B'] * (h['B'] - h['5'])),
    'LPH2': (m['3'] * (h['4'] - h['3']), m['II'] * (h['II'] - h['C'])),
    'LPH1': (m['2'] * (h['3'] - h['2']), m['I'] * (h['I'] - h['D']) + m['C'] * (h['C'] - h['D'])),
}
hx = {k: (a / 1e3, b / 1e3) for k, (a, b) in hx.items()}


# ---------------------------------------------------------------- eficiencias isentrópicas
def eta_turb(a, b):
    hs = ps(E[b]['p'] * MPa, E[a]['s'])['h'] / 1e3
    return (h[a] - h[b]) / (h[a] - hs)


def eta_bomba(a, b):
    hs = ps(E[b]['p'] * MPa, E[a]['s'])['h'] / 1e3
    return (hs - h[a]) / (h[b] - h[a])


ETAS = {'HPT (13-14)': eta_turb('13', '14'), 'MPT (17-IV)': eta_turb('17', 'IV'),
        'MPT (IV-III)': eta_turb('IV', 'III'), 'LPT (III-II)': eta_turb('III', 'II'),
        'LPT (II-I)': eta_turb('II', 'I'), 'LPT (I-19)': eta_turb('I', '19'),
        'MPT+LPT (17-19)': eta_turb('17', '19'), 'BFP (5-6)': eta_bomba('5', '6'),
        'CEP (1-2)': eta_bomba('1', '2')}


# ---------------------------------------------------------------- modelo reducido (sensibilidad)
def reducido(pb=15.988, T=804.15, pc=0.0114, prh=3.239, Trh=810.65, pda=0.489,
             eT=None, eB=None):
    """Recalentamiento + un desaireador; eficiencias calibradas con la planta."""
    eHP = ETAS['HPT (13-14)'] if eT is None else eT
    eLP = ETAS['MPT+LPT (17-19)'] if eT is None else eT
    eP = 0.80 if eB is None else eB
    c1 = sat(pc * MPa, 0)
    h2 = c1['h'] + c1['v'] * (pda - pc) * MPa / eP
    c3 = sat(pda * MPa, 0)
    h4 = c3['h'] + c3['v'] * (pb - pda) * MPa / eP
    a = pt(pb * MPa, T)
    b = a['h'] - eHP * (a['h'] - ps(prh * MPa, a['s'])['h'])
    r = pt(prh * MPa, Trh)
    hx_ = r['h'] - eLP * (r['h'] - ps(pda * MPa, r['s'])['h'])
    he = r['h'] - eLP * (r['h'] - ps(pc * MPa, r['s'])['h'])
    y = (c3['h'] - h2) / (hx_ - h2)
    wt = (a['h'] - b) + (r['h'] - hx_) + (1 - y) * (hx_ - he)
    wp = (1 - y) * (h2 - c1['h']) + (h4 - c3['h'])
    qin = (a['h'] - h4) + (r['h'] - b)
    xe = ph(pc * MPa, he)['x']
    return dict(eta=(wt - wp) / qin, w=(wt - wp) / 1e3, x=xe)


base = reducido()
SENS = {
    'pb': [(p, reducido(pb=p)) for p in (10, 12, 14, 15.988, 18)],
    'T': [(t, reducido(T=t + 273.15, Trh=t + 273.15 + 6.5)) for t in (480, 500, 520, 531, 560)],
    'pc': [(p, reducido(pc=p / 1e3)) for p in (5, 8, 11.4, 15, 20)],
}

# ---------------------------------------------------------------- salidas
ORD = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12', '13', '14', '15', '16',
       '17', '19', '20', 'I', 'II', 'III', 'IV', 'V', 'A', 'B', 'C', 'D']
with open(DAT / 'estados.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['estado', 'descripcion', 'p_MPa', 'T_K', 'h_kJkg', 's_kJkgK', 'v_m3kg', 'x', 'fase',
                'm_kgs', 'h_publicado', 's_publicado'])
    for k in ORD:
        e = E[k]
        w.writerow([k, e['desc'], e['p'], round(e['T'], 2), round(h[k], 2), round(s[k], 4),
                    f"{e['v']:.6g}", '' if e['x'] is None else round(e['x'], 4), e['fase'],
                    round(m.get(k, float('nan')), 3), PUB_h.get(k, ''), PUB_s.get(k, '')])

dev_h = {k: h[k] - PUB_h[k] for k in PUB_h}
dev_s = {k: s[k] - PUB_s[k] for k in PUB_s}
R = dict(W_HPT=W_HPT, W_MLPT=W_MLPT, W_T=W_T, W_CEP=W_CEP, W_BFP=W_BFP, W_B=W_B, W_net=W_net,
         Q_B=Q_B, Q_eco=Q_eco, Q_evap=Q_evap, Q_sh=Q_sh, Q_rh=Q_rh, Q_C=Q_C, Q_tub=Q_tub,
         Q_pre=Q_pre, Q_f=Q_f, resid=resid, eta_th=eta_th, eta_B=eta_B, eta_pl=eta_pl,
         carnot=carnot, HR=HR, w_T=w_T, w_B=w_B, q_in=q_in, q_out=q_out,
         bwr=W_B / W_T, m={k: m[k] for k in sorted(m)}, etas=ETAS,
         max_dev_h=max(abs(v) for v in dev_h.values()),
         max_dev_s=max(abs(v) for v in dev_s.values()), dev_h=dev_h, dev_s=dev_s,
         hx=hx, base_reducido=base, coolprop=CoolProp.__version__)
(DAT / 'resultados.json').write_text(json.dumps(R, indent=2, ensure_ascii=False), encoding='utf-8')
with open(DAT / 'sensibilidad.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['variable', 'valor', 'eta_pct', 'w_kJkg', 'x_escape'])
    for var, rows in SENS.items():
        for val, r in rows:
            w.writerow([var, val, round(100 * r['eta'], 3), round(r['w'], 2), round(r['x'], 4)])


def c(x, d=2):
    """Número con coma decimal para LaTeX."""
    return f'{x:.{d}f}'.replace('.', '{,}')


V = {
    'WHPT': c(W_HPT), 'WMLPT': c(W_MLPT), 'WT': c(W_T), 'WCEP': c(W_CEP, 3), 'WBFP': c(W_BFP),
    'WB': c(W_B), 'Wnet': c(W_net), 'QB': c(Q_B), 'Qeco': c(Q_eco), 'Qevap': c(Q_evap),
    'Qsh': c(Q_sh), 'Qrh': c(Q_rh), 'QC': c(Q_C), 'Qtub': c(Q_tub, 3), 'Qf': c(Q_f),
    'Qper': c(Q_f - Q_B), 'resid': f'{abs(resid):.1e}'.replace('.', '{,}'),
    'etath': c(100 * eta_th), 'etaB': c(100 * eta_B), 'etapl': c(100 * eta_pl),
    'carnot': c(100 * carnot, 1), 'HR': f'{HR:.0f}', 'wT': c(w_T, 1), 'wB': c(w_B, 2),
    'wnet': c(w_T - w_B, 1), 'qin': c(q_in, 1), 'qout': c(q_out, 1), 'bwr': c(100 * W_B / W_T),
    'condpctf': c(100 * Q_C / Q_f, 1), 'condpctB': c(100 * Q_C / Q_B, 1),
    'perdpct': c(100 * (Q_f - Q_B) / Q_f, 1), 'netpct': c(100 * W_net / Q_f, 1),
    'devh': c(R['max_dev_h'], 2), 'devs': c(R['max_dev_s'], 4),
    'devWT': c(100 * (W_T - PUB['WT']) / PUB['WT'], 2),
    'devWe': c(100 * (W_net - PUB['We']) / PUB['We'], 2),
    'mV': c(m['V']), 'mIV': c(m['IV']), 'mIII': c(m['III']), 'mII': c(m['II']), 'mI': c(m['I']),
    'mUno': c(m['1']), 'mXIX': c(m['19']), 'mXV': c(m['15']), 'mXVIII': c(m['18']),
    'mD': c(m['D']), 'xXIX': c(E['19']['x'], 4),
    'eHPT': c(100 * ETAS['HPT (13-14)'], 1), 'eMLPT': c(100 * ETAS['MPT+LPT (17-19)'], 1),
    'eBFP': c(100 * ETAS['BFP (5-6)'], 1), 'eCEP': c(100 * ETAS['CEP (1-2)'], 1),
    'redeta': c(100 * base['eta']), 'redx': c(base['x'], 3),
    'cp': CoolProp.__version__, 'Tsat': c(E['11']['T'], 2), 'Tdiecinueve': c(E['19']['T'], 2),
    'hdoce': c(h['12']), 'htrece': c(h['13']),
}
for var, rows in SENS.items():
    e0 = rows[0][1]['eta']; e1 = rows[-1][1]['eta']
    V[f'sens{var}a'] = c(100 * e0); V[f'sens{var}b'] = c(100 * e1)
    V[f'sens{var}xa'] = c(rows[0][1]['x'], 3); V[f'sens{var}xb'] = c(rows[-1][1]['x'], 3)
with open(DAT / 'valores.tex', 'w', encoding='utf-8') as fh:
    fh.write('% Generado por scripts/modelo.py; no editar a mano.\n')
    for k, v in V.items():
        fh.write(f'\\expandafter\\def\\csname val{k}\\endcsname{{{v}}}\n')

# tabla de estados (LaTeX, una fila por estado)
NOM = {'15': '15', '17': '17'}
with open(DAT / 'tabla_estados.tex', 'w', encoding='utf-8') as fh:
    for k in ORD:
        e = E[k]
        x = '--' if e['x'] is None else c(e['x'], 3)
        mm = c(m[k]) if k in m else '--'
        fh.write(f"{k} & {c(e['p'], 4 if e['p'] < 0.1 else 3)} & {c(e['T'], 2)} & {c(h[k], 1)} & "
                 f"{c(s[k], 3)} & {e['v']:.4g} & {x} & {mm}\\\\\n".replace('e-0', 'e-').replace(
                     '.', '{,}'))
# tabla comparativa con la fuente (solo estados con valores publicados)
with open(DAT / 'tabla_contraste.tex', 'w', encoding='utf-8') as fh:
    for k in [q for q in ORD if q in PUB_h]:
        fh.write(f"{k} & {c(PUB_h[k], 1)} & {c(h[k], 1)} & {c(round(dev_h[k], 2) + 0.0, 2)} & "
                 f"{c(PUB_s[k], 3)} & {c(s[k], 3)}\\\\\n")
with open(DAT / 'tabla_turbinas.tex', 'w', encoding='utf-8') as fh:
    for k, v in ETAS.items():
        fh.write(f"{k} & {c(100 * v, 1)}\\\\\n")
with open(DAT / 'tabla_calentadores.tex', 'w', encoding='utf-8') as fh:
    for k, (a, b) in hx.items():
        fh.write(f"{k} & {c(a)} & {c(b)} & {c(abs(a - b), 3)}\\\\\n")

# ---------------------------------------------------------------- figuras
plt.rcParams.update({'font.family': 'serif', 'font.serif': ['Times New Roman', 'Nimbus Roman',
                     'DejaVu Serif'], 'font.size': 8, 'axes.linewidth': .6,
                     'axes.formatter.use_locale': False, 'pdf.fonttype': 42})


def coma(ax):
    from matplotlib.ticker import FuncFormatter
    f = FuncFormatter(lambda v, _: (f'{v:g}').replace('.', ','))
    ax.xaxis.set_major_formatter(f); ax.yaxis.set_major_formatter(f)


def guardar(fig, name):
    fig.savefig(FIG / f'{name}.pdf', bbox_inches='tight')
    fig.savefig(FIG / f'{name}.png', bbox_inches='tight', dpi=220)
    plt.close(fig)


# Diagrama T-s
fig, ax = plt.subplots(figsize=(3.45, 2.9))
Tc = PropsSI('Tcrit', F)
Tg = np.linspace(273.16, Tc - 0.05, 300)
ax.plot([PropsSI('S', 'T', t, 'Q', 0, F) / 1e3 for t in Tg], Tg - 273.15, 'k', lw=.9)
ax.plot([PropsSI('S', 'T', t, 'Q', 1, F) / 1e3 for t in Tg], Tg - 273.15, 'k', lw=.9,
        label='Campana de saturación')
LBL = {15.988: (470, -.08, 'right'), 3.239: (300, -.08, 'right'), 0.0114: (150, .08, 'left')}
iso = [(15.988, '#1f4e79'), (3.239, '#2e75b6'), (1.376, '#7f7f7f'), (0.592, '#7f7f7f'),
       (0.131, '#7f7f7f'), (0.0474, '#7f7f7f'), (0.0114, '#c00000')]
for p, col in iso:
    Ts = PropsSI('T', 'P', p * MPa, 'Q', 0, F) if p < 22 else None
    T1 = np.linspace(290, Ts - .01, 60); T2 = np.linspace(Ts + .01, 840, 120)
    S1 = [PropsSI('S', 'P', p * MPa, 'T', t, F) / 1e3 for t in T1]
    S2 = [PropsSI('S', 'P', p * MPa, 'T', t, F) / 1e3 for t in T2]
    sl, sg = sat(p * MPa, 0)['s'] / 1e3, sat(p * MPa, 1)['s'] / 1e3
    ss = S1 + [sl, sg] + S2; tt = list(T1) + [Ts, Ts] + list(T2)
    ax.plot(ss, np.array(tt) - 273.15, color=col, lw=.45, ls='--' if col == '#7f7f7f' else '-')
    if p in LBL:
        tl, dx, ha = LBL[p]
        ax.text(PropsSI('S', 'P', p * MPa, 'T', tl + 273.15, F) / 1e3 + dx, tl,
                f'{p:g} MPa'.replace('.', ','), fontsize=5.4, color=col, ha=ha, va='center')
ciclo = ['1', '2', '3', '4', '5', '6', '7', '8', '10', '11', '12', '13', '14', '16', 'IV',
         'III', 'II', 'I', '19', '1']
def isobara(p, Ta, Tb, n=40):
    """Trayectoria a presión constante entre Ta y Tb (K), con tramo bifásico."""
    Ts = PropsSI('T', 'P', p * MPa, 'Q', 0, F)
    S, T = [], []
    for t in np.linspace(Ta, Tb, n):
        if abs(t - Ts) < 1e-3:
            continue
        S.append(PropsSI('S', 'P', p * MPa, 'T', t, F) / 1e3); T.append(t)
        if len(T) > 1 and (T[-2] - Ts) * (t - Ts) < 0:
            a, b = sat(p * MPa, 0)['s'] / 1e3, sat(p * MPa, 1)['s'] / 1e3
            S[-1:-1] = [a, b][::1 if t > Ts else -1]; T[-1:-1] = [Ts, Ts]
    return S, np.array(T) - 273.15


cs, ct = [], []
def seg(a, b, p=None):
    if p is None:
        cs.extend([s[a], s[b]]); ct.extend([E[a]['T'] - 273.15, E[b]['T'] - 273.15])
    else:
        S_, T_ = isobara(p, E[a]['T'], E[b]['T']); cs.extend(S_); ct.extend(T_)
for a, b, p in [('1', '2', None), ('2', '4', 1.965), ('4', '5', None), ('5', '6', None),
                ('6', '8', 15.988), ('8', '10', None), ('10', '12', 14.909), ('12', '13', None),
                ('13', '14', None), ('14', '16', 3.239), ('16', 'IV', None), ('IV', 'III', None),
                ('III', 'II', None), ('II', 'I', None), ('I', '19', None)]:
    seg(a, b, p)
S_, T_ = isobara(0.0114, E['19']['T'] + 1e-6, E['1']['T'])
cs.extend([s['19'], sat(0.0114 * MPa, 0)['s'] / 1e3, s['1']])
ct.extend([E['19']['T'] - 273.15, E['19']['T'] - 273.15, E['1']['T'] - 273.15])
ax.plot(cs, ct, color='#d35400', lw=1.0, label='Ciclo de la planta')
ax.plot([s[k] for k in ciclo[:-1]], [E[k]['T'] - 273.15 for k in ciclo[:-1]], 'o',
        color='#d35400', ms=2.2)
for k in ['A', 'B', 'C', 'D']:
    ax.plot(s[k], E[k]['T'] - 273.15, 's', color='#2e7d32', ms=2.4)
ax.plot([], [], 's', color='#2e7d32', ms=2.4, label='Drenajes A--D')
off = {'1': (-8, -9), '2': (4, -6), '3': (-11, 1), '4': (-11, 1), '5': (-11, 1), '6': (3, -6),
       '7': (-11, 1), '8': (-11, 2), '10': (3, -5), '11': (3, 1), '12': (-11, 2),
       '13': (-3, 4), '14': (3, -7), '16': (3, 2), 'IV': (3, -3), 'III': (3, -3),
       'II': (3, -3), 'I': (3, -3), '19': (3, -6), 'A': (3, -5), 'B': (3, -5), 'C': (3, -5),
       'D': (3, -6)}
for k, (dx, dy) in off.items():
    ax.annotate(k, (s[k], E[k]['T'] - 273.15), xytext=(dx, dy), textcoords='offset points',
                fontsize=5.6)
ax.set_xlabel(r'Entropía específica $s$ [kJ kg$^{-1}$ K$^{-1}$]')
ax.set_ylabel(r'Temperatura $T$ [$^\circ$C]')
ax.set_xlim(0, 9.4); ax.set_ylim(0, 590)
ax.legend(fontsize=5.6, loc='upper left', frameon=False)
coma(ax)
guardar(fig, 'ts_igarape')

# Distribución de energía del combustible
fig, ax = plt.subplots(figsize=(3.45, 1.55))
partes = [('Potencia neta', W_net, '#1f4e79'), ('Calor al condensador', Q_C, '#c00000'),
          ('Pérdidas del caldero', Q_f - Q_B, '#7f7f7f'),
          ('Otros (tubería, bombas)', Q_f - W_net - Q_C - (Q_f - Q_B), '#bfbfbf')]
left = 0
for lab, val, col in partes:
    ax.barh(0, val, left=left, color=col, edgecolor='white', height=.55, label=lab)
    if val > 40:
        ax.text(left + val / 2, 0, f'{val:.1f}\n({100 * val / Q_f:.1f} %)'.replace('.', ','),
                ha='center', va='center', color='white', fontsize=6)
    left += val
ax.set_yticks([]); ax.set_xlim(0, Q_f); ax.set_xlabel('Potencia [MW] (combustible = '
                                                       + f'{Q_f:.1f} MW)'.replace('.', ','))
ax.legend(fontsize=5.6, ncol=2, loc='upper center', bbox_to_anchor=(.5, -.55), frameon=False)
coma(ax)
guardar(fig, 'energia_igarape')

# Sensibilidad
fig, axs = plt.subplots(1, 3, figsize=(3.45, 1.55), sharey=True)
etiquetas = {'pb': r'$p_{\rm cal}$ [MPa]', 'T': r'$T_{\rm entrada}$ [$^\circ$C]',
             'pc': r'$p_{\rm cond}$ [kPa]'}
base_val = {'pb': 15.988, 'T': 531, 'pc': 11.4}
for ax, (var, rows) in zip(axs, SENS.items()):
    xs = [r[0] for r in rows]; ys = [100 * r[1]['eta'] for r in rows]
    ax.plot(xs, ys, 'o-', color='#1f4e79', ms=2.4, lw=.9)
    ax.axvline(base_val[var], color='#d35400', lw=.6, ls=':')
    ax.set_xlabel(etiquetas[var], fontsize=6.5); ax.tick_params(labelsize=6)
    ax.grid(alpha=.3, lw=.3); coma(ax)
axs[0].set_ylabel(r'$\eta_{\rm ciclo}$ [%]', fontsize=6.5)
fig.tight_layout(w_pad=.3)
guardar(fig, 'sensibilidad_igarape')

print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in R.items()
                  if k in ('W_HPT', 'W_MLPT', 'W_T', 'W_B', 'W_net', 'Q_B', 'Q_C', 'Q_tub',
                           'resid', 'eta_th', 'eta_B', 'eta_pl', 'carnot', 'HR', 'max_dev_h',
                           'max_dev_s')}, indent=1))
print({k: round(v, 3) for k, v in m.items()})
print({k: round(v, 4) for k, v in ETAS.items()})
print(base, {k: [(a, round(100 * b['eta'], 2), round(b['x'], 3)) for a, b in v]
             for k, v in SENS.items()})
print({k: (round(a, 2), round(b, 2)) for k, (a, b) in hx.items()})

# tabla de estados en dos bloques (para table* a doble columna)
filas = (DAT / 'tabla_estados.tex').read_text(encoding='utf-8').strip().split('\n')
mitad = (len(filas) + 1) // 2
with open(DAT / 'tabla_estados_doble.tex', 'w', encoding='utf-8') as fh:
    for i in range(mitad):
        izq = filas[i].rstrip('\\')
        der = filas[i + mitad].rstrip('\\') if i + mitad < len(filas) else ' & ' * 7
        fh.write(f'{izq} & {der}\\\\\n')
hs85 = h['13'] - 0.85 * (h['13'] - ps(3.239 * MPa, E['13']['s'])['h'] / 1e3)
print('T14 con 85 %:', PropsSI('T', 'P', 3.239 * MPa, 'H', hs85 * 1e3, F) - 273.15)
