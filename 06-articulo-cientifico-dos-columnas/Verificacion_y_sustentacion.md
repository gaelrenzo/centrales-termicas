# Verificación y sustentación del artículo de calderos acuotubulares

## Alcance y diferencias entre los documentos

Se desarrolló el artículo **Calderos acuotubulares en centrales termoeléctricas: configuración, operación y balance térmico del ciclo Rankine**, con el alcance provisional descrito en el archivo de instrucciones. El resultado es un estudio documental y una simulación; no contiene mediciones ni representa una central visitada.

| Aspecto | Temario | Rúbrica | Captura de la actividad |
|---|---|---|---|
| Tema | Calderos acuotubulares, trece apartados | Central de vapor con ciclo Rankine | Centrales solares |
| Entrega | No precisa fecha | `[16/11/2026]` | 11/11/2026, 22:00 |
| Extensión | Desarrollo temático | 6–10 páginas con referencias | Promedio de 10 páginas |
| Formato | Sin plantilla impuesta | A4, Times New Roman 11 pt, sencillo | PDF a dos columnas, máximo 100 MB |
| Evaluación | No precisa ponderación | 20 puntos: 18 escritos y 2 orales | Texto 30 %, sustentación 70 % |
| Nombre de archivo | No precisa | No precisa | `Grupo1_Centrales_Solares` para la actividad solar |

Se adoptó **calderos acuotubulares** por coherencia con el temario y con el cálculo Rankine de la rúbrica, como propone el archivo de instrucciones. Esto no confirma que el docente haya cambiado la actividad solar. El plazo operativo del usuario se tomó como las **22:00 del 11 de noviembre de 2026, hora de Lima**. Las diferencias administrativas no aparecen como una fecha unificada en el artículo.

El PDF se llama `Grupo1_Calderos_Acuotubulares.pdf`. No se utilizó el nombre de centrales solares para ocultar la diferencia. No se enviaron archivos al aula virtual ni a terceros.

Se utilizó IEEEtran en modo conferencia con A4 y opción 11 pt, manteniendo márgenes, columnas e interlineado de la clase. La compilación verificada con Tectonic incrusta **Times New Roman** del sistema; la ruta pdfLaTeX puede sustituirla por Nimbus Roman. El formato no implica publicación ni aceptación IEEE.

La afiliación de trabajo procede del archivo de instrucciones: Escuela Profesional de Ingeniería Mecánica Eléctrica, Universidad Nacional del Altiplano, Puno, Perú. Se conservaron el orden y los cuatro nombres acreditados por el temario; no se agregaron correos, ORCID, códigos, docente ni financiación.

## Matriz de la rúbrica

Las páginas corresponden a la versión final de diez páginas. Se indica evidencia; no se garantiza calificación.

| Criterio | Puntaje máximo | Evidencia en el artículo y proyecto |
|---|---:|---|
| Cuadro de propiedades | 3 | Tabla III, p. 6: p, T, h, s, v, título y fase en cuatro estados. Tabla V, p. 8: variante no ideal. `datos/estados.csv`. |
| Procedimiento de propiedades | 3 | III-C, pp. 3–4: pares independientes de cada estado, bisección, saturación y reglas de mezcla. Ecs. 4–8. `scripts/modelo.py`. |
| Masa y energía en cuatro componentes | 4 | III-D, pp. 4–5; ecs. 9–17. Sustituciones en ecs. 25–31 y tabla IV, p. 6. Caudal de 10 kg/s conservado. |
| Eficiencia térmica y análisis | 3 | Ecs. 15–16 y 29–30; tabla IV. Variante irreversible; barridos de temperatura y dos presiones. Diferenciación de eficiencia de ciclo, caldero y combustible. |
| Diagrama T-s | 2 | Figura 3, p. 7: campana IF97, estados 1–4, sentido, escala, unidades, isóbaras y trayectorias calculadas. `datos/trayectorias_Ts.csv`. |
| Estructura y formato | 2 | Título, autores, resumen de 223 palabras, seis palabras clave, introducción, metodología, resultados, discusión, conclusiones y referencias. Diez páginas A4, dos columnas, 11 pt. Salvedad de fuente indicada arriba. |
| Redacción y referencias | 1 | Dieciséis referencias citadas y resueltas mediante BibTeX/IEEEtran; enlaces y alcance documentados. Sin citas ficticias ni referencias de ejemplo. |
| Sustentación | 2 | Guion de diez minutos y preguntas de discusión al final de esta nota. La evaluación depende del dominio y exposición de los integrantes. |

