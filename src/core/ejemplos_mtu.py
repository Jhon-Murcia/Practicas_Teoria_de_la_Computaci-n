"""Las tres máquinas que se ejecutan en la máquina universal y sus 18 casos (Práctica 9).

Son de tipos distintos y se detienen con toda entrada, así que cada simulación
tiene un resultado concluyente:

* **Palíndromos** sobre {a, b}: reconoce un formato.
* **0*1***: reconoce un lenguaje regular sencillo.
* **Suma binaria** x+y: hace una operación aritmética. Acepta las entradas bien
  formadas (dos números binarios separados por +) y deja la suma en la cinta;
  rechaza las mal formadas.

Cada máquina tiene seis entradas: tres que acepta y tres que no.
"""

from __future__ import annotations

from dataclasses import dataclass

from core import ejemplos_turing
from core.turing import ACEPTA, RECHAZA, MaquinaTuring, desde_texto


def cero_uno() -> MaquinaTuring:
    m = desde_texto(
        "q0 q1 q2", "0 1", "0 1 B", "B", "q0", "q2",
        """
        q0, 0 > q0, 0, R
        q0, 1 > q1, 1, R
        q0, B > q2, B, R
        q1, 1 > q1, 1, R
        q1, B > q2, B, R
        """.strip(), "0*1*")
    m.descripcion = ("Lee ceros en q0 y unos en q1; si después de un 1 aparece un 0 se detiene en q1 sin aceptar. "
                     "Acepta al llegar al blanco.")
    return m


def suma_binaria() -> MaquinaTuring:
    m = desde_texto(
        "v0 v1 v2 v3 d0 i0 i1 g0 e0 e1 e2 f", "0 1 +", "0 1 + B", "B", "v0", "f",
        """
        v0, 0 > v1, 0, R
        v0, 1 > v1, 1, R
        v1, 0 > v1, 0, R
        v1, 1 > v1, 1, R
        v1, + > v2, +, R
        v2, 0 > v3, 0, R
        v2, 1 > v3, 1, R
        v3, 0 > v3, 0, R
        v3, 1 > v3, 1, R
        v3, B > d0, B, L
        d0, 0 > d0, 1, L
        d0, 1 > i0, 0, L
        d0, + > e0, B, R
        i0, 0 > i0, 0, L
        i0, 1 > i0, 1, L
        i0, + > i1, +, L
        i1, 1 > i1, 0, L
        i1, 0 > g0, 1, R
        i1, B > g0, 1, R
        g0, 0 > g0, 0, R
        g0, 1 > g0, 1, R
        g0, + > g0, +, R
        g0, B > d0, B, L
        e0, 0 > e0, B, R
        e0, 1 > e0, B, R
        e0, B > e1, B, L
        e1, B > e1, B, L
        e1, 0 > e2, 0, L
        e1, 1 > e2, 1, L
        e2, 0 > e2, 0, L
        e2, 1 > e2, 1, L
        e2, B > f, B, R
        """.strip(), "Suma binaria x+y")
    m.descripcion = ("Primero revisa el formato x+y con x, y ∈ {0,1}⁺ (estados v). Después, mientras y no sea 0, "
                     "le resta 1 (d0) y le suma 1 a x (i0, i1). Cuando y es 0 borra +y y deja x + y en la cinta.")
    return m


def palindromos() -> MaquinaTuring:
    return ejemplos_turing.palindromos()


MAQUINAS = {"Palíndromos": palindromos, "0*1*": cero_uno, "Suma binaria": suma_binaria}


@dataclass(frozen=True)
class Caso:
    maquina: str
    entrada: str
    esperado: str          # acepta o rechaza
    cinta_esperada: str = ""   # sólo para la suma: el resultado en binario


CASOS = [
    Caso("Palíndromos", "abba", ACEPTA), Caso("Palíndromos", "aba", ACEPTA), Caso("Palíndromos", "b", ACEPTA),
    Caso("Palíndromos", "ab", RECHAZA), Caso("Palíndromos", "abb", RECHAZA), Caso("Palíndromos", "baa", RECHAZA),
    Caso("0*1*", "0011", ACEPTA), Caso("0*1*", "000", ACEPTA), Caso("0*1*", "", ACEPTA),
    Caso("0*1*", "10", RECHAZA), Caso("0*1*", "0101", RECHAZA), Caso("0*1*", "110", RECHAZA),
    Caso("Suma binaria", "1+1", ACEPTA, "10"), Caso("Suma binaria", "10+11", ACEPTA, "101"),
    Caso("Suma binaria", "0+0", ACEPTA, "0"),
    Caso("Suma binaria", "11+", RECHAZA), Caso("Suma binaria", "+10", RECHAZA),
    Caso("Suma binaria", "1+0+1", RECHAZA),
]
