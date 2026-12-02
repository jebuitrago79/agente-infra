"""Ciclo de decisión del agente (escrito a mano, sin AgentExecutor ni similares).

    pregunta
       │
       ▼
  1. clasificar ──► RAG | HERRAMIENTA | DIRECTA | FUERA_DE_ALCANCE
       │
       ├─ HERRAMIENTA: el LLM elige herramienta y argumentos (JSON)
       │      ├─ JSON inválido o sin herramienta ──► CORRECCIÓN: pasa a RAG
       │      └─ ejecutar() ──► el LLM redacta con el resultado
       │
       ├─ RAG: recuperar k fragmentos ──► el LLM redacta citando [n]
       │       ──► el código agrega la lista de fuentes (doc, página)
       │
       └─ DIRECTA / FUERA_DE_ALCANCE: el LLM responde sin corpus ni herramienta
       │
       ▼
  2. guardar traza (decisión, evidencia, tokens, latencia)
"""
import json
import re
import time
from datetime import datetime

from app import config
from app.agent import fewshot, prompts, trazas
from app.agent.clasificador import Decision, clasificar
from app.llm import chat, extraer_json
from app.tools import HERRAMIENTAS, ejecutar


def _sumar(tokens_total, tokens):
    for k in ("entrada", "salida"):
        if tokens.get(k) is not None:
            tokens_total[k] = (tokens_total.get(k) or 0) + tokens[k]


def _mensajes(tipo, contenido_usuario):
    return [
        {"role": "system", "content": prompts.SISTEMA + "\n\n" + prompts.INSTRUCCION[tipo]},
        {"role": "user", "content": contenido_usuario},
    ]


# --- Paso HERRAMIENTA ------------------------------------------------------
def elegir_herramienta(pregunta, ejemplos, tokens):
    contenido = prompts.bloque_ejemplos(ejemplos, para="llamada") + f"Pregunta: {pregunta}\nJSON:"
    texto, t = chat([
        {"role": "system", "content": prompts.ELEGIR_HERRAMIENTA},
        {"role": "user", "content": contenido},
    ], temperatura=0)
    _sumar(tokens, t)
    datos = extraer_json(texto)
    if not datos or datos.get("herramienta") not in HERRAMIENTAS:
        return None, texto
    return {"herramienta": datos["herramienta"], "argumentos": datos.get("argumentos") or {}}, texto


# --- Paso RAG: fuentes ------------------------------------------------------
def agregar_fuentes(texto, fragmentos):
    """Agrega al final las fuentes de los fragmentos citados con [n].

    La lista la arma el código con los metadatos (doc, página), no el LLM:
    así una página nunca puede ser inventada.
    """
    citados = sorted({int(n) for n in re.findall(r"\[(\d+)\]", texto)})
    validos = [n for n in citados if 1 <= n <= len(fragmentos)]
    invalidos = [n for n in citados if n not in validos]
    usados = [fragmentos[n - 1] for n in validos] or fragmentos
    titulo = "Fuentes:" if validos else "Material revisado (sin cita explícita):"
    vistos, lineas = set(), []
    for f in usados:
        clave = (f["doc"], f["pagina"])
        if clave not in vistos:
            vistos.add(clave)
            lineas.append(f"• {f['doc']}, pág. {f['pagina']}")
    return f"{texto}\n\n{titulo}\n" + "\n".join(lineas), {"citas": validos, "citas_invalidas": invalidos}