## Cobertura de los trece apartados del temario

| Apartado | Cobertura |
|---|---|
| 1. Introducción, definición y evolución | Sección I, p. 1; definición de equipo y contexto histórico. |
| 2. Fundamentos | II-B y III: transferencia, circulación, propiedades y ciclo; VI-A: combustión. |
| 3. Clasificación | II-A, pp. 1–2; tabla I: acuotubular/pirotubular, domos, A/D/O, presión, circulación y combustibles. |
| 4. Componentes | II-C, pp. 2–4, y figura 1, p. 4: domos, tubos, hogar, economizador, sobrecalentador, aire y gases; recalentador distinguido del caso simple. |
| 5. Funcionamiento | II-D, p. 3, y figura 1, p. 4: recorridos; VI-A, pp. 8–9: arranque, operación y parada. |
| 6. Instrumentación y control | VI-A, pp. 8–9: señales de presión, temperatura y caudal; nivel de uno, dos y tres elementos, llama y protecciones. |
| 7. Agua y purgas | VI-B, p. 9: depósitos, corrosión, arrastre, tratamientos y extensión de balance con purga. |
| 8. Capacidad y balance | III-D a III-G y IV: kg/h, MW, BHP, método directo/indirecto, consumo y pérdidas agregadas. |
| 9. Ventajas y limitaciones | Tabla I y VI-C, pp. 9–10. |
| 10. Aplicaciones | VI-C, p. 9: centrales, minería según demanda, azúcar, papel, petroquímica y HRSG. |
| 11. Mantenimiento y seguridad | VI-D, p. 10: limpieza, inspecciones, tendencias, fallas, pruebas y alcance de ASME/Ley 29783. |
| 12. Conclusiones | VII, p. 10, vinculadas a los resultados calculados. |
| 13. Bibliografía | Dieciséis fuentes, p. 10; archivo `referencias.bib` y registro de consulta. |

## Datos, supuestos y resultados

Las entradas seleccionadas son **8 MPa, 480 °C, 10 kPa y 10 kg/s**; no se cuenta con aprobación documentada del docente para esos valores ni se presentan como datos asignados. El líquido sale saturado del condensador; no se consideran pérdidas de presión, variaciones cinéticas o potenciales, extracciones, fugas, auxiliares externos ni purga en el caso base. La bomba y la turbina son adiabáticas. El caso ideal tiene eficiencias isentrópicas unitarias; el segundo caso adopta 0,85 en turbina y 0,80 en bomba.

| Magnitud | Ideal | No ideal |
|---|---:|---:|
| Trabajo de bomba [kJ/kg] | 8,058356 | 10,072944 |
| Trabajo de turbina [kJ/kg] | 1240,195557 | 1054,166223 |
| Calor recibido [kJ/kg] | 3149,656039 | 3147,641451 |
| Calor rechazado [kJ/kg] | 1917,518838 | 2103,548172 |
| Trabajo neto [kJ/kg] | 1232,137201 | 1044,093279 |
| Eficiencia del ciclo [%] | 39,119738 | 33,170655 |
| Potencia neta de eje [MW] | 12,321372 | 10,440933 |
| Título de escape | 0,801613 | 0,879382 |
| Residuo [kJ/kg] | -2,273737 × 10⁻¹³ | 4,547474 × 10⁻¹³ |

Las propiedades proceden de **IAPWS-IF97 mediante CoolProp 8.0.0**, con `IF97::Water`. Se ejecutó Python 3.12.10, NumPy 2.4.6 y Matplotlib 3.11.1. Los pares son (p,x) en 1, (p,s) en 2 ideal, (p,T) en 3 y (p,s) en 4 ideal. La variante obtiene las salidas a partir de (p,h). En región monofásica se usa bisección de las ecuaciones directas; en mezcla, extremos de saturación y regla de mezcla. Las cifras impresas se redondean después de calcular.

La eficiencia del caldero **0,90 sobre PCI**, el combustible representado por metano con **PCI nominal de 50 000 kJ/kg** y el factor eléctrico **0,97** son supuestos de escenario. No se dispone de composición, análisis calorimétrico ni datos de gases para medir pérdidas individuales. El complemento de 0,90 es pérdida agregada implícita; no es una auditoría indirecta. El rendimiento eléctrico reducido no incluye todos los auxiliares de una central.

