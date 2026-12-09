"""Gramáticas de ejemplo (Práctica 7).

La primera es la del ejemplo de clase, S → aSb | λ, junto con un autómata de pila
hecho a mano para el mismo lenguaje: con la gramática y el autómata que sale de
convertirla son los tres modelos que deben aceptar λ, ab y aabb y rechazar abab
y aabbab.
"""

from __future__ import annotations

from core.gramatica import Gramatica, leer_gramatica
from core.pila import FINAL, AutomataPila, leer_transicion


def _g(nombre: str, texto: str, descripcion: str) -> Gramatica:
    g = leer_gramatica(texto, nombre)
    g.descripcion = descripcion
    return g


def clase() -> Gramatica:
    return _g("aⁿbⁿ, n ≥ 0 (ejemplo de clase)", "S -> aSb | λ",
              "El ejemplo de clase: cada a se empareja con una b.")


def parentesis() -> Gramatica:
    return _g("Paréntesis balanceados", "S -> (S)S | λ",
              "Un paréntesis que abre, lo de adentro, el que cierra y lo que sigue.")


def palindromos() -> Gramatica:
    return _g("Palíndromos sobre {a, b}", "S -> aSa | bSb | a | b | λ",
              "Se agregan letras iguales a los dos lados; el centro es una letra o λ.")


def igual_ab() -> Gramatica:
    return _g("Igual número de a y b", "S -> aSbS | bSaS | λ",
              "Ambigua: una misma cadena puede tener varios árboles de derivación.")


def expresiones() -> Gramatica:
    return _g("Expresiones aritméticas", "S -> S+T | T\nT -> T*F | F\nF -> (S) | i",
              "Recursiva por la izquierda: el autómata obtenido puede expandir S sin fin con transiciones λ, "
              "y algunas cadenas quedan inconclusas en la simulación.")


EJEMPLOS = {
    "Ejemplo de clase (aⁿbⁿ)": clase,
    "Paréntesis balanceados": parentesis,
    "Palíndromos": palindromos,
    "Igual número de a y b": igual_ab,
    "Expresiones aritméticas": expresiones,
}


def todos() -> list[Gramatica]:
    return [f() for f in EJEMPLOS.values()]


def ap_clase() -> AutomataPila:
    """Autómata de pila hecho a mano para aⁿbⁿ con n ≥ 0 (el modelo de partida del ejemplo de clase)."""
    a = AutomataPila(estados=["q0", "q1", "q2"], inicial="q0", aceptacion={"q2"}, simbolo_inicial="Z",
                     criterio=FINAL, nombre="aⁿbⁿ, n ≥ 0 (ejemplo de clase)",
                     descripcion="Apila una A por cada a y desapila una por cada b; acepta λ pasando directo a q2.")
    for linea in ("q0, a, Z / AZ -> q0", "q0, a, A / AA -> q0", "q0, b, A / λ -> q1", "q1, b, A / λ -> q1",
                  "q0, λ, Z / Z -> q2", "q1, λ, Z / Z -> q2"):
        t = leer_transicion(linea)
        a.agregar(t.origen, t.lee, t.saca, t.mete, t.destino)
    a.validar()
    return a
