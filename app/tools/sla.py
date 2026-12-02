"""Calculadora de disponibilidad y SLA.

Funciones puras: reciben números, validan y devuelven diccionarios.
No dependen del LLM, así se pueden probar y explicar de forma aislada.
"""
from math import prod

# Minutos de cada periodo de referencia (año de 365 días, mes de 30 días)
PERIODOS_MIN = {
    "año": 365 * 24 * 60,
    "mes": 30 * 24 * 60,
    "semana": 7 * 24 * 60,
    "día": 24 * 60,
}


class ErrorEntrada(ValueError):
    """Entrada inválida para la herramienta (se le muestra al usuario)."""


def _validar_porcentaje(p, nombre="disponibilidad"):
    if not isinstance(p, (int, float)) or isinstance(p, bool):
        raise ErrorEntrada(f"La {nombre} debe ser un número, recibí {p!r}.")
    if not 0 < p <= 100:
        raise ErrorEntrada(f"La {nombre} debe estar entre 0 (excluido) y 100; recibí {p}.")
    return p / 100


def _fmt_min(m):
    """Convierte minutos a texto legible: 52.56 min -> '52 min 34 s'."""
    s = round(m * 60)
    d, s = divmod(s, 86400)
    h, s = divmod(s, 3600)
    mi, s = divmod(s, 60)
    partes = [f"{d} d" if d else "", f"{h} h" if h else "", f"{mi} min" if mi else "", f"{s} s" if s else ""]
    return " ".join(p for p in partes if p) or "0 s"


def caida_permitida(disponibilidad_pct):
    """Tiempo de inactividad permitido por periodo para un SLA dado (ej. 99.9)."""
    a = _validar_porcentaje(disponibilidad_pct)
    salida = {}
    for periodo, minutos in PERIODOS_MIN.items():
        caida = (1 - a) * minutos
        salida[periodo] = {"minutos": round(caida, 4), "horas": round(caida / 60, 4), "legible": _fmt_min(caida)}
    return {"disponibilidad_pct": disponibilidad_pct, "caida_permitida": salida}


def disponibilidad_desde_caida(minutos_caida, periodo="mes"):
    """Disponibilidad real a partir de los minutos caídos en un periodo."""
    if periodo not in PERIODOS_MIN:
        raise ErrorEntrada(f"Periodo no válido: {periodo!r}. Usa uno de {list(PERIODOS_MIN)}.")
    if not isinstance(minutos_caida, (int, float)) or isinstance(minutos_caida, bool) or minutos_caida < 0:
        raise ErrorEntrada("Los minutos de caída deben ser un número mayor o igual a 0.")
    total = PERIODOS_MIN[periodo]
    if minutos_caida > total:
        raise ErrorEntrada(f"{minutos_caida} min supera la duración del periodo ({total} min).")
    disp = (1 - minutos_caida / total) * 100
    return {"periodo": periodo, "minutos_caida": minutos_caida, "disponibilidad_pct": round(disp, 5)}


def disponibilidad_compuesta(componentes_pct, modo="serie"):
    """Disponibilidad de un sistema de componentes.

    serie:    todos deben funcionar      -> A = A1 * A2 * ... * An
    paralelo: basta con que uno funcione -> A = 1 - (1-A1)(1-A2)...(1-An)
    """
    if not isinstance(componentes_pct, (list, tuple)) or len(componentes_pct) == 0:
        raise ErrorEntrada("Debes indicar al menos un componente.")
    if len(componentes_pct) > 50:
        raise ErrorEntrada("Máximo 50 componentes.")
    a = [_validar_porcentaje(p, f"disponibilidad del componente {i+1}") for i, p in enumerate(componentes_pct)]
    if modo == "serie":
        total = prod(a)
    elif modo == "paralelo":
        total = 1 - prod(1 - x for x in a)
    else:
        raise ErrorEntrada("El modo debe ser 'serie' o 'paralelo'.")
    pct = total * 100
    return {
        "modo": modo,
        "componentes_pct": list(componentes_pct),
        "disponibilidad_pct": round(pct, 6),
        "caida_anual": _fmt_min((1 - total) * PERIODOS_MIN["año"]),
        "caida_anual_horas": round((1 - total) * PERIODOS_MIN["año"] / 60, 2),
    }
