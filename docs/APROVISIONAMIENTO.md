# Aprovisionamiento del modelo de embeddings

**Decisión:** los embeddings se calculan con **bge-m3 servido por Ollama**, en local. Gemini sigue siendo el modelo de chat: clasifica, elige la herramienta y redacta.
**Fecha:** 2026-12-01 · **Estado:** adoptada · **Commit:** `3376796`

---

## 1. Contexto

El agente responde con RAG. Para eso, cada fragmento del corpus se convierte en un vector (embedding) que se guarda en Chroma. Cada pregunta también se convierte en vector para buscar los fragmentos más parecidos. **El modelo de embeddings debe ser el mismo al indexar y al consultar.** Si no lo es, los vectores no se pueden comparar.

El diseño original usaba `gemini-embedding-001`. Así había un solo proveedor para todo y bastaba una API key, la de la capa gratuita de Google AI Studio.

## 2. Problema

Al indexar el corpus completo apareció este error:

```
429 RESOURCE_EXHAUSTED
Quota exceeded for metric: embed_content_free_tier_requests, limit: 1000,
model: gemini-embedding-1.0 — Embed content requests per day limit exceeded on Free Tier.
```

| Dato | Valor |
|---|---|
| Fragmentos del corpus (26 PDF, `CHUNK_SIZE=900`) | **5772** (354 del curso y 5418 externos) |
| Tokens aproximados por indexar | ~1,04 M |
| Límite de la capa gratuita | **1000 embeddings por día**: cada texto cuenta, aunque vaya en un lote |
| Indexado antes de agotar la cuota | 704 fragmentos (12 %) |
| Tiempo para indexar todo con la capa gratuita | **~6 días** |

Hay además dos efectos secundarios:
- **Cada consulta gasta cuota.** Cuando se agota, el agente deja de responder con el corpus durante el resto del día. Esto afectaría también a la evaluación (`evaluar_recall.py`, `comparar.py`) y a la demo en vivo.
- **Por minuto también hay límite de tokens.** Con lotes de 32 fragmentos, la ingesta chocaba con ese límite cada ~3 lotes y avanzaba a ~100 fragmentos por minuto, incluso antes de agotar la cuota diaria.

## 3. Alternativas consideradas

| Opción | Costo | Tiempo de indexación | Inconvenientes | Resultado |
|---|---|---|---|---|
| **A. Esperar con la capa gratuita** | 0 | ~6 días | La cuota diaria se agota en cada intento y deja sin RAG al agente | Descartada |
| **B. Activar facturación en Gemini** | ~USD 0,15 por indexación | ~10–15 min | Exige tarjeta y deja el proyecto atado a un proveedor de pago. Cada nueva indexación cuesta de nuevo | Descartada: viable, pero no necesaria |
| **C. Recortar el corpus externo** (quitar los 5 documentos más largos, ~3500 fragmentos) | 0 | ~2 días | Pierde fuentes y obliga a cambiar `FUENTES.md`. El límite diario sigue ahí para consultas y evaluación | Descartada |
| **D. Embeddings locales con `sentence-transformers`** | 0 | Minutos | Agrega PyTorch (~2 GB) a `requirements.txt` y a la imagen Docker. Cambia el código del cliente | Descartada |
| **E. Embeddings locales con Ollama (bge-m3)** | 0 | Minutos con GPU | Requiere Ollama en la máquina que corre el agente, incluida la EC2 | **Elegida** |

## 4. Por qué Ollama con bge-m3

1. **Sin límite ni costo.** Corre en la máquina propia. Se puede reindexar cuantas veces haga falta, por ejemplo al ajustar `CHUNK_SIZE`, sin gastar cuota.
2. **Cambio mínimo de código.** Ollama expone una API compatible con OpenAI (`/v1/embeddings`), y el proyecto ya usa el cliente `openai`. Bastó con separar la URL y la llave de los embeddings de las del chat (`EMBED_BASE_URL` y `EMBED_API_KEY` en `app/config.py`). No se añadió ninguna dependencia de Python.
3. **Multilingüe.** El curso está en español y la mayoría de las fuentes externas en inglés. bge-m3 está entrenado para recuperar entre idiomas: una pregunta en español encuentra fragmentos en inglés. Modelos como `nomic-embed-text` o el modelo por defecto de Chroma (`all-MiniLM-L6-v2`) están pensados para inglés.
4. **Contexto largo.** bge-m3 acepta hasta 8192 tokens por texto, muy por encima de los ~250 tokens de un fragmento de 900 caracteres. Ningún fragmento se trunca.
5. **Reversible.** Volver a Gemini solo requiere editar el `.env` y reindexar. El código usa Gemini por defecto si `EMBED_BASE_URL` no está definido.
6. **La cuota de Gemini queda para el chat.** El modelo de chat (`gemini-3.5-flash-lite`) tiene su propia cuota. Ahora solo la consumen la clasificación y la redacción.

### Lo que cambia

| Aspecto | Antes (Gemini) | Ahora (bge-m3) |
|---|---|---|
| Dimensión de los vectores | 3072 | 1024 |
| Dónde se calculan | API de Google | Ollama, local (GPU o CPU) |
| Límite | 1000 por día | Ninguno |
| Base de Chroma | — | **Se reindexó desde cero**: los vectores de 3072 y 1024 dimensiones no se pueden mezclar |
| Proveedores del sistema | 1 (Gemini) | 2: Gemini para el chat y Ollama para los embeddings |