# --- Ciclo principal ---------------------------------------------------------
def responder(pregunta, chat_id=None, usar_banco=None, fragmentos=None, decision=None, guardar=True,
              modo_fewshot=None):
    """Responde una pregunta y devuelve (texto, traza).

    usar_banco: True/False para la comparación con y sin ejemplos.
    fragmentos: permite pasar los mismos fragmentos a ambas versiones.
    decision:   permite fijar la decisión (útil en pruebas y comparación).
    modo_fewshot: "tipo" o "similitud" (por defecto, FEWSHOT_MODO del .env).
    """
    usar_banco = config.USAR_BANCO if usar_banco is None else usar_banco
    modo_fewshot = modo_fewshot or config.FEWSHOT_MODO
    inicio = time.perf_counter()
    tokens = {}
    traza = {"fecha": datetime.now().isoformat(timespec="seconds"), "chat_id": chat_id,
             "pregunta": pregunta, "usar_banco": usar_banco, "modo_fewshot": modo_fewshot}

    # 1. Decidir el camino
    decision = decision or clasificar(pregunta)
    traza["decision"] = vars(decision).copy()

    # 2a. Herramienta
    if decision.tipo == "HERRAMIENTA":
        ejemplos = fewshot.seleccionar(pregunta, "HERRAMIENTA", modo_fewshot) if usar_banco else []
        llamada, crudo = elegir_herramienta(pregunta, ejemplos, tokens)
        if llamada is None:
            # Corrección: no hay una herramienta aplicable, se intenta con el corpus
            traza["correccion"] = {"de": "HERRAMIENTA", "a": "RAG",
                                   "motivo": f"no se pudo elegir herramienta: {crudo[:100]!r}"}
            decision = Decision("RAG", "correccion", "la herramienta no aplica a la pregunta")
        else:
            resultado = ejecutar(llamada["herramienta"], llamada["argumentos"])
            traza["herramienta"] = {**llamada, "salida": resultado}
            contenido = (prompts.bloque_ejemplos(ejemplos)
                         + f"Pregunta: {pregunta}\nResultado de la herramienta: "
                         f"{json.dumps(resultado, ensure_ascii=False)}\nRespuesta:")
            texto, t = chat(_mensajes("HERRAMIENTA", contenido))
            _sumar(tokens, t)
            traza["ejemplos"] = [e["id"] for e in ejemplos]

    # 2b. RAG
    if decision.tipo == "RAG":
        from app.rag.retriever import como_contexto, recuperar  # import tardío: requiere Chroma
        fragmentos = fragmentos if fragmentos is not None else recuperar(pregunta)
        traza["recuperacion"] = {"modo": config.RECUPERACION, "k": len(fragmentos), "fragmentos": [
            {"doc": f["doc"], "pagina": f["pagina"], "origen": f.get("origen"),
             "similitud": f.get("similitud")} for f in fragmentos]}
        if not fragmentos:
            texto = "No encontré información sobre eso en los documentos de la materia."
        else:
            ejemplos = fewshot.seleccionar(pregunta, "RAG", modo_fewshot) if usar_banco else []
            contenido = (prompts.bloque_ejemplos(ejemplos)
                         + f"Pregunta: {pregunta}\nFragmentos:\n{como_contexto(fragmentos)}\nRespuesta:")
            texto, t = chat(_mensajes("RAG", contenido))
            _sumar(tokens, t)
            texto, info_citas = agregar_fuentes(texto, fragmentos)
            traza.update(info_citas)
            traza["ejemplos"] = [e["id"] for e in ejemplos]

    # 2c. Directa o fuera de alcance
    if decision.tipo in ("DIRECTA", "FUERA_DE_ALCANCE"):
        ejemplos = fewshot.seleccionar(pregunta, decision.tipo, modo_fewshot) if usar_banco else []
        contenido = prompts.bloque_ejemplos(ejemplos) + f"Mensaje: {pregunta}\nRespuesta:"
        texto, t = chat(_mensajes(decision.tipo, contenido))
        _sumar(tokens, t)
        traza["ejemplos"] = [e["id"] for e in ejemplos]

    # 3. Registrar
    traza["tipo_final"] = decision.tipo
    traza["tokens"] = tokens
    traza["latencia_s"] = round(time.perf_counter() - inicio, 2)
    traza["respuesta"] = texto
    if guardar:
        trazas.guardar(traza)
    return texto, traza


if __name__ == "__main__":
    import sys
    texto, traza = responder(" ".join(sys.argv[1:]) or "¿Qué es la elasticidad?")
    print(texto)
    print(f"\n[{traza['tipo_final']} · {traza['decision']['fuente']} · {traza['latencia_s']} s]")
