"""Trazas: una línea JSON por consulta en traces/AAAA-MM-DD.jsonl.

Cada traza registra la decisión del agente (tipo, quién decidió y por qué),
la herramienta usada o los fragmentos recuperados, los ejemplos del banco,
los tokens y la latencia. Es la evidencia que pide el entregable 6.
"""
import json
from datetime import datetime
from pathlib import Path

from app import config


def guardar(traza: dict):
    carpeta = Path(config.TRACES_DIR)
    carpeta.mkdir(parents=True, exist_ok=True)
    archivo = carpeta / f"{datetime.now():%Y-%m-%d}.jsonl"
    with archivo.open("a", encoding="utf-8") as f:
        f.write(json.dumps(traza, ensure_ascii=False) + "\n")
    return archivo
