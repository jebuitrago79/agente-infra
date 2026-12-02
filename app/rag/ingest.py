"""Ingesta del corpus: documentos -> fragmentos -> embeddings -> Chroma.

Uso:  python -m app.rag.ingest
Cada fragmento guarda el documento y la página de origen, que es lo que
luego permite citar la fuente en cada respuesta.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

from pypdf import PdfReader

from app import config
from app.rag.store import coleccion, embeber


def leer_paginas(ruta: Path):
    """Devuelve [(numero_pagina, texto)]. Los .md/.txt cuentan como página 1."""
    if ruta.suffix.lower() == ".pdf":
        lector = PdfReader(str(ruta))
        for i, pagina in enumerate(lector.pages, start=1):
            yield i, pagina.extract_text() or ""
    else:
        yield 1, ruta.read_text(encoding="utf-8", errors="ignore")


def limpiar(texto: str) -> str:
    texto = re.sub(r"-\n(\w)", r"\1", texto)  # une palabras cortadas con guion
    texto = re.sub(r"[ \t]+", " ", texto)
    texto = re.sub(r"\n{2,}", "\n\n", texto)
    return texto.strip()


def fragmentar(texto: str, tam=config.CHUNK_SIZE, solape=config.CHUNK_OVERLAP):
    """Ventana deslizante por caracteres que intenta cortar en fin de oración."""
    fragmentos, inicio = [], 0
    while inicio < len(texto):
        fin = min(inicio + tam, len(texto))
        if fin < len(texto):
            corte = texto.rfind(". ", inicio + tam // 2, fin)
            if corte != -1:
                fin = corte + 1
        trozo = texto[inicio:fin].strip()
        if len(trozo) > 80:  # descarta restos sin contenido (números de página, etc.)
            fragmentos.append(trozo)
        if fin >= len(texto):
            break
        inicio = fin - solape
    return fragmentos


def construir_fragmentos(corpus_dir=config.CORPUS_DIR):
    salida = []
    for ruta in sorted(Path(corpus_dir).glob("*")):
        if ruta.suffix.lower() not in {".pdf", ".md", ".txt"}:
            continue
        if ruta.name.upper().startswith(("FUENTES", "README")):
            continue  # metadatos del corpus, no contenido
        for pagina, texto in leer_paginas(ruta):
            for n, trozo in enumerate(fragmentar(limpiar(texto))):
                uid = hashlib.sha1(f"{ruta.name}|{pagina}|{n}".encode()).hexdigest()[:16]
                salida.append({
                    "id": uid,
                    "texto": trozo,
                    "meta": {
                        "doc": ruta.name,
                        "pagina": pagina,
                        "fragmento": n,
                        # material del curso vs. externo: permite filtrar o priorizar al recuperar
                        "origen": "curso" if ruta.name.startswith("curso-") else "externo",
                    },
                })
    return salida


def main():
    fragmentos = construir_fragmentos()
    if not fragmentos:
        raise SystemExit(f"No encontré documentos en {config.CORPUS_DIR}")
    # Copia legible de los fragmentos para revisar y para la evaluación recall@k
    Path("data/fragmentos.jsonl").write_text(
        "\n".join(json.dumps(f, ensure_ascii=False) for f in fragmentos), encoding="utf-8"
    )
    # --continuar: retoma una ingesta interrumpida sin borrar lo ya cargado
    continuar = "--continuar" in sys.argv
    col = coleccion(reiniciar=not continuar)
    ya = set(col.get(include=[])["ids"]) if continuar else set()
    if ya:
        print(f"  Retomando: {len(ya)} fragmentos ya estaban en Chroma")
    lote = 32  # lotes pequeños para no chocar con el límite de la capa gratuita
    for i in range(0, len(fragmentos), lote):
        parte = [f for f in fragmentos[i:i + lote] if f["id"] not in ya]
        if not parte:
            continue
        col.add(
            ids=[f["id"] for f in parte],
            documents=[f["texto"] for f in parte],
            metadatas=[f["meta"] for f in parte],
            embeddings=embeber([f["texto"] for f in parte]),
        )
        print(f"  {min(i + lote, len(fragmentos))}/{len(fragmentos)} fragmentos cargados")
    # Resumen por documento: sirve para ver si algún documento domina el índice
    from collections import Counter
    por_doc = Counter(f["meta"]["doc"] for f in fragmentos)
    por_origen = Counter(f["meta"]["origen"] for f in fragmentos)
    for doc, n in por_doc.most_common():
        print(f"  {n:5d}  {doc}")
    print(f"Listo: {len(fragmentos)} fragmentos de {len(por_doc)} documentos. Por origen: {dict(por_origen)}")


if __name__ == "__main__":
    main()
