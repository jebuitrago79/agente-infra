"""
Descarga los PDF externos del corpus a data/corpus/ y verifica que todos
los PDF tengan texto seleccionable (no escaneados).

Uso (desde la raiz del proyecto):
    pip install pypdf
    python scripts/preparar_corpus.py              # descarga lo que falte + verifica
    python scripts/preparar_corpus.py --verificar  # solo verifica lo que ya hay

Los PDF del curso (curso-*.pdf) ya vienen en data/corpus/ y no se descargan.
"""
import sys as _sys
if hasattr(_sys.stdout, "reconfigure"):  # consola de Windows (cp1252) no imprime → ✓ ≤
    _sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    _sys.stderr.reconfigure(encoding="utf-8", errors="replace")
import sys
import time
import urllib.request
from pathlib import Path

CORPUS = Path(__file__).resolve().parent.parent / "data" / "corpus"

# nombre_archivo -> URL oficial (cada URL se comprobo el 2026-11-29)
FUENTES = {
    # Fundamentos de sistemas distribuidos / consenso
    "raft-consensus-ongaro-ousterhout.pdf": "https://raft.github.io/raft.pdf",
    # CAP / PACELC
    "abadi-pacelc-consistency-tradeoffs.pdf": "https://www.cs.umd.edu/~abadi/papers/abadi-pacelc.pdf",
    # Redes
    "rfc9293-tcp.pdf": "https://www.rfc-editor.org/rfc/rfc9293.pdf",
    "cisco-campus-lan-wlan-design-guide.pdf": "https://www.cisco.com/c/en/us/td/docs/solutions/CVD/Campus/cisco-campus-lan-wlan-design-guide.pdf",
    # Cloud computing
    "nist-sp800-145-cloud.pdf": "https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-145.pdf",
    # Virtualizacion y contenedores
    "nist-sp800-125-virtualizacion.pdf": "https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-125.pdf",
    "nist-sp800-190-contenedores.pdf": "https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-190.pdf",
    # Disponibilidad, escalabilidad y balanceo
    "aws-wa-reliability-pillar.pdf": "https://docs.aws.amazon.com/pdfs/wellarchitected/latest/reliability-pillar/wellarchitected-reliability-pillar.pdf",
    "aws-fault-isolation-boundaries.pdf": "https://docs.aws.amazon.com/pdfs/whitepapers/latest/aws-fault-isolation-boundaries/aws-fault-isolation-boundaries.pdf",
    # Observabilidad
    "aws-wa-operational-excellence-pillar.pdf": "https://docs.aws.amazon.com/pdfs/wellarchitected/latest/operational-excellence-pillar/wellarchitected-operational-excellence-pillar.pdf",
    "google-dapper-tracing.pdf": "https://static.googleusercontent.com/media/research.google.com/en//archive/papers/dapper-2010-1.pdf",
    # FinOps
    "aws-wa-cost-optimization-pillar.pdf": "https://docs.aws.amazon.com/pdfs/wellarchitected/latest/cost-optimization-pillar/wellarchitected-cost-optimization-pillar.pdf",
    # Seguridad
    "nist-sp800-207-zero-trust.pdf": "https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-207.pdf",
    "aws-wa-security-pillar.pdf": "https://docs.aws.amazon.com/pdfs/wellarchitected/latest/security-pillar/wellarchitected-security-pillar.pdf",
    # Continuidad y recuperacion ante desastres
    "nist-sp800-34r1-contingencia.pdf": "https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-34r1.pdf",
    # Infraestructura como codigo / DevOps
    "aws-introduction-devops-iac.pdf": "https://docs.aws.amazon.com/pdfs/whitepapers/latest/introduction-devops-aws/introduction-devops-aws.pdf",
    # Documentacion de arquitectura
    "aws-adr-architectural-decision-records.pdf": "https://docs.aws.amazon.com/pdfs/prescriptive-guidance/latest/architectural-decision-records/architectural-decision-records.pdf",
}

MIN_CHARS_POR_PAGINA = 200  # por debajo de esto, probablemente es escaneado


def descargar():
    CORPUS.mkdir(parents=True, exist_ok=True)
    for nombre, url in FUENTES.items():
        destino = CORPUS / nombre
        if destino.exists() and destino.stat().st_size > 0:
            print(f"[ya existe] {nombre}")
            continue
        print(f"[bajando]   {nombre}")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (corpus-rag)"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                datos = r.read()
            if not datos.startswith(b"%PDF"):
                print(f"   !! no es PDF (revisa la URL en el navegador): {url}")
                continue
            destino.write_bytes(datos)
            print(f"   ok, {len(datos) / 1e6:.1f} MB")
        except Exception as e:  # noqa: BLE001
            print(f"   !! fallo: {e}\n      descargalo a mano desde {url} y guardalo como {nombre}")
        time.sleep(1)


def verificar():
    try:
        from pypdf import PdfReader
    except ImportError:
        sys.exit("Falta pypdf: pip install pypdf")
    print(f"\n{'archivo':52} {'pags':>5} {'chars/pag':>10}  estado")
    malos = 0
    for pdf in sorted(CORPUS.glob("*.pdf")):
        try:
            lector = PdfReader(str(pdf))
            paginas = len(lector.pages)
            chars = sum(len(p.extract_text() or "") for p in lector.pages)
        except Exception as e:  # noqa: BLE001
            print(f"{pdf.name:52} ERROR: {e}")
            malos += 1
            continue
        media = chars / max(paginas, 1)
        ok = media >= MIN_CHARS_POR_PAGINA
        malos += not ok
        print(f"{pdf.name:52} {paginas:5} {media:10.0f}  {'OK' if ok else 'POCO TEXTO'}")
    faltan = [n for n in FUENTES if not (CORPUS / n).exists()]
    if faltan:
        print("\nFaltan:", ", ".join(faltan))
    print("\nListo." if not (malos or faltan) else "\nRevisa los marcados arriba.")


if __name__ == "__main__":
    if "--verificar" not in sys.argv:
        descargar()
    verificar()
