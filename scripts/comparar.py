"""Compara el agente CON y SIN banco de ejemplos en las 10 preguntas de comparación.

Condiciones (regla de la actividad): ambas versiones reciben la misma pregunta,
el mismo prompt de sistema, la misma decisión del clasificador y los MISMOS
fragmentos recuperados. Solo cambia el bloque de ejemplos del few-shot.

Criterio declarado antes de medir: data/eval/CRITERIO.md

Uso (desde la raíz):  python scripts/comparar.py
Salida:  data/eval/resultados/comparacion.md  y  comparacion_respuestas.jsonl
"""
import sys as _sys
if hasattr(_sys.stdout, "reconfigure"):  # consola de Windows (cp1252) no imprime → ✓ ≤
    _sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    _sys.stderr.reconfigure(encoding="utf-8", errors="replace")
import csv
import json
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from app import config  # noqa: E402
from app.agent.agente import responder  # noqa: E402
from app.agent.clasificador import clasificar  # noqa: E402
from app.evaluacion import puntuar  # noqa: E402
from app.rag.retriever import recuperar  # noqa: E402

PAUSA_S = 2  # respiro entre llamadas para la capa gratuita de Gemini
NOMBRES = {"formato": "Formato", "estructura": "Estructura", "herramienta": "Uso de la herramienta", "citacion": "Citación de fuentes"}


def main():
    filas = list(csv.DictReader(open(RAIZ / "data/eval/comparacion.csv", encoding="utf-8-sig")))
    registros = []
    for fila in filas:
        q = fila["pregunta"]
        decision = clasificar(q)        # una sola decisión para las dos versiones
        fragmentos = recuperar(q)       # los mismos fragmentos para las dos versiones
        print(f"{fila['id']} [{decision.tipo} · {decision.fuente}] {q[:60]}")
        for usar_banco in (True, False):
            texto, traza = responder(q, chat_id="comparacion", usar_banco=usar_banco,
                                     fragmentos=fragmentos, decision=decision)
            p = puntuar(fila, traza, fragmentos)
            registros.append({"id": fila["id"], "version": "con_banco" if usar_banco else "sin_banco",
                              "tipo_esperado": fila["tipo"], "decision": vars(decision),
                              "puntaje": p, "tokens": traza.get("tokens", {}),
                              "latencia_s": traza["latencia_s"], "respuesta": texto,
                              "ejemplos": traza.get("ejemplos", [])})
            print(f"    {'con' if usar_banco else 'sin'} banco: {p['total']}/8  ({traza['latencia_s']} s)")
            time.sleep(PAUSA_S)

    salida = RAIZ / "data/eval/resultados"
    salida.mkdir(parents=True, exist_ok=True)
    with open(salida / "comparacion_respuestas.jsonl", "w", encoding="utf-8") as f:
        for r in registros:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    def prom(version, campo):
        vals = [r for r in registros if r["version"] == version]
        if campo in ("formato", "estructura", "herramienta", "citacion", "total"):
            return sum(r["puntaje"][campo] for r in vals) / len(vals)
        if campo == "latencia":
            return sum(r["latencia_s"] for r in vals) / len(vals)
        tok = [r["tokens"].get("entrada") for r in vals if r["tokens"].get("entrada") is not None]
        return sum(tok) / len(tok) if tok else float("nan")

    md = ["# Comparación: con banco de ejemplos vs. sin banco", "",
          "Mismas 10 preguntas, mismo prompt de sistema, misma decisión y mismos fragmentos. "
          "Solo cambia el bloque de ejemplos. Criterio: `data/eval/CRITERIO.md`.", "",
          f"Modelo: `{config.LLM_MODEL}` · Recuperación: {config.RECUPERACION}, k={config.TOP_K} · "
          f"Ejemplos por consulta: {config.FEWSHOT_N} ({config.FEWSHOT_MODO})", "",
          "## Resumen (promedio por pregunta)", "",
          "| Criterio (0–2) | Con banco | Sin banco |", "|---|---|---|"]
    for c in ("formato", "estructura", "herramienta", "citacion"):
        md.append(f"| {NOMBRES[c]} | {prom('con_banco', c):.2f} | {prom('sin_banco', c):.2f} |")
    md += [f"| **Total (0–8)** | **{prom('con_banco', 'total'):.2f}** | **{prom('sin_banco', 'total'):.2f}** |",
           f"| Tokens de entrada promedio | {prom('con_banco', 'tokens'):.0f} | {prom('sin_banco', 'tokens'):.0f} |",
           f"| Latencia promedio (s) | {prom('con_banco', 'latencia'):.2f} | {prom('sin_banco', 'latencia'):.2f} |",
           "", "## Detalle por pregunta", "",
           "| ID | Tipo | Versión | Formato | Estructura | Herramienta | Citación | Total | Latencia (s) |",
           "|---|---|---|---|---|---|---|---|---|"]
    for r in registros:
        p = r["puntaje"]
        md.append(f"| {r['id']} | {r['tipo_esperado']} | {r['version']} | {p['formato']} | {p['estructura']} | "
                  f"{p['herramienta']} | {p['citacion']} | {p['total']} | {r['latencia_s']} |")
    md += ["", "## Respuestas", ""]
    for r in registros:
        md += [f"### {r['id']} · {r['version']}", "", "```", r["respuesta"], "```", ""]
    (salida / "comparacion.md").write_text("\n".join(md), encoding="utf-8")
    print(f"\nCon banco: {prom('con_banco', 'total'):.2f}/8 · Sin banco: {prom('sin_banco', 'total'):.2f}/8")
    print(f"Tabla guardada en {(salida / 'comparacion.md').relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
