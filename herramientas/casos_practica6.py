"""Exporta los autómatas de pila de ejemplo y obtiene sus resultados en JFLAP.

Para cada ejemplo escribe en ``automatas/practica6/``:

* ``<nombre>.jff`` y ``<nombre>.json``: el autómata.
* ``<nombre>.cadenas.txt``: todas las cadenas sobre su alfabeto hasta cierta
  longitud (λ es la cadena vacía).
* ``<nombre>.jflap.txt``: si se indica dónde está JFLAP, el resultado de cada
  cadena según el simulador de JFLAP 7.1 (``herramientas/jflap/ResultadosJFLAP.java``).

Uso:
    python herramientas/casos_practica6.py                       # sólo exporta
    python herramientas/casos_practica6.py ruta/a/JFLAP7.1.jar   # exporta y corre JFLAP

Las pruebas (``tests/test_pila.py``) comparan el simulador del programa con los
``.jflap.txt`` guardados, así que la integración continua no necesita JFLAP.
"""

import itertools
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from core import ejemplos_pila  # noqa: E402
from formatos.pila_fmt import escribir_jff_pila, escribir_json_pila  # noqa: E402

CARPETA = RAIZ / "automatas" / "practica6"
LONGITUD = {2: 8, 3: 5}   # longitud máxima según el tamaño del alfabeto


def nombre_archivo(texto: str) -> str:
    texto = texto.replace("ⁿ", "n").replace("ᴿ", "r").replace("(", " ").replace(")", " ")
    texto = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", texto.lower()).strip("-")


def cadenas(alfabeto: list[str]) -> list[str]:
    n = LONGITUD.get(len(alfabeto), 4)
    return ["".join(p) for k in range(n + 1) for p in itertools.product(alfabeto, repeat=k)]


def main() -> None:
    jar = sys.argv[1] if len(sys.argv) > 1 else None
    CARPETA.mkdir(parents=True, exist_ok=True)
    for titulo, fabrica in ejemplos_pila.EJEMPLOS.items():
        a = fabrica()
        base = CARPETA / nombre_archivo(titulo)
        base.with_suffix(".jff").write_text(escribir_jff_pila(a), encoding="utf-8")
        base.with_suffix(".json").write_text(escribir_json_pila(a), encoding="utf-8")
        lista = base.with_name(base.name + ".cadenas.txt")
        lista.write_text("\n".join(w or "λ" for w in cadenas(a.alfabeto)) + "\n", encoding="utf-8")
        print(base.with_suffix(".jff").relative_to(RAIZ))
        if jar:
            subprocess.run(["java", "-Djava.awt.headless=true", "-cp", jar,
                            str(RAIZ / "herramientas" / "jflap" / "ResultadosJFLAP.java"),
                            str(base.with_suffix(".jff")), a.criterio, str(lista),
                            str(base.with_name(base.name + ".jflap.txt"))], check=True)


if __name__ == "__main__":
    main()
