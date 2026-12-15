"""Exporta la máquina universal, las tres máquinas y las 18 codificaciones ⟨M, w⟩ (Práctica 9).

En ``automatas/practica9/`` escribe:

* ``mtu.jff``: la máquina de Turing universal de cuatro cintas.
* ``palindromos.jff``, ``0-1.jff`` y ``suma-binaria.jff``: las tres máquinas.
* ``codificaciones.txt``: las 18 codificaciones, una por línea
  (máquina, entrada, ⟨M, w⟩ y resultado esperado).
* Si se indica dónde está JFLAP: ``mtu.jflap.txt`` con el resultado de la MTU
  en JFLAP para cada codificación, y ``<máquina>.jflap.txt`` con el de cada
  máquina corrida directamente sobre su entrada.

Uso:
    python herramientas/casos_practica9.py                       # sólo exporta
    python herramientas/casos_practica9.py ruta/a/JFLAP7.1.jar   # exporta y corre JFLAP
"""

import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
sys.path.insert(0, str(RAIZ / "herramientas"))

from casos_practica6 import nombre_archivo  # noqa: E402
from core.ejemplos_mtu import CASOS, MAQUINAS  # noqa: E402
from core.mtu import construir_mtu  # noqa: E402
from core.universal import codificar  # noqa: E402
from formatos.multicinta_fmt import escribir_jff_multicinta  # noqa: E402
from formatos.turing_fmt import escribir_jff_turing  # noqa: E402

CARPETA = RAIZ / "automatas" / "practica9"
JAVA = RAIZ / "herramientas" / "jflap"


def escribir(ruta: Path, texto: str) -> None:
    ruta.write_text(texto, encoding="utf-8")
    print(ruta.relative_to(RAIZ))


def main() -> None:
    jar = sys.argv[1] if len(sys.argv) > 1 else None
    CARPETA.mkdir(parents=True, exist_ok=True)
    escribir(CARPETA / "mtu.jff", escribir_jff_multicinta(construir_mtu()))
    lineas = ["# máquina\tentrada\t⟨M, w⟩\tesperado"]
    for titulo, fabrica in MAQUINAS.items():
        m = fabrica()
        base = CARPETA / nombre_archivo(titulo)
        escribir(base.with_suffix(".jff"), escribir_jff_turing(m))
        casos = [c for c in CASOS if c.maquina == titulo]
        lista = base.with_name(base.name + ".cadenas.txt")
        escribir(lista, "\n".join(c.entrada or "λ" for c in casos) + "\n")
        for c in casos:
            lineas.append(f"{titulo}\t{c.entrada or 'λ'}\t{codificar(m, c.entrada)}\t{c.esperado}")
        if jar:
            subprocess.run(["java", "-Djava.awt.headless=true", "-cp", jar, str(JAVA / "ResultadosTuringJFLAP.java"),
                            str(base.with_suffix(".jff")), str(lista), str(base.with_name(base.name + ".jflap.txt"))],
                           check=True)
    codificaciones = CARPETA / "codificaciones.txt"
    escribir(codificaciones, "\n".join(lineas) + "\n")
    if jar:
        subprocess.run(["java", "-Xss64m", "-Djava.awt.headless=true", "-cp", jar,
                        str(JAVA / "ResultadosMTUJFLAP.java"), str(CARPETA / "mtu.jff"), str(codificaciones),
                        str(CARPETA / "mtu.jflap.txt")], check=True)


if __name__ == "__main__":
    main()