**Consecuencia para la documentación:** `ARQUITECTURA.md` y `SUSTENTACION.md` justificaban "un solo proveedor para todo". Ahora hay dos. Siguen sin justificar LiteLLM: el cliente `openai` habla con ambos porque los dos exponen la misma API.

## 5. Aprovisionamiento en el PC de desarrollo (Windows)

Equipo usado: 31 GB de RAM y una NVIDIA RTX 5060. Ollama 0.40 ya estaba instalado.

```powershell
# 1. Instalar Ollama (si no está): https://ollama.com/download
# 2. Descargar el modelo (~1,2 GB)
ollama pull bge-m3

# 3. Comprobar que responde
curl http://localhost:11434/v1/embeddings -H "Content-Type: application/json" `
     -d '{\"model\":\"bge-m3\",\"input\":[\"prueba\"]}'
```

En `.env`:
```ini
EMBED_MODEL=bge-m3
EMBED_BASE_URL=http://localhost:11434/v1/
EMBED_API_KEY=ollama        # Ollama no valida la llave, pero el cliente openai exige una
```

Indexar y verificar:
```powershell
python -m app.rag.ingest              # desde cero
python -m app.rag.ingest --continuar  # retoma si se interrumpió
python scripts/verificar_entorno.py   # el punto 3 debe decir "bge-m3 devuelve vectores de 1024 dimensiones"
```

Ollama debe estar abierto (icono en la bandeja del sistema) siempre que corra el agente, no solo durante la ingesta: cada pregunta se embebe en ese momento.

## 6. Aprovisionamiento en AWS EC2

En producción, el bot también necesita bge-m3 para embeber cada pregunta. La base de Chroma se indexa en el PC y se copia a la EC2, como indica el paso 7 de `DESPLIEGUE_AWS.md`, así que en la EC2 Ollama **solo embebe preguntas cortas** y le basta la CPU.

### Tamaño de la instancia

| Proceso | RAM aproximada |
|---|---|
| Ubuntu + Docker | ~0,4 GB |
| Contenedor del agente (`mem_limit: 1g`) | ≤ 1 GB |
| Ollama con bge-m3 cargado (CPU) | ~1,2–1,5 GB |
| **Total** | **~3 GB** |

La `t3.small` (2 GB) que proponía la guía ya no alcanza. **Se usa una `t3.medium` (2 vCPU, 4 GB).** El costo por hora es aproximadamente el doble, y sigue dentro de los créditos de AWS para el periodo de la sustentación.

### Servicio de Ollama en `docker-compose.yml`

> Se aplica al archivo del repositorio y a `DESPLIEGUE_AWS.md` en la Parte D, antes de desplegar.

```yaml
services:
  ollama:
    image: ollama/ollama
    container_name: ollama
    restart: unless-stopped
    volumes:
      - ollama:/root/.ollama        # el modelo descargado persiste entre reinicios
    mem_limit: 2g

  agente:
    build: .
    container_name: infrabot
    env_file: .env
    environment:
      EMBED_BASE_URL: http://ollama:11434/v1/   # nombre del servicio dentro de la red de compose
      EMBED_API_KEY: ollama
      EMBED_MODEL: bge-m3
    depends_on: [ollama]
    restart: unless-stopped
    volumes:
      - ./data:/app/data
      - ./traces:/app/traces
    mem_limit: 1g
    logging:
      driver: json-file
      options: { max-size: "10m", max-file: "3" }

volumes:
  ollama:
```

Ollama no publica ningún puerto hacia fuera: solo lo alcanza el contenedor del agente por la red interna de compose. El grupo de seguridad sigue abriendo únicamente el puerto 22 para tu IP.

### Pasos en la EC2

```bash
docker compose up -d ollama
docker compose exec ollama ollama pull bge-m3     # una sola vez; queda en el volumen
docker compose up -d --build agente
docker compose logs -f agente
```

**Importante:** la carpeta `data/chroma` copiada desde el PC se indexó con bge-m3. Si en la EC2 se usara otro modelo de embeddings, las búsquedas devolverían resultados sin sentido, sin dar ningún error. Los valores de `EMBED_MODEL` deben coincidir en ambos lados.

## 7. Riesgos y mitigaciones

| Riesgo | Mitigación |
|---|---|
| Ollama cerrado en el PC: el agente falla al embeber la pregunta | `verificar_entorno.py` lo detecta en el punto 3 y dice qué hacer |
| Se indexa con un modelo y se consulta con otro | `EMBED_MODEL` se fija en el `.env` y en `docker-compose.yml`. `evaluar_recall.py` deja registrado el modelo en su informe |
| Falta memoria en la EC2 | `mem_limit` por contenedor e instancia t3.medium |
| La latencia de la CPU en la EC2 | Embeber una pregunta corta en CPU debería tomar una fracción de segundo, frente a los segundos que tarda el LLM. Se mide en la Parte D |
| Los resultados de recall cambian respecto a Gemini | La evaluación (Parte C) aún no se había corrido, así que el criterio de `CRITERIO.md` no se ve afectado. Se mide directamente con bge-m3 |
