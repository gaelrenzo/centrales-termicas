# 07 — Sustentación del trabajo grupal

Sustentación oral del artículo del trabajo 06, *Calderos acuotubulares en
centrales termoeléctricas: configuración, operación y balance térmico del ciclo
Rankine* (Grupo 1).

| Archivo | Contenido |
|---|---|
| `Grupo1_Sustentacion_Calderos_Acuotubulares.pptx` | 14 diapositivas editables con notas del orador para cada expositor |
| `Grupo1_Sustentacion_Calderos_Acuotubulares.pdf` | Las mismas diapositivas en PDF, para proyectar o subir |
| `guion_sustentacion.md` | Reparto de tiempos, guion por expositor y respuestas a las preguntas probables |
| `scripts/generar_diapositivas.py` | Regenera el PPTX con las cifras y figuras del trabajo 06 |

## Regenerar

Desde la raíz del repositorio (requiere `python-pptx`; LibreOffice para el PDF):

```bash
python 07-sustentacion-trabajo-grupal/scripts/generar_diapositivas.py
cd 07-sustentacion-trabajo-grupal && soffice --headless --convert-to pdf Grupo1_Sustentacion_Calderos_Acuotubulares.pptx
```

Las cifras de los estados y del balance se calculan a partir de
`06-articulo-cientifico-dos-columnas/datos/estados.csv`; las figuras se toman de
`06-articulo-cientifico-dos-columnas/figuras/`. No se introducen datos nuevos.

## Estado

LISTO PARA ENSAYO. Pendiente: confirmar con el docente la fecha, la duración y
si el tema evaluado es calderos acuotubulares (la captura de la actividad
mencionaba centrales solares; ver `../06-articulo-cientifico-dos-columnas/Verificacion_y_sustentacion.md`).
