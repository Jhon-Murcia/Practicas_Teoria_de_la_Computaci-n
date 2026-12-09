"""Exporta las gramáticas de la Práctica 7, sus conversiones y los resultados de JFLAP.

En ``automatas/practica7/`` escribe, para cada gramática de ejemplo:

* ``<nombre>.gramatica.jff``: la gramática.
* ``<nombre>.ap.jff``: el autómata de pila que construye este programa.
* ``<nombre>.cadenas.txt``: las cadenas de prueba.
* ``<nombre>.jflap.txt`` y ``<nombre>.ap-jflap.jff``: si se indica dónde está
  JFLAP, el resultado de JFLAP en cada cadena (analizador de fuerza bruta y
  autómata de su conversión LL) y el autómata que construye JFLAP.

Y en ``automatas/practica7/inversa/``, para cada autómata de pila de la
Práctica 6, la gramática que da la conversión inversa (``.gramatica.jff``), con
sus cadenas y, si se indica JFLAP, los resultados de su analizador.

Uso:
    python herramientas/casos_practica7.py                       # sólo exporta
    python herramientas/casos_practica7.py ruta/a/JFLAP7.1.jar   # exporta y corre JFLAP
"""

import itertools
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
sys.path.insert(0, str(RAIZ / "herramientas"))

from algoritmos.ap_gic import ap_a_gic  # noqa: E402
from algoritmos.gic_ap import gic_a_ap  # noqa: E402
from casos_practica6 import nombre_archivo  # noqa: E402
from core import ejemplos_gramatica, ejemplos_pila  # noqa: E402
from formatos.gramatica_fmt import escribir_jff_gramatica  # noqa: E402
from formatos.pila_fmt import escribir_jff_pila  # noqa: E402

CARPETA = RAIZ / "automatas" / "practica7"
LONGITUD = {2: 6, 3: 5, 5: 2}
# Con recursión por la izquierda, la simulación de JFLAP puede tardar mucho en las cadenas rechazadas; por eso
# las expresiones usan cadenas cortas y, aparte, algunas más largas.
EXTRA = {"Expresiones aritméticas": ["i+i", "i*i", "(i)", "i+i*i", "(i+i)*i", "i*(i+i)", "i+", "(i", "i+*i", "()"]}


def cadenas(alfabeto: list[str], extra: list[str] = ()) -> list[str]:
    n = LONGITUD.get(len(alfabeto), 4)
    todas = ["".join(p) for k in range(n + 1) for p in itertools.product(alfabeto, repeat=k)]
    return todas + [w for w in extra if w not in todas]


def escribir(ruta: Path, texto: str) -> None:
    ruta.write_text(texto, encoding="utf-8")
    print(ruta.relative_to(RAIZ))


def correr_jflap(jar: str, gramatica: Path, lista: Path, base: Path) -> None:
    subprocess.run(["java", "-Djava.awt.headless=true", "-cp", jar,
                    str(RAIZ / "herramientas" / "jflap" / "ResultadosGramaticaJFLAP.java"),
                    str(gramatica), str(lista), str(base.with_name(base.name + ".jflap.txt")),
                    str(base.with_name(base.name + ".ap-jflap.jff"))], check=True)


def main() -> None:
    jar = sys.argv[1] if len(sys.argv) > 1 else None
    (CARPETA / "inversa").mkdir(parents=True, exist_ok=True)
    for titulo, fabrica in ejemplos_gramatica.EJEMPLOS.items():
        g = fabrica()
        base = CARPETA / nombre_archivo(titulo)
        escribir(base.with_name(base.name + ".gramatica.jff"), escribir_jff_gramatica(g))
        escribir(base.with_name(base.name + ".ap.jff"), escribir_jff_pila(gic_a_ap(g).automata))
        lista = base.with_name(base.name + ".cadenas.txt")
        escribir(lista, "\n".join(w or "λ" for w in cadenas(g.terminales, EXTRA.get(titulo, []))) + "\n")
        if jar:
            correr_jflap(jar, base.with_name(base.name + ".gramatica.jff"), lista, base)
    escribir(CARPETA / "ejemplo-de-clase.ap-original.jff", escribir_jff_pila(ejemplos_gramatica.ap_clase()))
    for titulo, fabrica in ejemplos_pila.EJEMPLOS.items():
        a = fabrica()
        base = CARPETA / "inversa" / nombre_archivo(titulo)
        escribir(base.with_name(base.name + ".gramatica.jff"), escribir_jff_gramatica(ap_a_gic(a).gramatica))
        lista = base.with_name(base.name + ".cadenas.txt")
        escribir(lista, "\n".join(w or "λ" for w in cadenas(a.alfabeto)) + "\n")
        if jar:
            correr_jflap(jar, base.with_name(base.name + ".gramatica.jff"), lista, base)


if __name__ == "__main__":
    main()
