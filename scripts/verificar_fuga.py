"""Verifica que el banco de ejemplos no filtre preguntas de evaluación.

Compara cada pregunta de examples/banco.jsonl contra todas las de
data/eval/*.csv con cuatro controles:
  1. Similitud de texto (difflib) >= 0.60  -> posible copia o paráfrasis cercana.
  2. Palabras de contenido en común (Jaccard) >= 0.50 -> posible paráfrasis.
  3. Mismos porcentajes en una pregunta de cálculo -> mismo ejercicio.
  4. Temas vetados: "¿qué puedes hacer?" y preguntas de cocina.
Opcional:  --embeddings  agrega similitud semántica con Gemini (>= 0.85).

Uso:  python scripts/verificar_fuga.py [--embeddings]
Termina con código 1 si encuentra alguna fuga, para usarlo antes de cada commit.
"""
import sys as _sys
if hasattr(_sys.stdout, "reconfigure"):  # consola de Windows (cp1252) no imprime → ✓ ≤
    _sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    _sys.stderr.reconfigure(encoding="utf-8", errors="replace")
import csv
import difflib
import json
import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
UMBRAL_TEXTO, UMBRAL_JACCARD, UMBRAL_EMB = 0.60, 0.50, 0.85
VETADAS = ("que puedes hacer", "receta", "cocina", "ajiaco", "cocinar")
VACIAS = set("""a al algo ante como con cual cuales cuando cuanta cuanto cuantos de del donde el
en entre es esta este esto hay la las lo los mas me mi muy no o para pero por que se si sin
sobre su sus tiene un una uno y ya qué cuál cuáles cuánto cuánta""".split())


def norm(t):
    t = unicodedata.normalize("NFKD", t.lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def palabras(t):
    return {w for w in re.findall(r"[a-z0-9]+", norm(t)) if w not in VACIAS and len(w) > 2}


def porcentajes(t):
    return {float(x.replace(",", ".")) for x in re.findall(r"(\d+(?:[.,]\d+)?)\s*%", t)}


def main():
    banco = [json.loads(l) for l in (RAIZ / "examples/banco.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    evaluacion = []
    for archivo in sorted((RAIZ / "data/eval").glob("*.csv")):
        evaluacion += list(csv.DictReader(open(archivo, encoding="utf-8-sig")))

    fugas, pares = [], []
    for e in banco:
        qb = e["pregunta"]
        if any(v in norm(qb) for v in VETADAS):
            fugas.append((e["id"], "-", "tema vetado", qb, ""))
        for ev in evaluacion:
            qe = ev["pregunta"]
            ratio = difflib.SequenceMatcher(None, norm(qb), norm(qe)).ratio()
            a, b = palabras(qb), palabras(qe)
            jacc = len(a & b) / len(a | b) if a | b else 0
            pares.append((max(ratio, jacc), e["id"], ev["id"], ratio, jacc, qb, qe))
            if ratio >= UMBRAL_TEXTO:
                fugas.append((e["id"], ev["id"], f"texto {ratio:.2f}", qb, qe))
            elif jacc >= UMBRAL_JACCARD:
                fugas.append((e["id"], ev["id"], f"palabras {jacc:.2f}", qb, qe))
            pb, pe = porcentajes(qb), porcentajes(qe)
            if pb and pe and pb & pe:
                fugas.append((e["id"], ev["id"], f"porcentajes {sorted(pb & pe)}", qb, qe))

    if "--embeddings" in sys.argv:
        sys.path.insert(0, str(RAIZ))
        from app.agent.fewshot import _coseno
        from app.rag.store import embeber
        vb = []
        for i in range(0, len(banco), 32):
            vb += embeber([e["pregunta"] for e in banco[i:i + 32]])
        ve = embeber([ev["pregunta"] for ev in evaluacion])
        for e, x in zip(banco, vb):
            for ev, y in zip(evaluacion, ve):
                c = _coseno(x, y)
                if c >= UMBRAL_EMB:
                    fugas.append((e["id"], ev["id"], f"embeddings {c:.2f}", e["pregunta"], ev["pregunta"]))

    print(f"Banco: {len(banco)} preguntas · Evaluación + comparación: {len(evaluacion)} preguntas")
    print(f"Comparaciones: {len(banco) * len(evaluacion)}\n")
    print("Los 5 pares más parecidos (para el README):")
    for s, ib, ie, r, j, qb, qe in sorted(pares, reverse=True)[:5]:
        print(f"  {ib} vs {ie}  texto={r:.2f} palabras={j:.2f}\n    banco: {qb}\n    eval:  {qe}")
    if fugas:
        print(f"\nPOSIBLES FUGAS ({len(fugas)}):")
        for ib, ie, motivo, qb, qe in fugas:
            print(f"  {ib} vs {ie} [{motivo}]\n    banco: {qb}\n    eval:  {qe}")
        sys.exit(1)
    print("\nSin fugas: ninguna pregunta del banco supera los umbrales.")


if __name__ == "__main__":
    main()
