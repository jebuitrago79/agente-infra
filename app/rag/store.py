"""Acceso a la base vectorial (Chroma) y al modelo de embeddings.

Calculamos los embeddings nosotros (no la función por defecto de Chroma)
para controlar qué modelo se usa y que sea el mismo en ingesta y consulta.
"""
import time

from openai import OpenAI, RateLimitError

from app import config

_cliente_emb = None


def cliente_embeddings():
    """Cliente de embeddings (puede ser otro proveedor que el del chat, p. ej. Ollama local)."""
    global _cliente_emb
    if _cliente_emb is None:
        _cliente_emb = OpenAI(api_key=config.EMBED_API_KEY, base_url=config.EMBED_BASE_URL)
    return _cliente_emb


def embeber(textos, intentos=10):
    """Embeddings con reintentos: la capa gratuita de Gemini limita peticiones por minuto."""
    for i in range(intentos):
        try:
            r = cliente_embeddings().embeddings.create(model=config.EMBED_MODEL, input=textos)
            return [d.embedding for d in r.data]
        except RateLimitError:
            espera = min(2 ** i * 5, 60)  # 5, 10, 20, 40, 60, 60... s (el límite se renueva cada minuto)
            print(f"  Límite de peticiones alcanzado, reintento en {espera} s")
            time.sleep(espera)
    raise RuntimeError("Se agotaron los reintentos de embeddings.")


def coleccion(reiniciar=False):
    import chromadb  # import tardío: el clasificador y las pruebas no necesitan Chroma

    cliente = chromadb.PersistentClient(path=config.CHROMA_DIR)
    if reiniciar:
        try:
            cliente.delete_collection(config.COLECCION)
        except Exception:
            pass
    # Distancia coseno: estándar para embeddings de texto
    return cliente.get_or_create_collection(config.COLECCION, metadata={"hnsw:space": "cosine"})
