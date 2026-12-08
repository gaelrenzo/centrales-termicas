# Trabajo 03: Equipamiento de central a vapor (grupal)

| Dato | Detalle |
|---|---|
| Curso | Centrales Termoeléctricas, EPIME, UNA Puno |
| Grupo | 7: Aquiles Taylor Ramos Yapo, Renzo Gabriel Mamani Galindo, Dilmar Humberto Siguayro Coila, Steven Alex Mayta Lampa |
| Entrega | 9 dic. 2026, 21:00. Artículo científico en PDF a dos columnas |
| Sustentación | 10 dic. 2026 |
| Caso | Central de 50 MW netos a gas natural (12,5 MPa / 540 °C, recalentamiento, 8 kPa) |
| Estado | LISTO PARA ENTREGAR |

## Entregables

| Archivo | Contenido |
|---|---|
| `entregables/2026-12-09_Grupo7_Articulo_Equipamiento_Central_Vapor.pdf` | Artículo IEEE a dos columnas, A4, 11 pt (6 páginas) |
| `Grupo7_Sustentacion_Equipamiento_Central_Vapor.pptx` / `.pdf` | 10 diapositivas con notas del expositor |
| `guion_sustentacion.md` | Reparto de tiempos y preguntas probables |

## Origen de los datos

Los cálculos salen del modelo del trabajo 01 (`01-equipamiento-central-vapor/05_calculos/modelo/modelo_central.py`). `scripts/datos.py` copia sus tablas y figuras y calcula la carga de cada equipo; la Tabla III del artículo es la hoja de datos térmica.

## Reproducir

```bash
python scripts/compilar.py       # datos.py + pdflatex/bibtex
python scripts/diapositivas.py
```
