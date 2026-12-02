# InfraBot · Agente de IA para Infraestructura de TI

InfraBot es un asistente para la materia **Infraestructura de TI / Sistemas Distribuidos** (CT07052, 2026-2) que vive en Telegram. Le puedes hacer tres tipos de pedidos:

- **Preguntas de la materia** ("¿qué es la elasticidad?"). Responde a partir de los documentos del curso y de fuentes oficiales, y siempre dice **de qué documento y de qué página** sacó la información. Si el material no lo dice, lo admite en vez de inventar.
- **Cálculos** ("¿cuánta caída permite un SLA de 99,8 % al mes?", "analiza 10.0.0.0/22"). Los resuelven dos calculadoras escritas a mano, no el modelo de lenguaje.
- **Conversación corta** (saludos) y temas ajenos a la materia, que rechaza con amabilidad.

En cada mensaje, el agente **decide** cuál de esos caminos tomar con una lógica escrita en Python que se puede leer y explicar línea por línea, y deja registro de esa decisión. Sigue la **Ruta 2 (few-shot dinámico)** del reto y está **desplegado en AWS EC2 con Docker Compose**.

> **Estado:** en producción en una EC2 (us-east-1), bot `@Agent_infrabot`. 52 pruebas automáticas pasan en local y dentro del contenedor.

---

## Cómo cumple el enunciado

### Componentes obligatorios

| # | Pide el enunciado | Cómo lo resuelve InfraBot | Dónde |
|---|---|---|---|
| 1 | **Sistema RAG** con corpus propio y verificable; toda respuesta del corpus cita documento y página; se construye sobre los fragmentos, no sobre la memoria del modelo | 26 PDF (9 del curso + 17 externos oficiales: NIST, AWS, RFC, papers), 5.772 fragmentos. El prompt obliga a usar **solo** los fragmentos y a citar `[n]`; **el código** (no el modelo) agrega documento y página desde los metadatos, así que una página no puede inventarse | [`app/rag/`](app/rag/), [`app/agent/agente.py`](app/agent/agente.py) (`agregar_fuentes`), [`data/corpus/FUENTES.md`](data/corpus/FUENTES.md) |
| 2 | **Herramienta propia** que valide entradas y maneje casos límite | Calculadora de **disponibilidad/SLA** (caída permitida, disponibilidad real, SLA en serie y en paralelo) y de **subredes IPv4** (análisis con /31 y /32, y VLSM). Nunca lanzan excepciones: un error vuelve como mensaje explicado. 16 pruebas de casos límite | [`app/tools/`](app/tools/), [`tests/test_tools.py`](tests/test_tools.py) |
| 3 | **Lógica de decisión**: clasifica y, según el tipo, consulta el corpus, ejecuta la herramienta o responde directo; cada decisión queda en trazas | Primero **reglas deterministas** (CIDR, IP + subred, porcentaje + SLA, saludo corto); si ninguna aplica, decide el **LLM** con JSON; si falla, **respaldo RAG**; si la herramienta no aplica, **corrección automática a RAG**. Una línea JSON por consulta | [`app/agent/clasificador.py`](app/agent/clasificador.py), [`app/agent/agente.py`](app/agent/agente.py), [`app/agent/trazas.py`](app/agent/trazas.py) |
| 4 | **Canal de mensajería** por API oficial | Telegram Bot API con *long polling* y acción *typing* mientras responde | [`app/bot.py`](app/bot.py) |
| 5 | **Despliegue** en un VPS permanente, distinto del equipo del estudiante, con Docker y Docker Compose | AWS EC2 c7i-flex.large (2 vCPU, 4 GiB, Ubuntu 24.04), dos contenedores (`infrabot` y `ollama`), reinicio automático, solo el puerto 22 abierto | [`docker-compose.yml`](docker-compose.yml), [`docs/DESPLIEGUE_AWS.md`](docs/DESPLIEGUE_AWS.md) |

### Ruta 2: few-shot dinámico

