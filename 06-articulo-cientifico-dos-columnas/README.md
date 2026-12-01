# Calderos acuotubulares en centrales termoeléctricas

Artículo analítico en español, A4, dos columnas y diez páginas. Los cuatro autores y la afiliación figuran en `main.tex`. No representa mediciones de una instalación. Consultar `Verificacion_y_sustentacion.md` para el alcance, las discrepancias entre los insumos y el apoyo oral.

## Reproducir con LaTeX instalado

La compilación verificada de esta revisión usó Tectonic 0.17.0 y BibTeX automático. El proyecto también conserva la ruta reproducible con pdfLaTeX y BibTeX mediante `scripts/compilar.py`. La clase IEEEtran 1.8b y el estilo IEEEtran.bst 1.14 se incluyen sin modificar y conservan sus avisos LPPL. La opción `11pt` es una opción soportada de la clase; no se ajustaron márgenes, interlineado ni ancho de columnas.

Requisitos: Python 3.12 o posterior compatible con las versiones fijadas; `pdflatex` y `bibtex` en PATH para `scripts/compilar.py`; Tectonic puede usarse como alternativa. La ejecución verificada utilizó Python 3.12.10, CoolProp 8.0.0, NumPy 2.4.6 y Matplotlib 3.11.1. En PowerShell, desde la carpeta del proyecto:

```powershell
python -m pip install -r requirements.txt
python scripts/compilar.py
```

El comando regenera propiedades, balances, sensibilidad, tablas y figuras; después ejecuta pdfLaTeX, BibTeX y dos pasadas adicionales de pdfLaTeX. Produce `Grupo1_Calderos_Acuotubulares.pdf` en esta carpeta y registra las comprobaciones en `build/`.

Si solo se desea recompilar el artículo con los resultados incluidos:

```powershell
python scripts/compilar.py --sin-modelo
```

Alternativa cuando latexmk y su intérprete Perl estén operativos:

```powershell
python scripts/modelo.py
latexmk -pdf main.tex
```

Los paquetes LaTeX son `fontenc`, `inputenc`, `babel` con español, `cite`, `amsmath`, `amssymb`, `graphicx`, `booktabs`, `array` e `hyperref`. Una instalación mínima puede requerir incorporarlos. El proyecto no depende de una cuenta de Overleaf ni de un servicio de compilación en línea.

Las cuatro figuras se generan directamente como PDF vectorial desde Matplotlib. Se usa Times New Roman para rótulos cuando está disponible y STIX para matemática; fuentes TrueType se incrustan en los PDF de figura. También se guardan vistas PNG desde el mismo lienzo. La auditoría comprueba la presencia de fuentes compatibles en cada figura.

## Archivos

- `main.tex`, `referencias.bib`: texto y referencias numéricas IEEE.
- `IEEEtran.cls`, `IEEEtran.bst`, `IEEEtran_README.txt`, `LPPL-1.3c.txt`: recursos y licencia de la plantilla.
- `scripts/modelo.py`: IF97, inversión de propiedades, balances, verificaciones y gráficos.
- `scripts/compilar.py`: compilación local y controles de salida.
- `scripts/auditar.py`, `scripts/empaquetar.py`: auditoría adicional y creación del ZIP portable.
- `datos/`: CSV con unidades, JSON con cifras y versiones, tablas y macros generadas.
- `figuras/`: cuatro figuras PDF vectoriales y vistas PNG generadas.
- `fuentes/Registro_de_fuentes.md`: enlaces, alcance de consulta y procedencia de la plantilla.
- `insumos/`: copias intactas de los documentos recibidos para trazabilidad; no se ejecutan como código.
- `Verificacion_y_sustentacion.md`: matriz de criterios, supuestos, verificación y guion oral.

## Modelo

Base: 8 MPa, 480 °C, 10 kPa y 10 kg/s. Caso ideal y variante con eficiencias isentrópicas de turbina 0,85 y bomba 0,80. `IF97::Water` es explícito: usar solamente `Water` seleccionaría otro backend. Las inversiones monofásicas resuelven las ecuaciones directas por bisección y los estados bifásicos usan propiedades saturadas y regla de mezcla. No se fuerza a cero el residuo energético.

Los CSV usan punto decimal para facilitar lectura informática; el artículo utiliza coma decimal. Las cifras del caso, los extremos de sensibilidad y las tablas se insertan desde archivos generados. No se redondean las entalpías antes del balance. Los puntos de verificación se conservan en `verificacion_IF97.csv`; la reproducción del ejemplo MIT se conserva en `comparacion_MIT.csv`.

Cambiar los supuestos exige revisar los textos de interpretación y la paginación; la compilación final verificada tiene diez páginas. La identidad de datos y texto extraído es la comprobación de reproducción; los bytes de un PDF pueden cambiar por fechas y metadatos de compilación.

## Inspección del PDF

Las diez páginas se revisaron visualmente tras renderizarlas y se controlaron texto seleccionable, referencias, fuentes incrustadas y tamaño. La compilación de verificación de esta entrega se realizó con Tectonic 0.17.0; el proyecto conserva `scripts/compilar.py` para reproducirla con pdfLaTeX/BibTeX instalados. Para repetir el render, con `pdftoppm` en PATH:

```powershell
pdftoppm -r 150 -png Grupo1_Calderos_Acuotubulares.pdf build/pagina
pdffonts Grupo1_Calderos_Acuotubulares.pdf
pdfinfo Grupo1_Calderos_Acuotubulares.pdf
python scripts/auditar.py
```

No se necesita descargar los textos de referencia para ejecutar el modelo. Los enlaces documentan el método y su consulta; no se redistribuyen libros ni el código ASME completo.
