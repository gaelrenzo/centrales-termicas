# Guion de sustentación (10 min + 5 min de preguntas)

| Diapositivas | Expositor | Tiempo | Mensaje clave |
|---|---|---|---|
| 1–3 | Aquiles Ramos | 2:30 | Planta real (Igarapé, 120 MW), datos de operación medidos e hipótesis |
| 4–6 | Renzo Mamani | 3:30 | IAPWS-IF97 estado por estado; tabla de propiedades; caudales de extracción por balance de calentadores |
| 7–9 | Dilmar Siguayro | 3:30 | Balances por componente; η ciclo 38,5 %, η global 36,8 %; diagrama T-s |
| 10–12 | Steven Mayta | 3:00 | Comparación con otras centrales, sensibilidad y conclusiones |

Las notas de cada diapositiva traen el texto sugerido.

## Preguntas probables y respuestas cortas

- **¿Por qué hay dos eficiencias?** La del ciclo (38,5 %) divide entre el calor que recibe el agua en el caldero. La global (36,8 %) divide entre la energía del combustible (PCI), así que incluye la eficiencia del caldero: 0,385 × 0,956 ≈ 0,368.
- **¿Cómo obtuvieron los caudales de extracción si no se miden?** Con el balance de energía de cada calentador, en orden: HPH2 → HPH1 → desaireador → LPH2 → LPH1.
- **¿Por qué el estado 19 no se calcula con p y T?** Es una mezcla líquido-vapor. A 11,4 kPa, la temperatura es la de saturación y no fija el estado; se usa la entalpía para obtener el título (x = 0,936).
- **¿Qué software usaron?** CoolProp 8.1.0 (Python) con el backend IF97::Water, que es la formulación industrial IAPWS-IF97. Comparadas con las tablas de la fuente, las diferencias son menores de 0,3 kJ/kg.
- **¿Por qué la HPT tiene 38 % de eficiencia isentrópica?** Es lo que implican los datos publicados (escape a 415 °C). Puede indicar deterioro de la etapa de alta o una medición de temperatura no representativa. Se recomienda verificarlo en planta.
- **¿Qué conviene mejorar primero?** El vacío del condensador. Bajar de 11,4 a 8 kPa daría cerca de un punto de eficiencia sin tocar el caldero.
- **¿Por qué la pérdida mayor es el condensador y no el caldero?** En energía, el condensador recibe el 59 % del combustible, pero ese calor está a 48 °C y casi no sirve para producir trabajo. En exergía, la fuente muestra que la mayor destrucción ocurre en el caldero.
