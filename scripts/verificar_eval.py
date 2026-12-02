"""
Comprueba que la respuesta de cada pregunta RAG de data/eval/*.csv esté
en el documento y la página declarados (página física del PDF, empezando en 1).
Si la frase clave no aparece en esa página, busca en todo el documento y
dice en qué página(s) está, para que corrijas el CSV.

Uso (desde la raíz del proyecto):
    python scripts/verificar_eval.py
"""
import sys as _sys
if hasattr(_sys.stdout, "reconfigure"):  # consola de Windows (cp1252) no imprime → ✓ ≤
    _sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    _sys.stderr.reconfigure(encoding="utf-8", errors="replace")
import csv
import unicodedata
from pathlib import Path

from pypdf import PdfReader

RAIZ = Path(__file__).resolve().parent.parent
CORPUS = RAIZ / "data" / "corpus"
EVAL = RAIZ / "data" / "eval"

# Frase corta que debe aparecer en la página citada (se compara sin tildes ni mayúsculas)
CLAVES = {
    "E01": "heterogeneidad", "E02": "paralelismo", "E03": "idempotentes",
    "E04": "nombres logicos", "E05": "varias copias", "E06": "por operacion",
    "E07": "latencia", "E08": "cuello de botella", "E09": "mttf",
    "E10": "0,9934", "E11": "rto", "E12": "waf", "E13": "least connections",
    "E14": "sincr", "E15": "trazos", "E16": "sintomas", "E17": "70–90%",
    "E18": "dos contrasenas", "E19": "5432", "E20": "rapid elasticity",
    "C01": "operate", "C02": "playbook", "C03": "consecuencias",
    "C04": "asegura la nube", "C05": "nat gateway",
}


def normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto.lower())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return " ".join(texto.split())


cache = {}


def paginas(nombre):
    if nombre not in cache:
        cache[nombre] = [normalizar(p.extract_text() or "") for p in PdfReader(str(CORPUS / nombre)).pages]
    return cache[nombre]


errores = 0
for archivo in sorted(EVAL.glob("*.csv")):
    for fila in csv.DictReader(open(archivo, encoding="utf-8-sig")):
        if fila["tipo"] != "RAG":
            continue
        qid, doc, pag = fila["id"], fila["fuente"], int(fila["pagina"])
        clave = normalizar(CLAVES.get(qid, ""))
        if not clave:
            print(f"{qid}: sin frase clave en CLAVES, agrégala")
            errores += 1
            continue
        if not (CORPUS / doc).exists():
            print(f"{qid}: falta {doc} (corre scripts/preparar_corpus.py)")
            errores += 1
            continue
        textos = paginas(doc)
        if pag <= len(textos) and clave in textos[pag - 1]:
            print(f"{qid}: OK  {doc} p.{pag}")
        else:
            donde = [i + 1 for i, t in enumerate(textos) if clave in t]
            print(f"{qid}: REVISAR  {doc} p.{pag} -> la clave aparece en {donde or 'ninguna página'}")
            errores += 1

print("\nTodo coincide." if not errores else f"\n{errores} fila(s) por revisar.")
