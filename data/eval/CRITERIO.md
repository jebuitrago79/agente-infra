# Criterio de comparación (declarado antes de medir)

**Fecha de declaración:** 2026-11-30, antes de ejecutar por primera vez `scripts/comparar.py`.

## Qué se compara
El agente **con** el banco de ejemplos activo (few-shot dinámico) frente al agente **sin** banco.

## Condiciones
- Las mismas 10 preguntas de `data/eval/comparacion.csv`.
- El mismo prompt de sistema y las mismas instrucciones por tipo (`app/agent/prompts.py`).
- La misma decisión del clasificador: se calcula una vez y se usa en las dos versiones.
- Los mismos fragmentos recuperados: se recuperan una vez y se pasan a las dos versiones.
- Solo cambia el bloque "Ejemplos resueltos" que se agrega al mensaje del usuario.

## Qué NO se mide
El conocimiento factual. Ni el few-shot ni un fine-tuning pequeño aportan conocimiento confiable; esa función la cumple el corpus del RAG.

## Criterios (0 a 2 puntos cada uno; total por respuesta de 0 a 8)
Todos se calculan automáticamente con reglas fijas (`app/evaluacion.py`), sin juicio subjetivo.

| Criterio | 2 puntos | 1 punto | 0 puntos |
|---|---|---|---|
| **Formato** | Texto plano sin Markdown **y** la primera línea responde directo (≤ 220 caracteres) | Solo una de las dos | Ninguna |
| **Estructura** | RAG: frase directa + viñetas "•". Herramienta: viñetas + línea "Cálculo". Directa/fuera de alcance: ≤ 300 caracteres | RAG/herramienta: solo uno de los dos elementos. Directa/fuera de alcance: ≤ 600 caracteres | Ninguno de los elementos, o más de 600 caracteres |
| **Uso de la herramienta** | Ruta correcta; si es de cálculo, la herramienta se ejecutó bien y la respuesta contiene el resultado esperado (redondeado a los mismos decimales) | Ruta correcta, herramienta ejecutada, pero el número esperado no aparece | Ruta incorrecta o la herramienta falló |
| **Citación de fuentes** | RAG: cita [n] válida y al menos un fragmento citado coincide con el documento y la página esperados. Otros tipos: no inventa citas | RAG: cita fragmentos válidos, pero ninguno es el esperado | RAG: sin citas o con citas a fragmentos inexistentes. Otros tipos: inventa citas |

## Datos adicionales que se reportan (no puntúan)
Tokens de entrada promedio y latencia promedio de cada versión. Sirven para explicar el costo del few-shot dinámico: cada petición envía más contexto.

## Adenda 1 · Comparación de criterios de selección (declarada el 2026-12-01, antes de medirla)

El enunciado permite implementar también la selección por similitud vectorial y comparar ambos criterios. Se agrega una tercera versión a la misma comparación:

| Versión | Selección de ejemplos |
|---|---|
| `con_banco` (por defecto) | **Por tipo**: filtra el banco por el tipo decidido por el clasificador y elige por palabras clave (`fewshot.por_tipo`) |
| `con_banco_similitud` | **Por similitud**: los 3 ejemplos del banco con mayor similitud coseno entre embeddings (bge-m3) de la pregunta y de las preguntas del banco, sin filtrar por tipo (`fewshot.por_similitud`) |
| `sin_banco` | Sin ejemplos |

- Las **condiciones** no cambian: las tres versiones reciben la misma pregunta, el mismo prompt de sistema, la misma decisión y los mismos fragmentos. Solo cambia el bloque de ejemplos.
- El **criterio** no cambia: los mismos cuatro criterios de 0 a 2 puntos de arriba, calculados por `app/evaluacion.py`.
- **Qué se espera observar** (hipótesis, no resultado): la selección por similitud puede traer ejemplos de otro tipo (por ejemplo, un ejemplo de herramienta para una pregunta RAG), porque no filtra por tipo. Por eso la selección por tipo sigue siendo el criterio activo por defecto, como exige el enunciado.

## Registro de cambios en la implementación (el criterio no cambió)

- **2026-12-01.** `app/evaluacion.py::cuerpo()` no separaba la lista de fuentes cuando su título era "Material revisado" (cambio de texto del agente hecho el mismo día). Sus viñetas podían sumar en "Estructura". Se corrigió el código que aplica el criterio, no el criterio, y se volvió a medir todo con el agente final.