Sensibilidad: cinco valores para cada una de las tres variables, manteniendo las demás entradas constantes, en ambos modelos. Los CSV incluyen 30 ejecuciones de barrido, aunque la condición base se repite en cada serie. No son 30 ensayos independientes ni observaciones estadísticas. La tabla de estados y las figuras se regeneran desde el programa. Las trayectorias T-s no se trazaron uniendo estados arbitrariamente.

El ejemplo de purga del 2 % es una extensión local, excluida del ciclo cerrado tabulado. El caudal de refrigeración es una estimación por calor sensible con cp y ΔT supuestos; no representa consumo de reposición ni un diseño de torre.

## Fuentes y verificaciones numéricas

Se verificaron h, s y v frente a los tres puntos de la tabla 5 de la release IF97 (300 K a 3 MPa; 300 K a 80 MPa; 500 K a 3 MPa). El mayor error relativo fue **2,81 × 10⁻⁹**, inferior al umbral 10⁻⁷. Ver `datos/verificacion_IF97.csv`.

Se reprodujo además el caso docente MIT a 3 MPa, 460 °C y 7,384 kPa: **35,89509 %**, frente a **35,9 %** de la referencia; el título fue **0,851695**, frente a **0,851** del documento. El rendimiento concuerda al redondeo; el título muestra una diferencia pequeña por las propiedades tabuladas originales. Ver `datos/comparacion_MIT.csv`. Esta comparación no valida una central real.

Los textos completos del aula virtual no estaban entre los archivos recibidos. No se afirmó haberlos leído. Se utilizaron las fuentes públicas del registro `fuentes/Registro_de_fuentes.md`. La referencia sugerida de Çengel no se reutilizó sin consulta suficiente. Babcock & Wilcox se limita a la muestra pública; ASME, a la ficha editorial; el registro de Ley 29783 se utiliza sin afirmar una evaluación jurídica consolidada. La referencia del artículo de CoolProp se verificó en la documentación oficial del software.

## Guion de diez minutos

| Tiempo | Integrante | Parte y puntos clave |
|---|---|---|
| 0:00–2:30 | Aquiles Taylor Ramos Yapo | Apertura: objetivo, definición del caldero acuotubular y diferencia con el pirotubular. Explicar clasificación por domos y circulación, y señalar que el tema seguido es el del temario, aunque la captura de la actividad menciona centrales solares. Apoyarse en la tabla I. |
| 2:30–5:00 | Renzo Gabriel Mamani Galindo | Construcción y funcionamiento: ubicar en la figura 1 hogar y paredes de agua, domos, descendentes y tubos ascendentes, sobrecalentador, economizador, precalentador de aire y chimenea. Recorrer agua/vapor y gases; resumir transferencia de calor y circulación natural. |
| 5:00–7:30 | Dilmar Humberto Siguayro Coila | Operación segura: combustión y aire, control de nivel de uno/dos/tres elementos, alarmas y protección por bajo nivel. Explicar tratamiento de agua, purga, incrustación/corrosión, inspección de tubos y límites del alcance normativo. Apoyarse en la sección VI. |
| 7:30–10:00 | Steven Alex Mayta Lampa | Cálculo y cierre: declarar que es un caso analítico; mostrar capacidad de 36 000 kg/h y deber de 31,50 MW (aprox. 3211 BHP), separar 90 % supuesto del caldero de 39,12 % Rankine y contrastar 33,17 % no ideal. Concluir que circulación, combustión, química del agua y superficies condicionan la entrega de vapor. |

Cada expositor dispone de dos minutos y medio. Ensayen el relevo usando la figura del caldero como hilo conductor; cada persona debe poder responder una pregunta básica sobre el recorrido agua–vapor y una sobre seguridad. Eviten presentar los datos del ejemplo como mediciones de una planta real.

## Preguntas para cinco minutos de discusión

