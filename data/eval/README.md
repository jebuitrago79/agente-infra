# Conjuntos de evaluación

| Archivo | Filas | Uso |
|---------|-------|-----|
| `evaluacion.csv` | 20, todas RAG | Medir la recuperación (recall@k) |
| `comparacion.csv` | 10: 5 RAG, 3 HERRAMIENTA, 1 DIRECTA, 1 FUERA_DE_ALCANCE | Comparar el agente con y sin RAG / few-shot, y el enrutamiento |

Columnas: `id, pregunta, respuesta_esperada, fuente, pagina, tipo`.

## Convención de página

`pagina` es la **página física del PDF, contada desde 1** (la portada es la 1).
No es el número impreso en la diapositiva o en el documento. Por ejemplo:

- En `nist-sp800-145-cloud.pdf`, la página impresa "2" es la página física 6.
- En `curso-u4-documentacion-infraestructura.pdf`, la diapositiva que dice "21 / 28" es la página física 25.

La ingesta (`app/rag/ingest.py`) recorre las páginas con `pypdf` y guarda `meta["pagina"]` ya contada desde 1, así que se compara directamente `meta["pagina"] == pagina`. (Ojo: `PyPDFLoader` de LangChain cuenta desde 0; no se usa en este repo.)

`python scripts/verificar_eval.py` comprueba que la frase clave de cada fila RAG esté en la página declarada. Si no está, dice en qué página aparece. Hay que correrlo después de descargar el corpus. Así se detectó que E20 (PDF externo de NIST) estaba anotada en la página 5 cuando la frase clave está en la 6; se corrigió antes de medir.

## Cómo se cuenta un acierto en recall@k

- **Solo cuentan las filas `tipo = RAG`.** En `evaluacion.csv` son las 20. Las preguntas de herramienta, directas y fuera de alcance no entran, porque no dependen de la recuperación.
- **Acierto:** al menos uno de los k fragmentos recuperados coincide con la fila en **documento** (nombre de archivo) **y página**.
- **Página de un fragmento:** la página de donde sale. La ingesta divide cada página por separado, así que un fragmento nunca cruza dos páginas.
- **Varios fragmentos de la misma página:** cuentan como un solo acierto. No se suma más de 1 por pregunta.
- **Fórmula:** recall@k = aciertos / número de preguntas RAG. Se reporta con k = 4 (el valor del agente); opcionalmente también con k = 1 y k = 8 para ver la sensibilidad.
- **Página vecina:** un fragmento de la página siguiente o anterior **no** cuenta como acierto. Si eso pasa seguido, se revisa el chunking, no la regla.

Este criterio mide si el retriever encuentra el lugar correcto. Si la respuesta final es buena se evalúa aparte, comparándola con `respuesta_esperada`.

## Preguntas a vigilar

- **C04** (responsabilidad compartida) sale de `curso-seguridad-infraestructura-ti-ocr.pdf`, página 4. Esa página se pasó por OCR y tiene solo 264 caracteres, con ruido de los diagramas ("SSS", "SOS", "NotebookLM"). Se deja a propósito como prueba de robustez. Si el agente acierta, demuestra que tolera texto ruidoso. Si falla, es el caso documentado de decisión incorrecta y su corrección para las trazas.
- **E20** es la única de evaluación que viene de una fuente externa (NIST). Sirve para demostrar que el agente recupera fuera del material del curso.

## Regla para el banco de ejemplos (few-shot)

Ninguna pregunta de `comparacion.csv` puede aparecer en el banco de ejemplos, ni literal ni parafraseada. Tampoco valen cálculos con los mismos porcentajes, saludos del tipo "¿qué puedes hacer?" ni preguntas de cocina.