| Pide el enunciado | Cómo lo resuelve InfraBot |
|---|---|
| Banco propio, versionado, organizado por tipo, **≥ 100 entradas** | [`examples/banco.jsonl`](examples/banco.jsonl): **104 ejemplos** (43 RAG, 37 herramienta, 12 directas, 12 fuera de alcance), cada uno con tipo, tema y palabras clave. Lo genera [`scripts/construir_banco.py`](scripts/construir_banco.py); en los de herramienta, **la respuesta la calcula la propia herramienta**, así los números del banco son exactos |
| Selección **por clasificación del tipo** como criterio activo por defecto | `FEWSHOT_MODO=tipo`: filtra el banco por el tipo que decidió el clasificador y elige los 3 ejemplos con más palabras clave en común con la pregunta ([`app/agent/fewshot.py`](app/agent/fewshot.py), `por_tipo`) |
| Ejemplos **e instrucciones especializadas** que varían con la pregunta; un prompt fijo no vale | Los ejemplos cambian en cada consulta (hay una prueba que lo verifica) y cada tipo tiene su propia instrucción ([`app/agent/prompts.py`](app/agent/prompts.py)) |
| *(Suma puntos)* selección por **similitud** y **comparación de ambos criterios** | `FEWSHOT_MODO=similitud` (coseno entre embeddings bge-m3) y una tercera columna en la comparación (ver Resultados) |
| Comparación con y sin banco, según el criterio declarado | [`scripts/comparar.py`](scripts/comparar.py) → [`data/eval/resultados/comparacion.md`](data/eval/resultados/comparacion.md) |

### Reglas de evaluación

