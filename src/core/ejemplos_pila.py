"""Autómatas de pila de ejemplo (Práctica 6).

Cubren los casos que pide la práctica: un autómata determinista, uno no
determinista que necesita varios recorridos, transiciones λ que no consumen
entrada, transiciones que no retiran nada del tope y los dos criterios de
aceptación (estado final y pila vacía).
"""

from __future__ import annotations

from core.pila import FINAL, VACIA, AutomataPila, leer_transicion


def _construir(nombre: str, estados: str, inicial: str, finales: str, simbolo_inicial: str, criterio: str,
               transiciones: str, descripcion: str) -> AutomataPila:
    a = AutomataPila(estados=estados.split(), inicial=inicial, aceptacion=set(finales.split()),
                     simbolo_inicial=simbolo_inicial, criterio=criterio, nombre=nombre, descripcion=descripcion)
    for linea in transiciones.strip().splitlines():
        t = leer_transicion(linea)
        a.agregar(t.origen, t.lee, t.saca, t.mete, t.destino)
    a.validar()
    return a


def anbn() -> AutomataPila:
    return _construir(
        "aⁿbⁿ, n ≥ 1", "q0 q1 q2", "q0", "q2", "X", FINAL,
        """
        q0, a, X / YX -> q0
        q0, a, Y / YY -> q0
        q0, b, Y / λ -> q1
        q1, b, Y / λ -> q1
        q1, λ, X / X -> q2
        """,
        "El ejemplo del Anexo 1: X marca el fondo y cada Y es una a que espera su b.")


def wcwr() -> AutomataPila:
    return _construir(
        "w c wᴿ (marca central)", "q0 q1 q2", "q0", "q2", "Z", FINAL,
        """
        q0, a, λ / A -> q0
        q0, b, λ / B -> q0
        q0, c, λ / λ -> q1
        q1, a, A / λ -> q1
        q1, b, B / λ -> q1
        q1, λ, Z / Z -> q2
        """,
        "Determinista: apila la primera mitad, la c marca el centro y después compara con el tope.")


def wwr() -> AutomataPila:
    return _construir(
        "w wᴿ (palíndromos pares)", "q0 q1 q2", "q0", "q2", "Z", FINAL,
        """
        q0, a, λ / A -> q0
        q0, b, λ / B -> q0
        q0, λ, λ / λ -> q1
        q1, a, A / λ -> q1
        q1, b, B / λ -> q1
        q1, λ, Z / Z -> q2
        """,
        "No determinista: con la transición λ de q0 a q1 «adivina» dónde está la mitad de la cadena.")


def parentesis() -> AutomataPila:
    return _construir(
        "Paréntesis balanceados", "q", "q", "", "Z", VACIA,
        """
        q, (, Z / PZ -> q
        q, (, P / PP -> q
        q, ), P / λ -> q
        q, λ, Z / λ -> q
        """,
        "Acepta por pila vacía: cada P es un paréntesis abierto; al final se retira Z con una transición λ.")


def igual_ab() -> AutomataPila:
    return _construir(
        "Igual número de a que de b", "q0 q1", "q0", "q1", "Z", FINAL,
        """
        q0, a, Z / AZ -> q0
        q0, a, A / AA -> q0
        q0, a, B / λ -> q0
        q0, b, Z / BZ -> q0
        q0, b, B / BB -> q0
        q0, b, A / λ -> q0
        q0, λ, Z / Z -> q1
        """,
        "La pila guarda cuántas a o b sobran; cuando vuelve a quedar sólo Z, están empatadas.")


EJEMPLOS = {
    "aⁿbⁿ (Anexo 1)": anbn,
    "w c wᴿ": wcwr,
    "w wᴿ": wwr,
    "Paréntesis balanceados": parentesis,
    "Igual número de a y b": igual_ab,
}


def todos() -> list[AutomataPila]:
    return [f() for f in EJEMPLOS.values()]
