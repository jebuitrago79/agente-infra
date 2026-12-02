import sys as _sys
if hasattr(_sys.stdout, "reconfigure"):  # consola de Windows (cp1252) no imprime → ✓ ≤
    _sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    _sys.stderr.reconfigure(encoding="utf-8", errors="replace")
