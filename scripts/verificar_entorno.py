"""Revisa en un minuto que todo esté listo para correr el agente.

Uso (desde la raíz):  python scripts/verificar_entorno.py
Cada línea dice OK o FALLA, y en caso de falla, qué hacer.
"""
import sys as _sys
if hasattr(_sys.stdout, "reconfigure"):  # consola de Windows (cp1252) no imprime → ✓ ≤
    _sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    _sys.stderr.reconfigure(encoding="utf-8", errors="replace")
import json
import sys
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
fallas = 0


def ok(msg):
    print(f"  OK     {msg}")


def falla(msg, ayuda):
    global fallas
    fallas += 1
    print(f"  FALLA  {msg}\n         → {ayuda}")


print("1. Archivo .env")
import os  # noqa: E402

if (RAIZ / ".env").exists():
    ok(".env encontrado")
elif os.getenv("LLM_API_KEY"):
    # En Docker el .env no entra en la imagen: compose pasa sus valores con env_file
    ok("variables recibidas del entorno (env_file de Docker Compose)")
else:
    falla(".env no existe", "Copia .env.example como .env y llena los valores.")
from app import config  # noqa: E402

for var in ("LLM_API_KEY", "LLM_MODEL", "TELEGRAM_TOKEN"):
    (ok if getattr(config, var) else lambda m: falla(m, f"Llena {var} en el .env."))(f"{var} definido")

print("2. Modelo de chat (Gemini)")
try:
    from app.llm import chat
    texto, tokens = chat([{"role": "user", "content": "Responde solo con la palabra OK."}], temperatura=0)
    ok(f"{config.LLM_MODEL} respondió {texto[:20]!r} · tokens {tokens}")
except Exception as e:  # noqa: BLE001
    falla(f"El chat falló: {str(e)[:150]}",
          "Revisa LLM_API_KEY y copia el ID exacto del modelo desde Google AI Studio.")

print("3. Embeddings")
try:
    from app.rag.store import embeber
    v = embeber(["prueba"])[0]
    ok(f"{config.EMBED_MODEL} devuelve vectores de {len(v)} dimensiones")
except Exception as e:  # noqa: BLE001
    falla(f"Los embeddings fallaron: {str(e)[:150]}", "Revisa EMBED_MODEL y EMBED_BASE_URL (si usas Ollama: que esté abierto y ollama pull bge-m3).")

print("4. Corpus")
pdfs = sorted((RAIZ / "data/corpus").glob("*.pdf"))
try:
    sys.path.insert(0, str(RAIZ / "scripts"))
    from preparar_corpus import FUENTES
    faltan = [n for n in FUENTES if not (RAIZ / "data/corpus" / n).exists()]
except Exception:  # noqa: BLE001
    faltan = []
if faltan:
    falla(f"{len(pdfs)} PDF; faltan {len(faltan)} externos", "Corre: python scripts/preparar_corpus.py")
else:
    ok(f"{len(pdfs)} PDF en data/corpus")

print("5. Base vectorial (Chroma)")
try:
    from app.rag.store import coleccion
    n = coleccion().count()
    (ok if n else lambda m: falla(m, "Corre: python -m app.rag.ingest"))(f"{n} fragmentos indexados")
except Exception as e:  # noqa: BLE001
    falla(f"Chroma falló: {str(e)[:150]}", "Corre: python -m app.rag.ingest")

print("6. Banco de ejemplos")
banco = RAIZ / config.BANCO_PATH
n = sum(1 for l in banco.read_text(encoding="utf-8").splitlines() if l.strip()) if banco.exists() else 0
(ok if n >= 100 else lambda m: falla(m, "Corre: python scripts/construir_banco.py"))(f"{n} ejemplos")

print("7. Telegram")
if config.TELEGRAM_TOKEN:
    try:
        url = f"https://api.telegram.org/bot{config.TELEGRAM_TOKEN}/getMe"
        with urllib.request.urlopen(url, timeout=10) as r:
            datos = json.load(r)
        ok(f"Bot @{datos['result']['username']} conectado")
    except Exception:  # noqa: BLE001  (no se imprime el error: la URL contiene el token)
        falla("Telegram rechazó el token o no hay conexión", "Revisa TELEGRAM_TOKEN (lo da @BotFather).")

print("\n" + ("Todo listo." if not fallas else f"{fallas} punto(s) por resolver."))
sys.exit(1 if fallas else 0)
