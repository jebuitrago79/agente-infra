"""Few-shot dinámico: elige los ejemplos resueltos que van en cada prompt.

Criterio por defecto (FEWSHOT_MODO=tipo), explícito y explicable:
  1. Se filtra el banco por el TIPO que decidió el clasificador.
  2. Dentro del tipo, cada ejemplo tiene una lista de palabras clave.
     Se puntúa cuántas aparecen en la pregunta y se toman los N mejores.
  3. Si ninguno coincide, se toma un ejemplo de cada tema para dar variedad.
Así los ejemplos cambian con cada pregunta, sin búsqueda vectorial.

Criterio alternativo (FEWSHOT_MODO=similitud): similitud de embeddings entre
la pregunta y las preguntas del banco, sin filtrar por tipo. Sirve para
comparar ambos criterios.
"""
import json
import math
from functools import lru_cache
from pathlib import Path

from app import config
from app.agent.clasificador import normalizar


@lru_cache
def cargar_banco(ruta=config.BANCO_PATH):
    ejemplos = []
    for linea in Path(ruta).read_text(encoding="utf-8").splitlines():
        if linea.strip():
            ejemplos.append(json.loads(linea))
    return tuple(ejemplos)


def _puntaje(ejemplo, pregunta_norm):
    return sum(1 for p in ejemplo.get("palabras", []) if normalizar(p) in pregunta_norm)


def por_tipo(pregunta, tipo, n=config.FEWSHOT_N, banco=None):
    banco = banco or cargar_banco()
    candidatos = [e for e in banco if e["tipo"] == tipo]
    q = normalizar(pregunta)
    puntuados = sorted(candidatos, key=lambda e: _puntaje(e, q), reverse=True)  # sorted es estable
    elegidos = [e for e in puntuados if _puntaje(e, q) > 0][:n]
    if len(elegidos) < n:  # completar con temas distintos a los ya elegidos
        temas_usados = {e.get("tema") for e in elegidos}
        for e in candidatos:
            if len(elegidos) >= n:
                break
            if e not in elegidos and e.get("tema") not in temas_usados:
                elegidos.append(e)
                temas_usados.add(e.get("tema"))
        for e in candidatos:  # si aún faltan, cualquiera del tipo
            if len(elegidos) >= n:
                break
            if e not in elegidos:
                elegidos.append(e)
    return elegidos


def _coseno(a, b):
    num = sum(x * y for x, y in zip(a, b))
    return num / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)) or 1)


@lru_cache
def _vectores_banco():
    from app.rag.store import embeber  # import tardío: solo este modo usa embeddings
    banco = cargar_banco()
    vectores = []
    for i in range(0, len(banco), 32):
        vectores += embeber([e["pregunta"] for e in banco[i:i + 32]])
    return tuple(vectores)


def por_similitud(pregunta, n=config.FEWSHOT_N):
    from app.rag.store import embeber
    v = embeber([pregunta])[0]
    banco = cargar_banco()
    pares = sorted(zip(banco, _vectores_banco()), key=lambda p: _coseno(v, p[1]), reverse=True)
    return [e for e, _ in pares[:n]]


def seleccionar(pregunta, tipo, modo=None, n=config.FEWSHOT_N):
    modo = modo or config.FEWSHOT_MODO  # se lee en cada llamada, no al importar el módulo
    if modo == "similitud":
        return por_similitud(pregunta, n)
    return por_tipo(pregunta, tipo, n)
