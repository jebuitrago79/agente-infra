"""Configuración central, leída del archivo .env (nunca se sube al repo)."""
import os

from dotenv import load_dotenv

load_dotenv()

# Cualquier proveedor con API compatible con OpenAI (OpenAI, Gemini, Groq, etc.)
LLM_BASE_URL = os.getenv("LLM_BASE_URL") or None
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "")  # copia el ID exacto desde Google AI Studio
EMBED_MODEL = os.getenv("EMBED_MODEL", "gemini-embedding-001")
# Proveedor de embeddings: por defecto el mismo del chat. Para embeddings locales sin
# límite diario usa Ollama: EMBED_BASE_URL=http://localhost:11434/v1/ y EMBED_MODEL=bge-m3
EMBED_BASE_URL = os.getenv("EMBED_BASE_URL") or LLM_BASE_URL
EMBED_API_KEY = os.getenv("EMBED_API_KEY") or LLM_API_KEY or "ollama"

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "")

# Parámetros del RAG (debes poder justificar cada valor en la sustentación)
CORPUS_DIR = os.getenv("CORPUS_DIR", "data/corpus")
CHROMA_DIR = os.getenv("CHROMA_DIR", "data/chroma")
COLECCION = os.getenv("COLECCION", "infra_ti")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "900"))        # caracteres por fragmento
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "150"))  # solape para no cortar ideas
TOP_K = int(os.getenv("TOP_K", "4"))                    # fragmentos recuperados por consulta

RECUPERACION = os.getenv("RECUPERACION", "cuota")      # cuota | global

# Versión de las reglas del clasificador (1 = original, 2 = con la corrección conceptual)
REGLAS_VERSION = int(os.getenv("REGLAS_VERSION", "2"))

# Few-shot dinámico
BANCO_PATH = os.getenv("BANCO_PATH", "examples/banco.jsonl")
FEWSHOT_N = int(os.getenv("FEWSHOT_N", "3"))            # ejemplos por consulta
FEWSHOT_MODO = os.getenv("FEWSHOT_MODO", "tipo")        # tipo (por defecto) | similitud
USAR_BANCO = os.getenv("USAR_BANCO", "1") == "1"        # 0 = versión sin ejemplos (comparación)

TRACES_DIR = os.getenv("TRACES_DIR", "traces")
