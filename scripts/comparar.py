"""Compara el agente CON y SIN banco de ejemplos en las 10 preguntas de comparación,
y dos criterios de selección del banco: por tipo (el de defecto) y por similitud.

Condiciones (regla de la actividad): todas las versiones reciben la misma pregunta,
el mismo prompt de sistema, la misma decisión del clasificador y los MISMOS
fragmentos recuperados. Solo cambia el bloque de ejemplos del few-shot.

Criterio declarado antes de medir: data/eval/CRITERIO.md (y su adenda 1)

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
from app.agent.fewshot import cargar_banco  # noqa: E402
from app.evaluacion import puntuar  # noqa: E402
from app.rag.retriever import recuperar  # noqa: E402

PAUSA_S = 2  # respiro entre llamadas para la capa gratuita de Gemini
VERSIONES = [  # (nombre, usar_banco, modo de selección del banco)
    ("con_banco", True, "tipo"),
    ("con_banco_similitud", True, "similitud"),
    ("sin_banco", False, None),
]
TITULOS = {"con_banco": "Con banco (tipo)", "con_banco_similitud": "Con banco (similitud)", "sin_banco": "Sin banco"}
NOMBRES = {"formato": "Formato", "estructura": "Estructura", "herramienta": "Uso de la herramienta",
           "citacion": "Citación de fuentes"}


def main():
    tipo_de = {e["id"]: e["tipo"] for e in cargar_banco()}
    filas = list(csv.DictReader(open(RAIZ / "data/eval/comparacion.csv", encoding="utf-8-sig")))
    registros = []
    for fila in filas:
        q = fila["pregunta"]
        decision = clasificar(q)        # una sola decisión para todas las versiones
        fragmentos = recuperar(q)       # los mismos fragmentos para todas las versiones
        print(f"{fila['id']} [{decision.tipo} · {decision.fuente}] {q[:60]}")
        for version, usar_banco, modo in VERSIONES:
            texto, traza = responder(q, chat_id="comparacion", usar_banco=usar_banco,
                                     fragmentos=fragmentos, decision=decision, modo_fewshot=modo)
            p = puntuar(fila, traza, fragmentos)
            ejemplos = traza.get("ejemplos", [])
            registros.append({"id": fila["id"], "version": version,
                              "tipo_esperado": fila["tipo"], "decision": vars(decision),
                              "puntaje": p, "tokens": traza.get("tokens", {}),
                              "latencia_s": traza["latencia_s"], "respuesta": texto,
                              "ejemplos": ejemplos,
                              # dato que no puntúa: ejemplos de un tipo distinto al de la ruta final
                              "ejemplos_otro_tipo": sum(tipo_de[e] != traza["tipo_final"] for e in ejemplos)})
            print(f"    {version:20s} {p['total']}/8  ({traza['latencia_s']} s · ejemplos {ejemplos})")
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
        if campo == "otro_tipo":
            return sum(r["ejemplos_otro_tipo"] for r in vals) / len(vals)
        tok = [r["tokens"].get("entrada") for r in vals if r["tokens"].get("entrada") is not None]
        return sum(tok) / len(tok) if tok else float("nan")

    nombres = [v[0] for v in VERSIONES]

    def fila_md(titulo, campo, fmt):
        return f"| {titulo} | " + " | ".join(fmt.format(prom(n, campo)) for n in nombres) + " |"

    md = ["# Comparación: con banco de ejemplos vs. sin banco (y selección por tipo vs. por similitud)", "",
          "Mismas 10 preguntas, mismo prompt de sistema, misma decisión y mismos fragmentos. "
          "Solo cambia el bloque de ejemplos. Criterio: `data/eval/CRITERIO.md` (adenda 1 para la similitud).", "",
          f"Modelo: `{config.LLM_MODEL}` · Embeddings: `{config.EMBED_MODEL}` · "
          f"Recuperación: {config.RECUPERACION}, k={config.TOP_K} · Ejemplos por consulta: {config.FEWSHOT_N}", "",
          "## Resumen (promedio por pregunta)", "",
          "| Criterio (0–2) | " + " | ".join(TITULOS[n] for n in nombres) + " |",
          "|---|" + "---|" * len(nombres)]
    for c in ("formato", "estructura", "herramienta", "citacion"):
        md.append(fila_md(NOMBRES[c], c, "{:.2f}"))
    md += [fila_md("**Total (0–8)**", "total", "**{:.2f}**"),
           fila_md("Tokens de entrada promedio", "tokens", "{:.0f}"),
           fila_md("Latencia promedio (s)", "latencia", "{:.2f}"),
           fila_md("Ejemplos de otro tipo por pregunta (no puntúa)", "otro_tipo", "{:.1f}"),
           "", "## Detalle por pregunta", "",
           "| ID | Tipo | Versión | Formato | Estructura | Herramienta | Citación | Total | Ejemplos | Latencia (s) |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for r in registros:
        p = r["puntaje"]
        md.append(f"| {r['id']} | {r['tipo_esperado']} | {r['version']} | {p['formato']} | {p['estructura']} | "
                  f"{p['herramienta']} | {p['citacion']} | {p['total']} | {', '.join(r['ejemplos']) or '—'} | "
                  f"{r['latencia_s']} |")
    md += ["", "## Respuestas", ""]
    for r in registros:
        md += [f"### {r['id']} · {r['version']}", "", "```", r["respuesta"], "```", ""]
    (salida / "comparacion.md").write_text("\n".join(md), encoding="utf-8")
    print("\n" + " · ".join(f"{TITULOS[n]}: {prom(n, 'total'):.2f}/8" for n in nombres))
    print(f"Tabla guardada en {(salida / 'comparacion.md').relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
