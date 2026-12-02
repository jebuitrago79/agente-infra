"""Llamadas al modelo de chat (Gemini por su API compatible con OpenAI)."""
import json
import re
import time

from openai import RateLimitError

from app import config
from app.rag.store import llm


def chat(mensajes, temperatura=0.2, intentos=4):
    """Devuelve (texto, uso_de_tokens). Reintenta si la capa gratuita responde 429."""
    for i in range(intentos):
        try:
            r = llm().chat.completions.create(
                model=config.LLM_MODEL, messages=mensajes, temperature=temperatura
            )
            uso = getattr(r, "usage", None)
            tokens = {
                "entrada": getattr(uso, "prompt_tokens", None),
                "salida": getattr(uso, "completion_tokens", None),
            }
            return (r.choices[0].message.content or "").strip(), tokens
        except RateLimitError:
            time.sleep(2 ** i * 5)
    raise RuntimeError("El modelo no respondió después de varios reintentos.")


def extraer_json(texto):
    """Saca el primer objeto JSON del texto, aunque venga dentro de ```json ... ```.

    No usamos el modo JSON del proveedor para no depender de él: si el modelo
    devuelve algo que no se puede leer, el agente lo trata como un fallo y
    aplica su ruta de respaldo.
    """
    m = re.search(r"\{.*\}", texto or "", re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return None
