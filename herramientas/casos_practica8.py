"""Exporta las máquinas de Turing de ejemplo y obtiene sus resultados en JFLAP.

Para cada máquina escribe en ``automatas/practica8/``:

* ``<nombre>.jff``: la máquina.
* ``<nombre>.cadenas.txt``: las cadenas de prueba (λ es la cadena vacía).
* ``<nombre>.jflap.txt``: si se indica dónde está JFLAP, el resultado, los
  pasos y la cinta final de cada cadena según JFLAP 7.1
  (``herramientas/jflap/ResultadosTuringJFLAP.java``), con límite de 1000 pasos.

Uso:
    python herramientas/casos_practica8.py                       # sólo exporta
    python herramientas/casos_practica8.py ruta/a/JFLAP7.1.jar   # exporta y corre JFLAP
"""

import itertools
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
sys.path.insert(0, str(RAIZ / "herramientas"))

from casos_practica6 import nombre_archivo  # noqa: E402
from core import ejemplos_turing  # noqa: E402
from formatos.turing_fmt import escribir_jff_turing  # noqa: E402

CARPETA = RAIZ / "automatas" / "practica8"
LIMITE = 1000
LONGITUD = {"aⁿbⁿcⁿ": 6, "Palíndromos": 7, "Suma unaria": 6, "Incremento binario": 6, "Nunca se detiene": 2}


def cadenas(alfabeto: list[str], n: int) -> list[str]:
    return ["".join(p) for k in range(n + 1) for p in itertools.product(alfabeto, repeat=k)]


def main() -> None:
    jar = sys.argv[1] if len(sys.argv) > 1 else None
    CARPETA.mkdir(parents=True, exist_ok=True)
    for titulo, fabrica in ejemplos_turing.EJEMPLOS.items():
        m = fabrica()
        base = CARPETA / nombre_archivo(titulo)
        jff = base.with_suffix(".jff")
        jff.write_text(escribir_jff_turing(m), encoding="utf-8")
        lista = base.with_name(base.name + ".cadenas.txt")
        lista.write_text("\n".join(w or "λ" for w in cadenas(m.alfabeto_entrada, LONGITUD[titulo])) + "\n",
                         encoding="utf-8")
        print(jff.relative_to(RAIZ))
        if jar:
            subprocess.run(["java", "-Djava.awt.headless=true", "-cp", jar,
                            str(RAIZ / "herramientas" / "jflap" / "ResultadosTuringJFLAP.java"), str(jff),
                            str(lista), str(base.with_name(base.name + ".jflap.txt")), str(LIMITE)], check=True)


if __name__ == "__main__":
    main()
