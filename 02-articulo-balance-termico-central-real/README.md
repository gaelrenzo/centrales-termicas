# Trabajo 02: Balance térmico y eficiencia de una central a vapor real (grupal)

| Dato | Detalle |
|---|---|
| Curso | Centrales Termoeléctricas, EPIME, UNA Puno |
| Grupo | 7: Aquiles Taylor Ramos Yapo, Renzo Gabriel Mamani Galindo, Dilmar Humberto Siguayro Coila, Steven Alex Mayta Lampa |
| Entrega | 9 dic. 2026, 20:00. Artículo científico en PDF a dos columnas |
| Sustentación | 10 dic. 2026 (10 min + 5 min de preguntas) |
| Central elegida | C.T. Igarapé (CEMIG, Brasil), 120 MW, fueloil |
| Fuente de datos | Fraga et al. (2018), *Braz. J. Chem. Eng.* 35(4):1395–1403, DOI 10.1590/0104-6632.20180354s20170425 |
| Estado | LISTO PARA ENTREGAR |

## Entregables

| Archivo | Contenido |
|---|---|
| `entregables/2026-12-09_Grupo7_Articulo_Balance_Termico_Central_Igarape.pdf` | Artículo IEEE a dos columnas, A4, Times 11 pt (6 páginas) |
| `Grupo7_Sustentacion_Balance_Termico_Igarape.pptx` / `.pdf` | 12 diapositivas con notas del expositor |
| `guion_sustentacion.md` | Reparto de tiempos y preguntas probables |

## Resultados principales

| Indicador | Este trabajo | Publicado |
|---|---|---|
| Potencia de turbinas | 120,59 MW | 120,73 MW |
| Potencia neta (descontando bombas) | 116,98 MW | 117,12 MW |
| Calor al agua (caldero) | 303,89 MW | |
| Calor al condensador | 187,34 MW | |
| η del ciclo (W_net/Q_B) | 38,49 % | |
| η del caldero (PCI) | 95,56 % | 95,6 % |
| η global (W_net/combustible) | 36,79 % | 36,8 % |
| Consumo específico | 9786 kJ/kWh | |

## Cumplimiento de la rúbrica

| Criterio | Dónde está |
|---|---|
| Cuadro de propiedades (p, T, h, s, v, x) | Tabla I: los 28 estados con su caudal |
| Procedencia de cada propiedad | Sección II-C: cuatro casos con ejemplos y ecuación del título |
| Balances en bomba, caldero, turbina y condensador | Sección II-D (ecuaciones) y Tablas II–III (resultados) |
| Eficiencia: trabajo neto, calor de entrada y calor rechazado | Sección III-C |
| Diagrama T-s con campana, isobaras y estados numerados | Fig. 2 |
| Comparación con centrales reales e influencia de p_cal, T y p_cond | Sección IV, Tabla IV y Fig. 4 |
| Referencias (≥ 5) | 9 referencias en formato IEEE |

## Reproducir

```bash
python scripts/compilar.py        # ejecuta scripts/modelo.py y compila con pdflatex + bibtex
python scripts/diapositivas.py    # regenera el .pptx
```

Requiere CoolProp ≥ 8, matplotlib, pypdf y python-pptx.

`fuentes/Fraga2018_texto_extraido.txt` contiene el texto del artículo fuente (acceso abierto, SciELO/UFMG), guardado para verificar los datos.