| Regla | Cómo se cumple |
|---|---|
| **Separación** entre banco y evaluación, declarada en el README | Ver la sección [Separación entre el banco y la evaluación](#separación-entre-el-banco-y-la-evaluación) |
| **Criterio** de comparación declarado por escrito **antes** de medir: formato, estructura, uso de la herramienta y citación (no conocimiento factual) | [`data/eval/CRITERIO.md`](data/eval/CRITERIO.md), fechado y comiteado antes de la primera medición. La comparación de criterios de selección se agregó como **adenda**, también comiteada antes de medirla (el historial de git lo muestra) |
| **Condiciones**: mismas preguntas, mismo prompt de sistema y mismos fragmentos; solo varía lo evaluado | `comparar.py` clasifica y recupera **una sola vez** por pregunta y pasa esa misma decisión y esos mismos fragmentos a todas las versiones. El prompt de sistema es idéntico (hay una prueba que lo verifica) |

### Restricciones

- **Sin plataformas de agentes ni no-code.** No se usa OpenClaw, Hermes, GPTs ni LangChain: el ciclo de decisión son unas 150 líneas de Python propias.
- **LiteLLM** solo se permite como gateway cuando hay varios modelos. Usamos dos (Gemini para chat y bge-m3 para embeddings), pero ambos exponen la API compatible con OpenAI, así que basta el cliente `openai` y LiteLLM no aporta nada.
- **Sin secretos en el repositorio.** Van en `.env`, excluido por `.gitignore` y `.dockerignore`. El repo incluye [`.env.example`](.env.example). Antes del primer push se revisó todo el historial: no hay llaves ni tokens.

### Entregables

| # | Entregable | Dónde |
|---|---|---|
| 1 | Repositorio con `.env.example` y sin secretos | Este repositorio |
| 2 | README reproducible con la declaración de separación | Este archivo |
| 3 | Diagrama de arquitectura | [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md) |
| 4 | Corpus del RAG y lista de fuentes | [`data/corpus/`](data/corpus/), [`FUENTES.md`](data/corpus/FUENTES.md) |
| 5 | Evaluación de 15–20 preguntas con respuesta y fuente, y tabla de recall@k | [`data/eval/evaluacion.csv`](data/eval/evaluacion.csv) (20), [`resultados/recall.md`](data/eval/resultados/recall.md) |
| 6 | Trazas de ≥ 10 conversaciones, con una decisión incorrecta y su corrección | [`resultados/trazas_demo.md`](data/eval/resultados/trazas_demo.md) (resumen de las 13; casos 12 y 13) y [`trazas_demo.jsonl`](data/eval/resultados/trazas_demo.jsonl) (las 13 trazas completas en JSON) |
| 7 | Criterio declarado y tabla de las 10 preguntas | [`CRITERIO.md`](data/eval/CRITERIO.md), [`resultados/comparacion.md`](data/eval/resultados/comparacion.md) |
| 8 | *(Ruta 1, no aplica)* | — |
| 9 | Banco ≥ 100 con su criterio de clasificación y comparación con y sin ejemplos | [`examples/banco.jsonl`](examples/banco.jsonl), [`app/agent/fewshot.py`](app/agent/fewshot.py), [`comparacion.md`](data/eval/resultados/comparacion.md) |
| 10 | Evidencia del RAG y de la herramienta | Trazas (`recuperacion`, `citas`, `herramienta`) y respuestas en [`comparacion.md`](data/eval/resultados/comparacion.md) |
| 11 | Evidencia de Telegram | Capturas entregadas aparte |
| 12 | Evidencia del VPS | Capturas entregadas aparte; procedimiento en [`DESPLIEGUE_AWS.md`](docs/DESPLIEGUE_AWS.md) |
| 13 | Sustentación técnica individual | Presencial |

---

## Cómo funciona, en una pregunta

```
"¿Qué es la elasticidad?"
  │
  ├─ 1. Clasificar ── reglas: ninguna aplica ──► LLM: {"tipo": "RAG"}
  ├─ 2. Recuperar  ── embedding de la pregunta ──► Chroma: 2 fragmentos del curso + 2 externos
  ├─ 3. Few-shot   ── 3 ejemplos RAG del banco con palabras en común ("elasticidad", "escalabilidad")
  ├─ 4. Redactar   ── el LLM responde citando [1], [3]… usando solo esos fragmentos
  ├─ 5. Fuentes    ── el código agrega "Fuentes: curso-disponibilidad-…pdf, pág. 5"
  └─ 6. Traza      ── traces/AAAA-MM-DD.jsonl: decisión, quién decidió, fragmentos, ejemplos, tokens, latencia
```

La decisión se toma en dos etapas, de lo más barato y explicable a lo más flexible:

1. **Reglas** ([`clasificador.py`](app/agent/clasificador.py), `por_reglas`). Una red en notación CIDR, una IP junto a "subred"/"máscara", un porcentaje junto a "SLA"/"caída", o un saludo corto. Son gratis, instantáneas y siempre dan lo mismo.
2. **LLM** (`por_llm`). Si ninguna regla aplica, el modelo responde un JSON con el tipo. Si no responde o devuelve algo inválido, el **respaldo es RAG**: es lo más seguro, porque responde con fuentes o admite que no encontró.

Y en la ejecución hay una segunda red de seguridad: si una pregunta llegó a la ruta de herramienta pero el LLM dice que ninguna herramienta aplica, el agente **se corrige a RAG** en el momento y lo anota en la traza.

**La decisión incorrecta del entregable 6.** La primera versión de la regla del porcentaje mandaba a la calculadora *"¿Qué significa un SLA de 99,99 % en un despliegue Multi-AZ activo-pasivo según el curso?"*, que pide un concepto. La versión 2 detecta señales conceptuales ("qué significa", "según", "por qué"…) y deja que decida el LLM. `REGLAS_VERSION` permite reproducir ambas, y `scripts/conversaciones_demo.py` genera las dos trazas.

### Qué modelo hace qué

| Modelo | Función | Por qué |
|---|---|---|
| **Gemini `gemini-3.5-flash-lite`** (API) | Clasifica los casos ambiguos, elige la herramienta y sus argumentos, y redacta | Rápido (~0,5 s), capa gratuita suficiente para chat |
| **`bge-m3`** en **Ollama** (local / contenedor) | Embeddings del corpus, de cada pregunta y, en modo similitud, del banco | La capa gratuita de Gemini permite 1.000 embeddings al día y el corpus necesita 5.772. bge-m3 es gratis, sin límite y multilingüe (curso en español, fuentes en inglés). Detalle en [`docs/APROVISIONAMIENTO.md`](docs/APROVISIONAMIENTO.md) |

---

## Separación entre el banco y la evaluación

El enunciado exige que ninguna pregunta de evaluación ni de comparación aparezca en el banco, ni literal ni reformulada. El procedimiento fue:

1. **Primero la evaluación.** Las 20 preguntas de evaluación y las 10 de comparación ([`data/eval/`](data/eval/)) se escribieron **antes** que el banco.
2. **Páginas distintas.** Los ejemplos RAG del banco salen de páginas del corpus que **no** cita ninguna pregunta de evaluación.
3. **Números y temas vetados.** Los ejemplos de cálculo no usan los porcentajes de la evaluación (99,9; 99,95; 99,5; 99,7; 99,99) —el generador lo verifica con un `assert`—, y el banco no incluye el saludo "¿qué puedes hacer?" ni preguntas de cocina.
4. **Verificación automática.** [`scripts/verificar_fuga.py`](scripts/verificar_fuga.py) compara las 104 × 30 parejas con cuatro controles: similitud de texto (≥ 0,60), palabras de contenido en común (≥ 0,50), porcentajes repetidos y temas vetados. Con `--embeddings` agrega similitud semántica con bge-m3 (≥ 0,85). Termina con error si encuentra una fuga.

**Qué encontró y qué se corrigió.** La primera ejecución por texto encontró 7 casos, que se reescribieron. La primera ejecución **con embeddings** marcó otra: el ejemplo H10 (*"Si el SLA es de 99,2 %, ¿cuánta caída mensual se tolera?"*) tenía 0,91 de similitud con la pregunta de comparación C06, que pide lo mismo (la caída **mensual** de un SLA) con otro número. Se reescribieron H10 y H01, la siguiente más parecida, para pedir otro periodo y otra unidad. Ahora el par más parecido de todo el banco es 0,82, y el verificador pasa **sin fugas**.

---

## Resultados

Todo se midió con el agente final. Los archivos completos, con cada respuesta, están en [`data/eval/resultados/`](data/eval/resultados/).

### Recall@k de la recuperación (20 preguntas, k del agente = 4)

Acierto: al menos un fragmento recuperado coincide en **documento y página** con la respuesta esperada.

| Modo | k = 1 | **k = 4** | k = 8 |
|---|---|---|---|
| **Cuota** (2 del curso + 2 externos) | 16/20 | **17/20** | 19/20 |
| Global (los k más parecidos) | 13/20 | 15/20 | 16/20 |

Los PDF externos producen 15 veces más fragmentos que los del curso y, en una búsqueda global, tapan las diapositivas de la profesora. La cuota gana en todos los k: por eso es el modo del agente.

### Comparación con y sin banco (10 preguntas, criterio de 0 a 8)

| Criterio (0–2) | Con banco, por tipo | Con banco, por similitud | Sin banco |
|---|---|---|---|
| Formato | 2,00 | 2,00 | 1,90 |
| Estructura | 1,90 | 1,70 | 1,30 |
| Uso de la herramienta | 1,90 | 1,90 | 1,90 |
| Citación de fuentes | 1,60 | 1,60 | 1,60 |
| **Total** | **7,40** | **7,20** | **6,70** |
| Tokens de entrada (promedio) | 1.413 | 1.355 | 738 |
| Latencia (s, promedio) | 1,01 | 1,28 | 1,03 |

Cómo leerlo:

- **El banco mejora sobre todo la estructura** (1,30 → 1,90): con ejemplos, el modelo imita la forma "frase directa + viñetas" y la línea "Cálculo". Como dice el enunciado, el few-shot aporta forma, no conocimiento: la citación es igual en las tres versiones, porque depende de los fragmentos recuperados, que son los mismos.
- **El costo es real:** el banco casi duplica los tokens de entrada de cada consulta. Es la diferencia clave con el fine-tuning, que no envía ejemplos en cada petición.
- **Por tipo le gana a por similitud** (7,40 contra 7,20). La similitud no filtra por tipo y a veces trae un ejemplo de otra ruta (0,2 por pregunta; por ejemplo, uno de "fuera de alcance" para una pregunta conceptual). Por eso la selección por tipo es la activa por defecto.

### Trazas (13 conversaciones)

[`resultados/trazas_demo.md`](data/eval/resultados/trazas_demo.md) (y las trazas completas en [`trazas_demo.jsonl`](data/eval/resultados/trazas_demo.jsonl)) cubre las cuatro rutas, un error de entrada (`192.168.1.0/35`, que la herramienta rechaza y el agente explica) y la decisión incorrecta:

- **Caso 12 (reglas v1):** la regla clasifica como HERRAMIENTA una pregunta conceptual. En esta corrida, la segunda red de seguridad (el LLM dice que ninguna herramienta aplica) la corrigió a RAG en ejecución. En una corrida anterior no la atrapó y se ejecutó la calculadora: esa red depende del LLM y no basta.
- **Caso 13 (reglas v2):** la regla corregida se abstiene y la pregunta va directo a RAG, con fuentes.

---

## Ponerlo a funcionar

### Requisitos
- Python **3.12** (en Windows: `py -3.12`).
- [Ollama](https://ollama.com/download) con el modelo de embeddings: `ollama pull bge-m3`.
- Una API key de Google AI Studio y un token de bot de Telegram (@BotFather).

### En tu equipo
```bash
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1            # en Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env                # llena LLM_API_KEY, LLM_MODEL, TELEGRAM_TOKEN y descomenta EMBED_* de Ollama
pytest -q                             # 52 pruebas, sin internet
python scripts/preparar_corpus.py     # descarga los PDF externos (Cisco se baja a mano: responde 403)
python scripts/verificar_eval.py      # confirma que cada respuesta esperada está en la página declarada
python -m app.rag.ingest              # indexa el corpus (~5 min con GPU); --continuar retoma si se corta
python scripts/verificar_entorno.py   # revisa .env, Gemini, embeddings, corpus, Chroma, banco y Telegram
python -m app.agent.agente "¿qué es la elasticidad?"
python -m app.bot
```

### Evaluación
```bash
python scripts/verificar_fuga.py --embeddings   # separación banco / evaluación
python scripts/evaluar_recall.py                # recall@k
python scripts/comparar.py                      # con banco (tipo y similitud) vs. sin banco
python scripts/conversaciones_demo.py           # 13 trazas, con la decisión incorrecta y su corrección
```

### Con Docker y en el VPS
```bash
docker compose up -d ollama
docker compose exec ollama ollama pull bge-m3
docker compose up -d --build
docker compose exec agente python scripts/verificar_entorno.py
```
La guía completa (EC2, grupo de seguridad, deploy key de solo lectura, copia de la base vectorial y evidencias) está en [`docs/DESPLIEGUE_AWS.md`](docs/DESPLIEGUE_AWS.md).

---

## Estructura

```
app/
  bot.py               Telegram: long polling, "escribiendo…", un hilo por consulta
  config.py            Configuración leída del .env (cada parámetro comentado)
  llm.py               Cliente del modelo de chat, reintentos y extracción de JSON
  evaluacion.py        Recall@k y los cuatro criterios de la comparación
  agent/
    agente.py          Ciclo de decisión (responder) y fuentes puestas por el código
    clasificador.py    Reglas → LLM → respaldo: RAG | HERRAMIENTA | DIRECTA | FUERA_DE_ALCANCE
    fewshot.py         Selección del banco: por tipo (defecto) o por similitud
    prompts.py         Prompt de sistema e instrucciones por tipo (iguales con y sin banco)
    trazas.py          Una línea JSON por consulta en traces/
  rag/
    ingest.py          PDF → fragmentos por página (doc, página, origen) → embeddings → Chroma
    retriever.py       Recuperación con cuota curso/externo o global
    store.py           Chroma (coseno) y cliente de embeddings
  tools/
    sla.py             Caída permitida, disponibilidad real, SLA en serie y en paralelo
    subnet.py          Análisis de subred IPv4 y VLSM
examples/banco.jsonl   Banco de 104 ejemplos
data/corpus/           PDF del curso (los externos se descargan) + FUENTES.md
data/eval/             Preguntas, criterio declarado y resultados
docs/                  Arquitectura, despliegue y aprovisionamiento de embeddings
scripts/               Corpus, banco, verificaciones y evaluación
tests/                 52 pruebas (pytest) sin llamadas a APIs
```

---

## Seguridad

- **Secretos:** solo en `.env` (permisos `600` en el VPS). Excluidos de git y de la imagen Docker.
- **Logs:** el bot silencia los logs de `httpx` para que el token de Telegram (que va en la URL) no quede escrito; se comprobó en el VPS: 0 apariciones.
- **Red:** el bot no necesita puertos de entrada (long polling). En la EC2 solo está abierto el **22 (SSH)** y únicamente para la IP del administrador. Ollama no publica puertos: solo lo alcanza el agente por la red interna de Docker.
- **Código en el VPS:** se clona con una **deploy key de solo lectura** para este repositorio.

## Limitaciones conocidas

- **El agente sabe lo que dice su corpus, y nada más.** El material del curso no define, por ejemplo, "infraestructura de TI" en general; ante esa pregunta el bot lo dice y ofrece lo relacionado, en vez de inventar.
- **La presentación de seguridad del curso es una imagen pasada por OCR**: algunas páginas tienen ruido ("SSS", "SOS"). La pregunta C04 sale de ahí a propósito, como prueba de robustez.
- **Las respuestas del LLM varían un poco entre ejecuciones**, aun con temperatura baja. Por eso los puntajes se calculan con reglas fijas y las trazas guardan cada decisión.
- **Ruta 2:** no hay modelo ajustado; el comportamiento se enseña con ejemplos en cada petición, con el costo en tokens que muestra la comparación.
