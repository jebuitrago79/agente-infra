"""Registro de herramientas.

El agente no llama funciones directamente: pide una herramienta por nombre
con argumentos en JSON, y `ejecutar` valida, ejecuta y devuelve siempre un
diccionario con `ok`. Así un error de entrada nunca tumba el bot.
"""
from . import sla, subnet
from .sla import ErrorEntrada

HERRAMIENTAS = {
    "caida_permitida": {
        "fn": sla.caida_permitida,
        "descripcion": "Tiempo de caída permitido por año/mes/semana/día para un SLA.",
        "args": {"disponibilidad_pct": "número, ej. 99.95"},
    },
    "disponibilidad_desde_caida": {
        "fn": sla.disponibilidad_desde_caida,
        "descripcion": "Disponibilidad real a partir de minutos caídos en un periodo.",
        "args": {"minutos_caida": "número", "periodo": "año|mes|semana|día"},
    },
    "disponibilidad_compuesta": {
        "fn": sla.disponibilidad_compuesta,
        "descripcion": "Disponibilidad de componentes en serie o en paralelo.",
        "args": {"componentes_pct": "lista de números", "modo": "serie|paralelo"},
    },
    "analizar_subred": {
        "fn": subnet.analizar,
        "descripcion": "Red, máscara, broadcast, rango de hosts y hosts útiles de un CIDR IPv4.",
        "args": {"cidr": "texto, ej. 10.0.5.77/22"},
    },
    "vlsm": {
        "fn": subnet.vlsm,
        "descripcion": "Divide una red base en subredes de distinto tamaño según hosts requeridos.",
        "args": {"cidr_base": "texto", "requerimientos": "objeto {nombre: hosts}"},
    },
}


def ejecutar(nombre, argumentos):
    if nombre not in HERRAMIENTAS:
        return {"ok": False, "error": f"Herramienta desconocida: {nombre}"}
    if not isinstance(argumentos, dict):
        return {"ok": False, "error": "Los argumentos deben ser un objeto JSON."}
    try:
        return {"ok": True, "herramienta": nombre, "resultado": HERRAMIENTAS[nombre]["fn"](**argumentos)}
    except ErrorEntrada as e:
        return {"ok": False, "herramienta": nombre, "error": str(e)}
    except TypeError as e:  # argumentos faltantes o con nombre equivocado
        return {"ok": False, "herramienta": nombre, "error": f"Argumentos incorrectos: {e}"}
