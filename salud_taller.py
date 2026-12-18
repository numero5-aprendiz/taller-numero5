"""Comprobación de salud del taller para GitHub Actions.

Verifica, sin secretos y sin red:
- que las páginas públicas existen y no están vacías;
- que la vértebra importa, declara piezas y su validación
  (`resumen()["errores"]`: ids duplicados, dependencias rotas,
  «funciona» con bloqueo, flujos con pasos inexistentes) sale vacía;
- que ningún archivo de texto del repo contiene patrones
  evidentes de secreto (claves privadas, tokens conocidos).
"""
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).parent
PAGINAS = ["index.html", "dashboard.html", "presentacion.html"]
PATRONES_SECRETO = [
    r"BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY",
    r"ghp_[A-Za-z0-9]{20,}",
    r"github_pat_[A-Za-z0-9_]{20,}",
    r"sk-[A-Za-z0-9]{20,}",
    r"AIza[A-Za-z0-9_-]{20,}",
]
EXTENSIONES = {".py", ".html", ".md", ".yml", ".yaml", ".json", ".txt"}


def main() -> int:
    fallos = []
    for nombre in PAGINAS:
        ruta = RAIZ / nombre
        if not ruta.is_file() or ruta.stat().st_size == 0:
            fallos.append(f"falta o vacía: {nombre}")
    try:
        import vertebra_taller as v

        piezas = len(v.PIEZAS)
        if piezas == 0:
            fallos.append("la vértebra no declara piezas")
        for error in v.resumen()["errores"]:
            fallos.append(f"vértebra: {error}")
    except Exception as exc:  # noqa: BLE001
        piezas = 0
        fallos.append(f"vertebra_taller no importa: {exc}")
        patron = re.compile("|".join(PATRONES_SECRETO))
        for ruta in RAIZ.rglob("*"):
            if ruta.is_file() and ruta.suffix in EXTENSIONES and ruta.name != "salud_taller.py":
                if patron.search(ruta.read_text(encoding="utf-8", errors="ignore")):
                    fallos.append(f"posible secreto en {ruta.relative_to(RAIZ)}")
        if fallos:
            print("SALUD: FALLO")
            for fallo in fallos:
                print("-", fallo)
            return 1
        print(f"SALUD: ok — {piezas} piezas en la vértebra, "
              f"{len(PAGINAS)} páginas presentes, sin secretos evidentes")
        return 0


if __name__ == "__main__":
    sys.exit(main())
