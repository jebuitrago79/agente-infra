"""Mide recall@k del RAG con las preguntas RAG de data/eval/evaluacion.csv.

Acierto: al menos un fragmento recuperado coincide en documento y página
(regla en data/eval/README.md). Compara los modos de recuperación
"cuota" y "global" con k = 1, 4 y 8.

Uso (desde la raíz):  python scripts/evaluar_recall.py
Salida:  data/eval/resultados/recall.md  y  recall_detalle.csv
"""
import sys as _sys
if hasattr(_sys.stdout, "reconfigure"):  # consola de Windows (cp1252) no imprime → ✓ ≤
    _sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    _sys.stderr.reconfigure(encoding="utf-8", errors="replace")
import csv
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from app import config  # noqa: E402
from app.evaluacion import acierto  # noqa: E402
from app.rag.retriever import recuperar  # noqa: E402
from app.rag.store import embeber  # noqa: E402

KS = (1, 4, 8)
MODOS = ("cuota", "global")


def main():
    filas = [f for f in csv.DictReader(open(RAIZ / "data/eval/evaluacion.csv", encoding="utf-8-sig"))
             if f["tipo"] == "RAG"]
    print(f"{len(filas)} preguntas RAG · calculando embeddings...")
    vectores = embeber([f["pregunta"] for f in filas])  # una sola llamada para todas

    detalle, resumen = [], {}
    for modo in MODOS:
        for k in KS:
            aciertos = 0
            for fila, v in zip(filas, vectores):
                frags = recuperar(fila["pregunta"], k=k, modo=modo, vector=v)
                pos = acierto(frags, fila["fuente"], fila["pagina"])
                aciertos += pos is not None
                if k == config.TOP_K:
                    detalle.append({
                        "modo": modo, "k": k, "id": fila["id"], "acierto": "sí" if pos else "no",
                        "posicion": pos or "", "esperado": f"{fila['fuente']} p.{fila['pagina']}",
                        "primer_recuperado": f"{frags[0]['doc']} p.{frags[0]['pagina']}" if frags else "",
                        "similitud_max": frags[0]["similitud"] if frags else "",
                    })
            resumen[(modo, k)] = aciertos
            print(f"  {modo:6s} k={k}: {aciertos}/{len(filas)}")

    salida = RAIZ / "data/eval/resultados"
    salida.mkdir(parents=True, exist_ok=True)
    with open(salida / "recall_detalle.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(detalle[0]))
        w.writeheader()
        w.writerows(detalle)

    n = len(filas)
    md = ["# Recall@k del RAG", "",
          f"Preguntas RAG: {n} (`data/eval/evaluacion.csv`). Acierto: algún fragmento coincide en documento y página.",
          f"k del agente: **{config.TOP_K}**. Embeddings: `{config.EMBED_MODEL}`. "
          f"Fragmentos: {config.CHUNK_SIZE} caracteres, solape {config.CHUNK_OVERLAP}.", "",
          "| Modo | " + " | ".join(f"k={k}" for k in KS) + " |", "|---|" + "---|" * len(KS)]
    for modo in MODOS:
        md.append(f"| {modo} | " + " | ".join(f"{resumen[(modo, k)]}/{n} ({resumen[(modo, k)] / n:.0%})" for k in KS) + " |")
    md += ["", f"## Detalle con k={config.TOP_K}", "",
           "| Modo | ID | Acierto | Posición | Esperado | Primer recuperado | Similitud |", "|---|---|---|---|---|---|---|"]
    md += [f"| {d['modo']} | {d['id']} | {d['acierto']} | {d['posicion']} | {d['esperado']} | "
           f"{d['primer_recuperado']} | {d['similitud_max']} |" for d in detalle]
    (salida / "recall.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nTabla guardada en {(salida / 'recall.md').relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
