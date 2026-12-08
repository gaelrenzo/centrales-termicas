"""Prepara datos y figuras del artículo de equipamiento a partir del trabajo 01.

Fuente única de cálculo: 01-equipamiento-central-vapor/05_calculos/modelo/modelo_central.py
(central de 50 MW netos, IAPWS-IF97 con CoolProp). Este guion:
  1. copia las tablas, macros y figuras generadas por ese modelo;
  2. calcula la carga térmica o potencia de cada equipo (hoja de datos resumida).
Uso: python scripts/datos.py [--regenerar]  (--regenerar ejecuta antes el modelo del 01)
"""
from pathlib import Path
import csv
import json
import shutil
import subprocess
import sys
from CoolProp.CoolProp import PropsSI

ROOT = Path(__file__).resolve().parents[1]
T01 = ROOT.parent / '01-equipamiento-central-vapor'
MOD = T01 / '05_calculos' / 'modelo'
LTX = T01 / '09_informe' / 'latex'
DAT, FIG = ROOT / 'datos', ROOT / 'figuras'
DAT.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)

if '--regenerar' in sys.argv:
    subprocess.run([sys.executable, str(MOD / 'modelo_central.py')], check=True, cwd=MOD)

for f in ('valores.tex', 'tabla_estados.tex', 'tabla_combustibles.tex'):
    shutil.copy2(LTX / 'datos' / f, DAT / f)
for f in ('FIG-02_pfd_caso.tex', 'FIG-05_ts_caso.pdf', 'FIG-07_caldera_acuotubular.pdf',
          'FIG-13_comparacion_ciclos.pdf', 'FIG-14_sensibilidad.pdf', 'FIG-15_combustibles.pdf'):
    shutil.copy2(LTX / 'figuras' / f, FIG / f)

R = json.loads((MOD / 'resultados.json').read_text(encoding='utf-8'))
E = {r['estado']: r for r in csv.DictReader(open(MOD / 'estados_caso.csv', encoding='utf-8'))}
h = {k: float(v['h_kJ_kg']) for k, v in E.items()}
H, cy, pg, cd = R['hipotesis'], R['ciclo'], R['planta_gas'], R['condensador']
m = pg['m']; y1, y2, yc = cy['y1'], cy['y2'], cy['yc']
p_cal = H['p_cal_MPa'] * 1e6
hf = PropsSI('H', 'P', p_cal, 'Q', 0, 'IF97::Water') / 1e3
hg = PropsSI('H', 'P', p_cal, 'Q', 1, 'IF97::Water') / 1e3
Tsat = PropsSI('T', 'P', p_cal, 'Q', 0, 'IF97::Water') - 273.15

EQ = [  # (código, equipo, magnitud, valor MW, observación)
    ('EQ-01a', 'Economizador', r'$\dot m(h_f-h_5)$', m * (hf - h['5']) / 1e3,
     f'agua de 224 a {Tsat:.0f} °C'.replace('.', ',')),
    ('EQ-01b', 'Evaporador (paredes de agua y domo)', r'$\dot m\,h_{fg}$', m * (hg - hf) / 1e3,
     f'ebullición a {Tsat:.1f} °C'.replace('.', ',')),
    ('EQ-01c', 'Sobrecalentador', r'$\dot m(h_6-h_g)$', m * (h['6'] - hg) / 1e3, 'vapor a 540 °C'),
    ('EQ-01d', 'Recalentador', r'$\dot m(1-y_1)(h_8-h_7)$', m * (1 - y1) * (h['8'] - h['7']) / 1e3,
     '2,5 MPa, 314 a 540 °C'),
    ('EQ-02', 'Turbina de alta presión', r'$\dot m(h_6-h_7)$', m * (h['6'] - h['7']) / 1e3,
     '12,5 a 2,5 MPa'),
    ('EQ-03', 'Turbina de media/baja presión', r'$\dot m[(1-y_1)(h_8-h_9)+y_c(h_9-h_{10})]$',
     m * ((1 - y1) * (h['8'] - h['9']) + yc * (h['9'] - h['10'])) / 1e3, '2,5 MPa a 8 kPa'),
    ('EQ-10', 'Condensador', r'$\dot m\,y_c(h_{10}-h_1)$', m * yc * (h['10'] - h['1']) / 1e3,
     f"{cd['m_cw_kg_s']:.0f} kg/s de agua".replace('.', ',')),
    ('EQ-11', 'Bomba de alimentación', r'$\dot m(h_4-h_3)$', m * (h['4'] - h['3']) / 1e3,
     '0,5 a 12,5 MPa'),
    ('EQ-12', 'Bomba de condensado', r'$\dot m\,y_c(h_2-h_1)$', m * yc * (h['2'] - h['1']) / 1e3,
     '8 kPa a 0,5 MPa'),
    ('EQ-13', 'Desaireador (calentador abierto)', r'$\dot m\,y_2(h_9-h_3)$',
     m * y2 * (h['9'] - h['3']) / 1e3, '0,5 MPa, líquido saturado'),
    ('EQ-14', 'Calentador cerrado de AP', r'$\dot m(h_5-h_4)$', m * (h['5'] - h['4']) / 1e3,
     'drenaje en cascada al DA'),
    ('EQ-16', 'Generador eléctrico', r'$P_{\rm bruta}$', pg['P_bruta'], r'$\eta_{\rm gen}=0{,}985$'),
]
cierre = EQ[0][3] + EQ[1][3] + EQ[2][3] + EQ[3][3] - pg['Q_in']
assert abs(cierre) < 1e-6, cierre


def c(x, d=2):
    return f'{x:.{d}f}'.replace('.', '{,}')


with open(DAT / 'tabla_equipos.tex', 'w', encoding='utf-8') as fh:
    for cod, nom, mag, val, obs in EQ:
        fh.write(f'{cod} & {nom} & {mag} & {c(val)} & {obs}\\\\\n')
extra = {'Tsatcal': c(Tsat, 1), 'Qeco': c(EQ[0][3]), 'Qevap': c(EQ[1][3]), 'Qsh': c(EQ[2][3]),
         'Qrh': c(EQ[3][3]), 'WHP': c(EQ[4][3]), 'WLP': c(EQ[5][3]),
         'evappct': c(100 * EQ[1][3] / pg['Q_in'], 1),
         'shrhpct': c(100 * (EQ[2][3] + EQ[3][3]) / pg['Q_in'], 1),
         'mcwm': c(cd['m_cw_kg_s'] * 3.6, 0), 'Wba': c(EQ[7][3], 3), 'Wbc': c(EQ[8][3], 3)}
with open(DAT / 'valores_equipos.tex', 'w', encoding='utf-8') as fh:
    for k, v in extra.items():
        fh.write(f'\\newcommand{{\\E{k}}}{{{v}}}\n')
print({e[1]: round(e[3], 2) for e in EQ}, 'cierre caldero', cierre)
