# InfraBot: agente de IA para Infraestructura de TI

Agente especializado en la materia Infraestructura de TI / Sistemas Distribuidos (CT07052, 2026-2). Responde con **RAG** sobre un corpus verificable, citando el documento y la página. Ejecuta **herramientas propias** de cálculo (SLA/disponibilidad y subredes IPv4) y decide en cada consulta qué hacer con una **lógica de decisión escrita a mano**. Usa **few-shot dinámico** (Ruta 2), se sirve por **Telegram** y se despliega con **Docker Compose en AWS EC2**.

| Documento | Contenido |
|---|---|
| [`docs/PASOS.md`](docs/PASOS.md) | Guía paso a paso para correr, evaluar y desplegar; mapa de entregables |
| [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md) | Diagrama de arquitectura, flujo de decisión y justificación técnica |
| [`docs/DESPLIEGUE_AWS.md`](docs/DESPLIEGUE_AWS.md) | Despliegue en EC2 y evidencias |
| [`docs/SUSTENTACION.md`](docs/SUSTENTACION.md) | Preguntas probables y respuestas |
| [`data/corpus/FUENTES.md`](data/corpus/FUENTES.md) | Corpus y lista de fuentes |
| [`data/eval/README.md`](data/eval/README.md) | Conjuntos de evaluación y regla de recall@k |
| [`data/eval/CRITERIO.md`](data/eval/CRITERIO.md) | Criterio de comparación declarado antes de medir |

## Estructura
```
app/
  bot.py               Bot de Telegram (long polling)
  config.py            Configuración leída del .env
  llm.py               Llamadas al modelo de chat, con reintentos
  evaluacion.py        Métricas de recall@k y de la comparación
  agent/
    agente.py          Ciclo de decisión (responder)
    clasificador.py    Reglas + LLM → RAG | HERRAMIENTA | DIRECTA | FUERA_DE_ALCANCE
    fewshot.py         Selección de ejemplos del banco (por tipo o por similitud)
    prompts.py         Prompt de sistema e instrucciones (iguales con y sin banco)
    trazas.py          Una línea JSON por consulta en traces/
  rag/
    ingest.py          PDF → fragmentos (doc, página, origen) → embeddings → Chroma
    retriever.py       Recuperación con cuota curso/externo o global
    store.py           Cliente de Chroma y de embeddings
  tools/
    sla.py             Caída permitida, disponibilidad real, SLA en serie y en paralelo
    subnet.py          Análisis de subred IPv4 y VLSM
examples/banco.jsonl   Banco de 104 ejemplos (few-shot)
data/corpus/           PDF del corpus + FUENTES.md
data/eval/             Preguntas de evaluación y comparación, criterio y resultados
scripts/               Preparación, verificación y evaluación
tests/                 Pruebas (pytest), sin llamadas a APIs
```

## Correr en local
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1           # Windows (en Linux/Mac: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env               # llena LLM_API_KEY, LLM_MODEL y TELEGRAM_TOKEN
pytest -q                            # 49 pruebas, sin internet
python scripts/preparar_corpus.py    # descarga los PDF externos y verifica el texto
python scripts/verificar_eval.py     # comprueba las páginas de las preguntas de evaluación
python -m app.rag.ingest             # indexa el corpus
python scripts/verificar_entorno.py  # revisa .env, Gemini, Chroma, banco y Telegram
python -m app.agent.agente "¿qué es la elasticidad?"
python -m app.bot
```

## Con Docker
```bash
docker compose up -d --build
docker compose logs -f
```
Despliegue completo en EC2: [`docs/DESPLIEGUE_AWS.md`](docs/DESPLIEGUE_AWS.md).

## Cómo decide el agente
1. **Clasificación** (`clasificador.py`): primero reglas deterministas (red CIDR, porcentaje + SLA sin señal conceptual, saludo corto). Si ninguna aplica, el LLM devuelve JSON con el tipo. Si el JSON no es válido, el respaldo es RAG.
2. **Ruta según el tipo** (`agente.py`):
   - `HERRAMIENTA`: el LLM elige la herramienta y sus argumentos en JSON. Si ninguna aplica, se **corrige a RAG** y se registra en la traza.
   - `RAG`: recuperación con cuota (2 fragmentos del curso y 2 externos). El LLM cita con [n] y **el código** agrega el documento y la página.
   - `DIRECTA` / `FUERA_DE_ALCANCE`: respuesta sin corpus ni herramienta.
3. **Few-shot dinámico** (`fewshot.py`): filtra el banco por tipo y elige los 3 ejemplos con más palabras clave en común con la pregunta. El modo alternativo `FEWSHOT_MODO=similitud` usa embeddings, para comparar ambos criterios.
4. **Trazas** (`traces/AAAA-MM-DD.jsonl`): decisión, quién decidió (regla, LLM, respaldo o corrección), fragmentos, herramienta, ejemplos usados, tokens y latencia.

Funciones de cada modelo: el modelo de chat de Gemini clasifica, elige la herramienta y redacta; `gemini-embedding-001` genera los embeddings del corpus, de las consultas y, en el modo por similitud, del banco.

## Banco de ejemplos
`python scripts/construir_banco.py` genera `examples/banco.jsonl`: 43 de RAG, 37 de herramienta, 12 directas y 12 fuera de alcance. Está organizado por tipo y tema, y cada ejemplo tiene palabras clave. Las respuestas de herramienta las calcula la propia herramienta, e incluyen 5 casos de entrada inválida.

## Separación entre el banco de ejemplos y la evaluación
1. Las 20 preguntas de evaluación y las 10 de comparación (`data/eval/`) se escribieron **antes** que el banco.
2. Los ejemplos RAG del banco salen de páginas del corpus que **no** cita ninguna pregunta de evaluación.
3. Los ejemplos de cálculo no usan los porcentajes de la evaluación (99,9; 99,95; 99,5; 99,7; 99,99), y el banco no incluye el saludo "¿qué puedes hacer?" ni preguntas de cocina.
4. `python scripts/verificar_fuga.py` compara las 104 × 30 parejas por similitud de texto (≥ 0,60), palabras en común (≥ 0,50), porcentajes repetidos y temas vetados. Con `--embeddings` añade similitud semántica (≥ 0,85). La primera ejecución encontró 7 casos, que se reescribieron; la versión actual pasa sin fugas.

## Evaluación
| Script | Mide | Resultado |
|---|---|---|
| `scripts/evaluar_recall.py` | Recall@k (k = 1, 4 y 8), con cuota y global | `data/eval/resultados/recall.md` |
| `scripts/comparar.py` | Con banco vs. sin banco (formato, estructura, herramienta, citación), tokens y latencia | `data/eval/resultados/comparacion.md` |
| `scripts/conversaciones_demo.py` | 13 conversaciones con trazas, incluida una decisión incorrecta y su corrección | `traces/`, `data/eval/resultados/trazas_demo.md` |

## Seguridad
- Los secretos van en `.env`, que está excluido por `.gitignore` y `.dockerignore`. El repositorio solo incluye `.env.example`.
- El bot silencia los logs de `httpx` para que el token de Telegram no aparezca en ellos.
- En la EC2 solo está abierto el puerto 22, y únicamente para la IP del administrador.
