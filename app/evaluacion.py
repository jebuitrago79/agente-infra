"""Métricas de evaluación, separadas de los scripts para poder probarlas.

recall@k:  acierto si algún fragmento recuperado coincide en documento Y página
           con la fila de evaluación (data/eval/README.md).

Comparación con y sin banco: 4 criterios de 0 a 2 puntos, declarados en
data/eval/CRITERIO.md ANTES de medir. Todos se calculan con reglas fijas
sobre la respuesta y la traza, sin juicio subjetivo.
"""
import re
import unicodedata


# ---------- recall@k ----------
def acierto(fragmentos, doc, pagina):
    """Devuelve la posición (1..k) del primer fragmento correcto, o None."""
    for i, f in enumerate(fragmentos, 1):
        if f["doc"] == doc and int(f["pagina"]) == int(pagina):
            return i
    return None


# ---------- utilidades ----------
def _norm(t):
    t = unicodedata.normalize("NFKD", (t or "").lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def _numeros(t):
    """'21,6 min' -> {'21,6'}; normaliza 21.6 y 21,6 al mismo formato."""
    return {n.replace(".", ",") for n in re.findall(r"\d+(?:[.,]\d+)?", t or "")}


def cuerpo(respuesta):
    """La respuesta sin la lista de fuentes que agrega el código."""
    # "Material revisado" es el título actual cuando no hay citas; "Fragmentos consultados" el anterior
    return re.split(r"\n\n(?:Fuentes:|Material revisado|Fragmentos consultados)", respuesta or "")[0]


# ---------- criterios ----------
def puntaje_formato(respuesta):
    """2 = texto plano (sin Markdown) y la primera línea responde directo (≤ 220 caracteres)."""
    texto = cuerpo(respuesta)
    sin_markdown = not re.search(r"\*\*|^#{1,6}\s|__|^\s*[-*]\s", texto, re.M)
    primera = texto.strip().splitlines()[0] if texto.strip() else ""
    directa = 0 < len(primera) <= 220
    return int(sin_markdown) + int(directa)


def puntaje_estructura(respuesta, tipo):
    """RAG: frase directa + viñetas. HERRAMIENTA: viñetas o 'Cálculo:'. Breves: corta."""
    texto = cuerpo(respuesta)
    lineas = [l for l in texto.strip().splitlines() if l.strip()]
    if tipo in ("DIRECTA", "FUERA_DE_ALCANCE"):
        return 2 if len(texto) <= 300 else 1 if len(texto) <= 600 else 0
    vinetas = any(l.lstrip().startswith("•") for l in lineas)
    if tipo == "HERRAMIENTA":
        return int(vinetas) + int("calculo" in _norm(texto))
    return int(len(lineas) >= 2) + int(vinetas)


def puntaje_herramienta(traza, tipo_esperado, respuesta_esperada, respuesta):
    """2 = ruta correcta y, si era de cálculo, herramienta OK con el número esperado."""
    if traza.get("tipo_final") != tipo_esperado:
        return 0
    if tipo_esperado != "HERRAMIENTA":
        return 2  # no usó herramienta cuando no hacía falta
    salida = (traza.get("herramienta") or {}).get("salida") or {}
    if not salida.get("ok"):
        return 0
    # El resultado es el número más largo antes del paréntesis ("99,35 % (0,999 × ...)" -> 99,35).
    # Se acepta cualquier número de la respuesta que, redondeado a los mismos decimales, coincida.
    esperados = sorted(_numeros(respuesta_esperada.split("(")[0]), key=len, reverse=True)
    if not esperados:
        return 2
    clave = esperados[0]
    decimales = len(clave.split(",")[1]) if "," in clave else 0
    objetivo = float(clave.replace(",", "."))
    encontrados = {round(float(n.replace(",", ".")), decimales) for n in _numeros(respuesta)}
    return 2 if objetivo in encontrados else 1


def puntaje_citacion(traza, tipo_esperado, fuente, pagina, fragmentos):
    """RAG: 2 = cita válida que coincide con la fuente esperada; 1 = cita otra; 0 = sin citas.
    Otros tipos: 2 si no inventa citas [n]."""
    citas = traza.get("citas") or []
    if tipo_esperado != "RAG":
        return 2 if not re.search(r"\[\d+\]", cuerpo(traza.get("respuesta", ""))) else 0
    if not citas or traza.get("citas_invalidas"):
        return 0
    citados = [fragmentos[n - 1] for n in citas if 1 <= n <= len(fragmentos)]
    return 2 if acierto(citados, fuente, pagina) else 1


def puntuar(fila, traza, fragmentos):
    tipo = fila["tipo"]
    respuesta = traza.get("respuesta", "")
    p = {
        "formato": puntaje_formato(respuesta),
        "estructura": puntaje_estructura(respuesta, tipo),
        "herramienta": puntaje_herramienta(traza, tipo, fila.get("respuesta_esperada", ""), respuesta),
        "citacion": puntaje_citacion(traza, tipo, fila.get("fuente"), fila.get("pagina") or 0, fragmentos),
    }
    p["total"] = sum(p.values())
    return p
