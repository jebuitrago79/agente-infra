"""Genera las trazas de 13 conversaciones (entregable 6).

Cubre las cuatro rutas, un error de entrada manejado por la herramienta y el
caso de decisión incorrecta y su corrección:
  - Con REGLAS_VERSION=1, la regla "porcentaje + SLA" envía a la herramienta
    una pregunta conceptual (decisión incorrecta).
  - Con REGLAS_VERSION=2 (versión actual), la misma pregunta va al LLM y se
    responde con el corpus (decisión corregida).

Ninguna pregunta está en data/eval/ ni en el banco de ejemplos.

Uso (desde la raíz):  python scripts/conversaciones_demo.py
Salida:  data/eval/resultados/trazas_demo.jsonl (las 13 trazas completas, versionadas)
         data/eval/resultados/trazas_demo.md (resumen legible)
         traces/AAAA-MM-DD.jsonl (registro diario del agente; no se versiona)
"""
import sys as _sys
if hasattr(_sys.stdout, "reconfigure"):  # consola de Windows (cp1252) no imprime → ✓ ≤
    _sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    _sys.stderr.reconfigure(encoding="utf-8", errors="replace")
import json
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from app import config  # noqa: E402
from app.agent.agente import responder  # noqa: E402

CASO_ERROR = "¿Qué significa un SLA de 99,99 % en un despliegue Multi-AZ activo-pasivo según el curso?"

CONVERSACIONES = [
    # (mensaje, versión de reglas, nota para el informe)
    ("Buenas", 2, "Saludo resuelto por regla"),
    ("¿Qué es el teorema CAP?", 2, "Conceptual: RAG"),
    ("¿Qué es la consistencia eventual y cuándo conviene usarla?", 2, "Conceptual: RAG"),
    ("¿Qué propone NIST con la arquitectura Zero Trust?", 2, "Conceptual con fuente externa: RAG"),
    ("¿Cuánto downtime mensual tolera un SLA de 99,4 %?", 2, "Cálculo de SLA: herramienta por regla"),
    ("Tres servidores web en paralelo con 98,8 % cada uno, ¿qué disponibilidad tienen juntos?", 2, "SLA en paralelo: herramienta"),
    ("Analiza la red 10.50.8.0/21", 2, "Subred: herramienta por regla"),
    ("Reparte 172.18.0.0/24 con VLSM: sistemas 70 hosts, contabilidad 40 y gerencia 12", 2, "VLSM: herramienta"),
    ("Analiza la red 192.168.1.0/35", 2, "Entrada inválida: la herramienta la rechaza y el agente lo explica"),
    ("¿Qué es el RPO en un plan de continuidad?", 2, "Conceptual: RAG"),
    ("¿Quién va a ganar la Champions este año?", 2, "Fuera de alcance"),
    (CASO_ERROR, 1, "DECISIÓN INCORRECTA (reglas v1): la regla manda a la herramienta una pregunta conceptual"),
    (CASO_ERROR, 2, "CORRECCIÓN (reglas v2): la señal conceptual hace que decida el LLM y se use el corpus"),
]


def main():
    original = config.REGLAS_VERSION
    resumen = ["# Trazas de conversaciones de demostración", "",
               "Generadas con `scripts/conversaciones_demo.py`. Las 13 trazas completas (JSON) están en `trazas_demo.jsonl`.", "",
               "| # | Mensaje | Reglas | Decisión | Decidió | Ruta final | Evidencia | Latencia (s) |",
               "|---|---|---|---|---|---|---|---|"]
    detalle, completas = [], []
    try:
        for i, (msg, version, nota) in enumerate(CONVERSACIONES, 1):
            config.REGLAS_VERSION = version
            texto, traza = responder(msg, chat_id="demo")
            completas.append(traza)
            d = traza["decision"]
            if "herramienta" in traza:
                h = traza["herramienta"]
                evidencia = f"{h['herramienta']} → {'ok' if h['salida']['ok'] else 'error: ' + h['salida']['error'][:40]}"
            elif "recuperacion" in traza:
                frs = traza["recuperacion"]["fragmentos"]
                evidencia = f"{len(frs)} fragmentos; citas {traza.get('citas', [])}"
            else:
                evidencia = "sin corpus ni herramienta"
            if "correccion" in traza:
                evidencia += " · corrección automática a RAG"
            resumen.append(f"| {i} | {msg} | v{version} | {d['tipo']} | {d['fuente']} | "
                           f"{traza['tipo_final']} | {evidencia} | {traza['latencia_s']} |")
            detalle += [f"### {i}. {nota}", "", f"**Mensaje:** {msg}", "",
                        f"**Decisión:** {d['tipo']} (por {d['fuente']}: {d['motivo']})", "",
                        "```", texto, "```", ""]
            print(f"{i:2d}. [{d['tipo']} · {d['fuente']} → {traza['tipo_final']}] {msg[:60]}")
            time.sleep(2)
    finally:
        config.REGLAS_VERSION = original

    salida = RAIZ / "data/eval/resultados"
    salida.mkdir(parents=True, exist_ok=True)
    with open(salida / "trazas_demo.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(t, ensure_ascii=False) + "\n" for t in completas)
    (salida / "trazas_demo.md").write_text("\n".join(resumen + ["", "## Respuestas", ""] + detalle),
                                           encoding="utf-8")
    print(f"\nResumen en {(salida / 'trazas_demo.md').relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