1. **¿Por qué p y T no bastan en saturación?** Porque están ligados por la curva de saturación. Se necesita título u otra propiedad que identifique la fracción de vapor.
2. **¿Por qué no hay título en 2 y 3?** Son líquido comprimido y vapor sobrecalentado. El título describe una mezcla bifásica en equilibrio.
3. **¿39,12 % es la eficiencia del caldero?** Es la eficiencia del ciclo respecto del calor recibido por el agua. El 90 % supuesto relaciona ese calor con el combustible; su producto da 35,21 % combustible–eje ideal.
4. **¿Cómo puede bajar la humedad cuando empeora la turbina?** La expansión irreversible extrae menos trabajo y deja mayor entalpía en el escape. Mejora el título a esa presión, pero reduce potencia y aumenta el rechazo térmico.
5. **¿Por qué no elegir siempre la menor presión del condensador?** Por humedad, vacío, volumen de escape, capacidad de refrigeración y condiciones ambientales. El barrido no optimiza costos ni dimensiones.
6. **¿Un residuo casi cero demuestra que el modelo es realista?** No. El balance se cierra algebraicamente con las mismas entalpías. Los puntos IAPWS y el caso MIT comprueban implementación y procedimiento, no una instalación.
7. **¿Por qué usar `IF97::Water`?** Para seleccionar explícitamente la formulación industrial pedida. `Water` solo utiliza otro backend por defecto.
8. **¿Por qué el consumo de combustible no ideal baja levemente a caudal fijo?** Porque la bomba añade más entalpía al agua y reduce ligeramente el calor externo necesario. La potencia neta cae mucho más; no es una mejora de consumo por unidad de trabajo.
9. **¿Qué limita un acuotubular?** Circulación, materiales, control y calidad del agua. El menor diámetro ayuda frente a presión, pero no elimina el peligro ni la necesidad de inspección.
10. **¿Qué falta para evaluar una central?** Medidas con incertidumbre, auxiliares, pérdidas de presión, composición de combustible, condiciones de refrigeración, purgas y datos del fabricante.

Priorizar cuatro o cinco preguntas según el tiempo. La discrepancia con el tema solar es administrativa y está registrada; no debe presentarse una confirmación docente inexistente.

## Registro final de entrega

Comprobaciones de esta revisión completadas el 30 de noviembre de 2026. Las fechas de consulta de las fuentes se conservan por separado:

- **Compilación verificada:** Tectonic 0.17.0 con bibliografía BibTeX automática; diez páginas, sin citas indefinidas, caracteres ausentes ni desbordamientos `Overfull`. Se conservaron avisos `Underfull` de composición en páginas y referencias.
- **Composición:** diez páginas A4, cuerpo a dos columnas, título y autores a ancho completo. Sin portada separada, índice, páginas vacías ni textos de plantilla. Tablas y figuras numeradas y citadas. Texto seleccionable en las diez páginas.
- **Resumen y referencias:** seis palabras clave, 16 entradas bibliográficas citadas y 16 destinos HTTPS distintos en el PDF. No hay referencias sin citar ni claves sin resolver.
- **Fuentes:** Times New Roman y fuentes matemáticas están incrustadas en el PDF; las figuras vectoriales incorporan Times New Roman y STIX. Se comprobaron mediante PyMuPDF.
- **Inspección visual:** se revisaron las diez páginas renderizadas con PyMuPDF. Se verificaron el esquema acuotubular, el diagrama Rankine, rótulos, tablas, ecuaciones y ausencia de cortes o superposiciones visibles.
- **Tamaño:** 369 359 bytes (aprox. 0,37 MB), inferior al límite de 100 MB.
- **Alcance de la reproducción:** se regeneraron datos y figuras con CoolProp 8.0.0, NumPy 2.4.6 y Matplotlib 3.11.1, y se compiló el documento con Tectonic. La extracción confirma diez páginas con texto seleccionable. La regeneración completa desde ZIP no se repitió en esta revisión.
- **Integridad:** CRC del ZIP comprobado. Se incluyen clase, estilo BibTeX y licencia, código, datos, figuras, bibliografía, instrucciones de reproducción, copias de insumos y esta nota. Se excluyen cachés, renders intermedios y PDFs ajenos. Se verificaron los SHA-256 de los originales, que permanecen intactos.

Los registros legibles por máquina están en `datos/validacion_pdf.json`, `datos/revision_figuras.json` y `datos/reproduccion_verificada.json`. La huella SHA-256 del texto extraído es `a7b9813022b534e1c496ca6f398e314d609bc985730ab05cfa3c238ad99cdffa`.

El artículo ahora centra el desarrollo en configuración, circulación, superficies, instrumentación, tratamiento de agua, purgas, aplicaciones, mantenimiento y límites del caldero acuotubular. El cálculo Rankine se conserva como balance energético del vapor. La correspondencia con la actividad solar de la captura y la aprobación docente de los datos elegidos no quedan acreditadas por los archivos disponibles. Esta salvedad administrativa no se oculta mediante cambios de título o nombre de archivo.
