# Changelog

Todos los cambios relevantes del proyecto se registran aquí.
Formato basado en *Keep a Changelog*; versionado semántico adaptado a un
proyecto documental.

## 2026-12-08

- **Trabajo 01:** expediente desarrollado v1.0.0. Capítulos I–XV redactados,
  memoria de cálculo CALC-01 a CALC-15 reproducible
  (`05_calculos/modelo/modelo_central.py`, IAPWS-IF97 con CoolProp), figuras
  FIG-01 a FIG-15, bibliografía activada (17 fuentes) y PDF en
  `12_entregables/2026-12-08_CT01_EquipamientoCentralVapor_v1.0.0.pdf`.
  Caso de estudio: 50 MW netos a gas natural, 12,5 MPa/540 °C con
  recalentamiento y regeneración.
- **Trabajo 07:** diapositivas y guion de la sustentación del trabajo grupal.

## [Unreleased]

### Añadido

- `material/` con seis tesis y trabajos académicos sobre energía y centrales
  geotérmicas, más su índice bibliográfico (`material/README.md`).
- Carpetas vacías `06-articulo-cientifico-dos-columnas/` y
  `07-sustentacion-trabajo-grupal/` para los dos entregables del trabajo grupal
  de equipamiento de central a vapor (artículo a dos columnas y sustentación).

### Cambiado

- El repositorio pasó de **privado** a **público** en GitHub.

## [0.3.1] — 2026-11-24

### Añadido

- `README.md` en todas las carpetas que carecían de él: `00_gestion/`,
  `03_equipos/`, `05_calculos/`, `06_diagramas/` y las subcarpetas
  `latex/capitulos/`, `latex/anexos/` y `latex/figuras/`.
- Cada README explica el propósito de la carpeta, su índice o plantilla, las
  reglas, lo que no debe guardarse allí, el estado y los próximos pasos.

### Verificado

- Las 37 carpetas del repositorio (excluyendo `.git` y `build/`) contienen un
  `README.md`.

## [0.3.0] — 2026-11-24

### Añadido

- `00_gestion/informacion_academica.md` con asignatura, docente, sección, grupo
  e integrantes del Grupo 7.
- Datos del docente, sección y grupo en la portada, la ficha de control y los
  índices del proyecto.

### Cambiado

- Asignatura actualizada a **Centrales Termoeléctricas**.
- Docente responsable: Paredes Pareja Walter Oswaldo.
- Sección: Grupo A · Grupo: 7.
- Presentaciones ENT-02 y ENT-03 y tarea grupal ENT-04 con los cuatro
  integrantes registrados; los roles de exposición siguen por asignar.
- Condiciones del calendario y del tablero actualizadas: integrantes definidos,
  rúbricas y enunciado aún pendientes.

### Notas

- La autoría del expediente del Trabajo 01 sigue siendo individual (Mamani
  Galindo Renzo Gabriel); la autoría grupal corresponde a ENT-02, ENT-03 y
  ENT-04.
- No se inventaron correos, códigos de estudiante, roles ni rúbricas.

## [0.2.0] — 2026-11-24

### Añadido

- `00_gestion/calendario_entregas.md` con las cuatro actividades académicas,
  horas límite y alertas D-14/D-7/D-3/D-1.
- `00_gestion/plan_trabajo.md`: plan unificado de alcance, productos, cronograma
  por fases, ruta crítica, reutilización y puntos de control.
- `00_gestion/seguimiento.md`: tablero de entregas, checklist de ocho puntos y
  bitácora de avance.
- Estructura `02_presentaciones/` con las entregas ENT-01, ENT-02 y ENT-03.
- Estructura `03_tarea_grupal/` con `enunciado/`, `investigacion/` y
  `entregables/`, bloqueada por enunciado no recibido.
- `PLANTILLA_PRESENTACION.md` en recursos compartidos.
- Sección de control de presentaciones en `CONTROL_CALIDAD.md`.

### Cambiado

- `PLAN_TRABAJO.md` pasa a `plan_trabajo.md` e integra el cronograma académico;
  se conserva todo el contenido de alcance y productos.
- `10_presentacion/` queda como carpeta reasignada y remite a
  `02_presentaciones/`; no se elimina para conservar el historial.
- El README principal y el README del trabajo 01 incluyen el calendario vigente.

### Notas

- Las fechas y horas se transcriben de la comunicación académica; no se
  inventaron rúbricas, duraciones, integrantes ni el enunciado de ENT-04.
- No se modificó la investigación existente.

## [0.1.0] — 2026-11-24

### Añadido

- Estructura del repositorio con los cinco trabajos y los recursos compartidos.
- `README.md` principal con alcance, política de rigor y estructura.
- `PLAN_MAESTRO.md` con las diez fases, hitos, roles, riesgos y convenciones.
- `BIBLIOGRAFIA_GENERAL.md` con jerarquía de fuentes, estados y registro `SRC`.
- `CONTROL_CALIDAD.md` con lista de comprobación y matriz de capítulos.
- Plantillas de ficha de equipo, memoria de cálculo, seguimiento de capítulos y
  registro de fuentes.
- Estructura interna completa del trabajo 01 y documentos de gestión.
- Esqueleto LaTeX compilable: `main.tex`, preámbulo, portada universitaria,
  quince capítulos independientes, anexo, base bibliográfica y script de
  compilación.
- `.gitignore` para LaTeX, temporales, credenciales y material con derechos de
  autor.

### Notas

- Los capítulos I a XV existen como esqueletos con estado `PENDIENTE`; no
  contienen desarrollo técnico todavía.
- La base `bibliografia.bib` está vacía a propósito: solo se incorporarán
  fuentes verificadas.
- No se ha fijado potencia, combustible ganador ni configuración de planta.
