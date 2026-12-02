# Arquitectura de InfraBot

## Diagrama general

```mermaid
flowchart LR
    U[Estudiante<br/>Telegram] -- mensaje --> TG[API de Telegram]
    subgraph EC2["AWS EC2 t3.medium · Docker Compose"]
        BOT[app/bot.py<br/>long polling]
        AG[app/agent/agente.py<br/>ciclo de decisión]
        CL[clasificador.py<br/>reglas + LLM]
        FS[fewshot.py<br/>banco de 104 ejemplos]
        TL[app/tools<br/>SLA y subredes]
        RT[retriever.py<br/>recuperación con cuota]
        DB[(Chroma<br/>data/chroma)]
        TR[(traces/*.jsonl)]
        OL[Ollama<br/>bge-m3 embeddings]
    end
    GEM[Gemini API<br/>chat]

    BOT -- consulta HTTPS saliente --> TG
    BOT --> AG
    AG --> CL
    AG --> FS
    AG --> TL
    AG --> RT
    RT --> DB
    CL -. clasifica .-> GEM
    RT -- embeddings --> OL
    AG -. redacta .-> GEM
    AG --> TR
```

**Cómo leerlo:** las flechas continuas son llamadas dentro del servidor; las punteadas, llamadas a la API de Gemini. Los embeddings se calculan dentro de la EC2, en el contenedor de Ollama. Todo el tráfico hacia afuera sale de la EC2: el bot le pregunta a Telegram si hay mensajes nuevos (long polling), así que la EC2 no necesita puertos de entrada abiertos para el bot.

## Componente por componente

**Bot (`app/bot.py`)**
Recibe los mensajes de Telegram con long polling y muestra "escribiendo…" mientras el agente trabaja. Ejecuta el agente en otro hilo para no bloquear a otros usuarios.

**Ciclo de decisión (`app/agent/agente.py`)**
Es el corazón del agente y está escrito a mano. Primero clasifica la pregunta, luego sigue la ruta que corresponde (herramienta, RAG o respuesta directa) y al final guarda la traza.

**Clasificador (`app/agent/clasificador.py`)**
Decide el tipo de pregunta en dos etapas. Primero aplica reglas deterministas: una red CIDR, un porcentaje junto a "SLA" o un saludo corto. Si ninguna aplica, el LLM decide y devuelve JSON. Si el JSON no es válido, usa RAG como respaldo.

**Few-shot dinámico (`app/agent/fewshot.py` + `examples/banco.jsonl`)**
Filtra el banco por el tipo de la pregunta y elige los 3 ejemplos con más palabras clave en común. Esos ejemplos se agregan al prompt para enseñar el formato de respuesta. Los pesos del modelo no cambian.

**Herramientas (`app/tools/`)**
Calculadora de disponibilidad y SLA (caída permitida, disponibilidad real, SLA en serie y en paralelo) y calculadora de subredes IPv4 (análisis y VLSM). Validan sus entradas y nunca tumban el bot: siempre devuelven un resultado o un error explicado.

**RAG (`app/rag/`)**
La ingesta parte cada página de los PDF en fragmentos de 900 caracteres con un solape de 150 y guarda el documento, la página y el origen (curso o externo). La recuperación trae 4 fragmentos: 2 del curso y 2 externos.

**Chroma (`data/chroma`)**
Base vectorial guardada en disco, dentro del mismo contenedor. Usa distancia coseno.

**Gemini (chat)**
El modelo de chat (`gemini-3.5-flash-lite`) clasifica, elige la herramienta y redacta.

**Ollama (embeddings)**
`bge-m3`, local y multilingüe, genera los embeddings del corpus y de cada pregunta. Se eligió porque la capa gratuita de Gemini limita los embeddings a 1000 por día y el corpus tiene 5772 fragmentos (ver `APROVISIONAMIENTO.md`). Los dos exponen la API compatible con OpenAI, así que el mismo cliente `openai` habla con ambos y no hace falta LiteLLM.

**Trazas (`traces/`)**
Una línea JSON por consulta. Guarda la decisión y quién la tomó, los fragmentos o la herramienta usada, los ejemplos del banco, los tokens y la latencia.

## Flujo de una pregunta

```mermaid
flowchart TD
    P[Pregunta] --> R{¿Aplica una regla?}
    R -- sí --> T[Tipo decidido]
    R -- no --> L[El LLM clasifica en JSON]
    L -- JSON inválido --> RAG
    L --> T
    T --> H{Tipo}
    H -- HERRAMIENTA --> E[El LLM elige herramienta y argumentos]
    E -- ninguna aplica --> C[Corrección: pasa a RAG] --> RAG
    E --> X[Se ejecuta la herramienta] --> W1[El LLM explica el resultado]
    H -- RAG --> RAG[Recupera 4 fragmentos] --> W2[El LLM redacta citando n] --> F[El código agrega documento y página]
    H -- DIRECTA / FUERA --> W3[El LLM responde breve]
    W1 & F & W3 --> TZ[Se guarda la traza]
```

## Decisiones técnicas y su justificación

| Decisión | Alternativa descartada | Por qué |
|---|---|---|
| Ruta 2 (few-shot dinámico) | Ruta 1 (fine-tuning con LoRA) | Plazo de 3 días y VPS sin GPU. El banco se puede reutilizar con otro modelo sin reentrenar |
| Gemini para el chat y Ollama (bge-m3) para los embeddings, ambos con la API compatible con OpenAI | Gemini para todo; LiteLLM como gateway | Los embeddings de Gemini gratis se limitan a 1000/día (el corpus necesita 5772). Ollama no tiene límite ni costo y es multilingüe. El cliente `openai` cambia de proveedor solo editando el `.env` |
| Chroma en disco | pgvector, Qdrant | No requiere otro servicio. Es suficiente para miles de fragmentos y corre dentro del mismo contenedor |
| Fragmentos de 900 caracteres con solape de 150, por página | Fragmentos que cruzan páginas | La cita de página siempre es exacta |
| Recuperación con cuota (2 del curso y 2 externos) | Top-k global | Los PDF de AWS y NIST son unas 10 veces más largos que las diapositivas y las taparían. Se compara con el recall@k |
| Reglas antes del LLM | Solo el LLM | Los casos obvios son gratis, instantáneos y deterministas, y se explican línea por línea |
| Fuentes armadas por el código | Que el LLM escriba las fuentes | El LLM no puede inventar una página |
| Telegram con long polling | Webhook | No requiere dominio, certificado ni puertos de entrada |
| EC2 t3.medium | t3.small, t3.micro | Ollama con bge-m3 (~1,5 GB) y el agente (~1 GB) no caben en 2 GB |
