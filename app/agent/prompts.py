"""Prompts del agente.

El prompt de sistema y las instrucciones por tipo son IDÉNTICOS en la versión
con banco y sin banco. Lo único que cambia entre versiones es el bloque de
ejemplos (few-shot), como exige la regla de comparación.
"""
import json

from app.tools import HERRAMIENTAS

SISTEMA = """Eres InfraBot, asistente de la materia Infraestructura de TI / Sistemas
Distribuidos (Universidad Católica de Colombia). Respondes en español, de forma
clara y breve, para estudiantes de ingeniería. Texto plano: sin Markdown, sin
asteriscos ni almohadillas; usa viñetas con "•" cuando ayuden."""

INSTRUCCION = {
    "RAG": """Responde la pregunta usando ÚNICAMENTE la información de los fragmentos.
Cita cada afirmación con el número del fragmento entre corchetes, por ejemplo [2].
No escribas la lista de fuentes al final: el sistema la agrega.
Nunca uses la palabra "fragmentos" en la respuesta: el usuario no sabe qué son; di "el material".
Si los fragmentos explican el concepto o responden la pregunta, aunque no sea con una definición formal,
responde directamente: no digas que no encontraste una definición.
Solo si los fragmentos de verdad no contienen la respuesta, dilo con honestidad y no inventes:
- Empieza con una frase para el usuario, por ejemplo "No encontré una definición de eso en el material del curso ni en las fuentes consultadas." No menciones la palabra "fragmentos".
- Si alguno trae información relacionada que sí le sirva, ofrécela en una o dos viñetas citándola [n].
- Nunca completes con conocimiento propio lo que no esté en los fragmentos.""",
    "HERRAMIENTA": """Explica el resultado que devolvió la herramienta de cálculo.
No recalcules ni cambies los números. Si la herramienta devolvió un error,
explica el problema de la entrada y cómo corregirla.""",
    "DIRECTA": """Responde de forma breve y cordial. Puedes contar que respondes preguntas
de la materia con fuentes citadas y que calculas SLA, tiempos de caída y subredes IPv4.""",
    "FUERA_DE_ALCANCE": """El mensaje no es de la materia. Dilo con amabilidad en una o dos
frases, sin responder el tema, y ofrece ayuda con temas de infraestructura.""",
}

ELEGIR_HERRAMIENTA = """Elige la herramienta de cálculo y sus argumentos para la pregunta.
Responde SOLO con JSON: {"herramienta": "<nombre>", "argumentos": {...}}
Los porcentajes van como número (99,8 % -> 99.8). Si ninguna herramienta sirve,
responde {"herramienta": null}.

Herramientas disponibles:
""" + "\n".join(
    f"- {nombre}: {h['descripcion']} Argumentos: {json.dumps(h['args'], ensure_ascii=False)}"
    for nombre, h in HERRAMIENTAS.items()
)


# --- Formato de los ejemplos del banco --------------------------------------
def _frags(fragmentos):
    return "\n".join(f"[{f['n']}] (fuente: {f['doc']}, pág. {f['pagina']})\n{f['texto']}" for f in fragmentos)


def formatear_ejemplo(e, para="respuesta"):
    tipo = e["tipo"]
    if tipo == "RAG":
        return f"Pregunta: {e['pregunta']}\nFragmentos:\n{_frags(e['fragmentos'])}\nRespuesta:\n{e['respuesta']}"
    if tipo == "HERRAMIENTA" and para == "llamada":
        return f"Pregunta: {e['pregunta']}\nJSON: {json.dumps(e['llamada'], ensure_ascii=False)}"
    if tipo == "HERRAMIENTA":
        return (f"Pregunta: {e['pregunta']}\nResultado de la herramienta: "
                f"{json.dumps(e['resultado'], ensure_ascii=False)}\nRespuesta:\n{e['respuesta']}")
    return f"Mensaje: {e['pregunta']}\nRespuesta:\n{e['respuesta']}"


def bloque_ejemplos(ejemplos, para="respuesta"):
    if not ejemplos:
        return ""
    cuerpo = "\n\n---\n\n".join(formatear_ejemplo(e, para) for e in ejemplos)
    return f"Ejemplos resueltos (imita su formato y estructura, no su contenido):\n\n{cuerpo}\n\n=====\n\n"
