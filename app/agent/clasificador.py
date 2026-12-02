"""Clasificación de la pregunta: decide qué camino toma el agente.

Tipos:  RAG | HERRAMIENTA | DIRECTA | FUERA_DE_ALCANCE

Se decide en dos etapas:
  1. Reglas deterministas (regex). Son gratis, instantáneas y explicables,
     y cubren los casos inequívocos: una IP/CIDR o un porcentaje de SLA.
  2. Si ninguna regla aplica, el LLM clasifica y devuelve JSON.
  Si el LLM falla o devuelve algo inválido, el respaldo es RAG: es la
  opción más segura porque responde con fuentes o admite que no encontró.
"""
import re
import unicodedata
from dataclasses import dataclass

from app import config
from app.llm import chat, extraer_json

TIPOS = ("RAG", "HERRAMIENTA", "DIRECTA", "FUERA_DE_ALCANCE")


@dataclass
class Decision:
    tipo: str
    fuente: str   # "regla" | "llm" | "respaldo"
    motivo: str


def normalizar(texto):
    texto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in texto if not unicodedata.combining(c))


# --- Etapa 1: reglas -------------------------------------------------------
RE_CIDR = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\s*/\s*\d{1,2}\b")
RE_IP = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")
RE_PORCENTAJE = re.compile(r"\d+(?:[.,]\d+)?\s*%")
PALABRAS_SLA = ("sla", "disponibilidad", "caida", "downtime", "uptime", "inactividad", "nueves")
PALABRAS_SUBRED = ("subred", "subnet", "mascara", "hosts", "vlsm", "broadcast")
# Señales de pregunta conceptual. Corrección v2: la v1 mandaba a la herramienta
# "¿Qué significa un SLA de 99,99 % en Multi-AZ según el curso?" solo por tener
# un porcentaje; esa pregunta se responde con el corpus, no con un cálculo.
RE_CONCEPTUAL = re.compile(r"\b(que significa|significado|segun|por que|explica|define|definicion|"
                           r"diferencia|ventaja|desventaja|cuando conviene|para que sirve)\b")
RE_SALUDO = re.compile(r"\b(hola|buenas|buenos dias|buenas tardes|buenas noches|gracias|"
                       r"muchas gracias|chao|adios|hasta luego|hey)\b")


def por_reglas(pregunta):
    n = normalizar(pregunta)
    if RE_CIDR.search(n):
        return Decision("HERRAMIENTA", "regla", "contiene una red en notación CIDR")
    if RE_IP.search(n) and any(p in n for p in PALABRAS_SUBRED):
        return Decision("HERRAMIENTA", "regla", "contiene una IP y pide datos de subred")
    if RE_PORCENTAJE.search(n) and any(p in n for p in PALABRAS_SLA):
        if config.REGLAS_VERSION >= 2 and RE_CONCEPTUAL.search(n):
            return None  # tiene números, pero pide un concepto: que decida el LLM
        return Decision("HERRAMIENTA", "regla", "contiene un porcentaje y habla de SLA/disponibilidad")
    # Saludo: solo si, quitando el saludo, quedan 3 palabras o menos.
    # "Hola, ¿qué tal?" es DIRECTA; "Hola, ¿qué es el teorema CAP?" sigue al LLM.
    if RE_SALUDO.search(n):
        resto = re.findall(r"\w+", RE_SALUDO.sub(" ", n))
        if len(resto) <= 3:
            return Decision("DIRECTA", "regla", "mensaje corto de saludo")
    return None


# --- Etapa 2: LLM ----------------------------------------------------------
PROMPT_CLASIFICADOR = """Clasifica el mensaje de un estudiante para un asistente de la materia
Infraestructura de TI / Sistemas Distribuidos. Responde SOLO con JSON:
{"tipo": "<TIPO>", "motivo": "<una frase>"}

Tipos:
- RAG: pregunta conceptual de la materia (sistemas distribuidos, CAP/PACELC, redes,
  cloud, virtualización, contenedores, disponibilidad, balanceo, observabilidad,
  FinOps, seguridad, continuidad/DR, IaC, documentación de arquitectura).
- HERRAMIENTA: pide un CÁLCULO concreto con números: tiempo de caída de un SLA,
  disponibilidad a partir de minutos caídos, SLA compuesto en serie o paralelo,
  datos de una subred IPv4 o división VLSM.
- DIRECTA: saludo, agradecimiento o pregunta sobre qué hace el asistente.
- FUERA_DE_ALCANCE: cualquier tema ajeno a la materia."""


def por_llm(pregunta):
    try:
        texto, _ = chat([
            {"role": "system", "content": PROMPT_CLASIFICADOR},
            {"role": "user", "content": pregunta},
        ], temperatura=0)
    except Exception as e:  # red caída, cuota agotada, error del proveedor
        return Decision("RAG", "respaldo", f"el clasificador no respondió: {type(e).__name__}")
    datos = extraer_json(texto)
    if not datos or datos.get("tipo") not in TIPOS:
        return Decision("RAG", "respaldo", f"respuesta del clasificador no válida: {texto[:80]!r}")
    return Decision(datos["tipo"], "llm", datos.get("motivo", ""))


def clasificar(pregunta):
    return por_reglas(pregunta) or por_llm(pregunta)
