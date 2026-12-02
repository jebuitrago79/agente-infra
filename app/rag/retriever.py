"""Recuperación: pregunta -> k fragmentos más cercanos con su fuente.

Dos modos (variable RECUPERACION en .env):
  global: los k fragmentos más parecidos de todo el corpus.
  cuota:  la mitad sale del material del curso y la otra mitad de los
          documentos externos. Evita que los PDF largos de AWS/NIST tapen
          las diapositivas de la profesora.
"""
from app import config
from app.rag.store import coleccion, embeber


def _consultar(col, vector, k, filtro=None):
    r = col.query(query_embeddings=[vector], n_results=k, where=filtro)
    salida = []
    for texto, meta, dist, uid in zip(r["documents"][0], r["metadatas"][0], r["distances"][0], r["ids"][0]):
        salida.append({
            "id": uid,
            "texto": texto,
            "doc": meta["doc"],
            "pagina": meta["pagina"],
            "origen": meta.get("origen", "externo"),
            "similitud": round(1 - dist, 4),  # coseno: 1 = idéntico
        })
    return salida


def recuperar(pregunta: str, k: int = config.TOP_K, modo: str = config.RECUPERACION, vector=None):
    """vector: embedding ya calculado (la evaluación lo reutiliza para no repetir llamadas)."""
    col = coleccion()
    vector = vector or embeber([pregunta])[0]  # un solo embedding sirve para todas las consultas
    if modo == "global":
        return _consultar(col, vector, k)
    if modo != "cuota":
        raise ValueError(f"Modo de recuperación desconocido: {modo}")
    k_curso = (k + 1) // 2           # con k=4: 2 del curso y 2 externos
    k_ext = k - k_curso
    curso = _consultar(col, vector, k_curso, {"origen": "curso"})
    externos = _consultar(col, vector, k_ext, {"origen": "externo"}) if k_ext else []
    # Se ordenan por similitud para que el LLM vea primero lo más relevante
    return sorted(curso + externos, key=lambda f: f["similitud"], reverse=True)


def como_contexto(fragmentos):
    """Formato que verá el LLM: cada fragmento numerado con su etiqueta de fuente."""
    return "\n\n".join(
        f"[{i}] (fuente: {f['doc']}, pág. {f['pagina']})\n{f['texto']}"
        for i, f in enumerate(fragmentos, start=1)
    )


if __name__ == "__main__":
    import sys
    for f in recuperar(" ".join(sys.argv[1:]) or "¿Qué es un SLA?"):
        print(f"{f['similitud']:.3f}  [{f['origen']}] {f['doc']} p.{f['pagina']}  {f['texto'][:90]!r}")
