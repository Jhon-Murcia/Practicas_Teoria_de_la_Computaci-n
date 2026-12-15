"""Máquinas de Turing de ejemplo (Práctica 8).

Dos reconocen lenguajes (aⁿbⁿcⁿ y palíndromos), dos calculan funciones (suma
unaria e incremento binario; las dos hacen crecer la cinta por la izquierda) y
una nunca se detiene, para mostrar el resultado inconcluso.
"""

from __future__ import annotations

from core.turing import MaquinaTuring, desde_texto


def _m(nombre: str, estados: str, entrada: str, cinta: str, inicial: str, aceptacion: str, transiciones: str,
       descripcion: str) -> MaquinaTuring:
    m = desde_texto(estados, entrada, cinta, "B", inicial, aceptacion, transiciones.strip(), nombre)
    m.descripcion = descripcion
    return m


def anbncn() -> MaquinaTuring:
    return _m(
        "aⁿbⁿcⁿ, n ≥ 0", "q0 q1 q2 q3 q4 q5", "a b c", "a b c X Y Z B", "q0", "q5",
        """
        q0, a > q1, X, R
        q0, Y > q4, Y, R
        q0, B > q5, B, R
        q1, a > q1, a, R
        q1, Y > q1, Y, R
        q1, b > q2, Y, R
        q2, b > q2, b, R
        q2, Z > q2, Z, R
        q2, c > q3, Z, L
        q3, a > q3, a, L
        q3, b > q3, b, L
        q3, Y > q3, Y, L
        q3, Z > q3, Z, L
        q3, X > q0, X, R
        q4, Y > q4, Y, R
        q4, Z > q4, Z, R
        q4, B > q5, B, R
        """,
        "Marca una a con X, la primera b libre con Y y la primera c libre con Z, y vuelve al inicio. Cuando "
        "no quedan a, revisa que sólo haya Y y Z. Se detiene con toda entrada: el lenguaje es recursivo.")


def palindromos() -> MaquinaTuring:
    return _m(
        "Palíndromos sobre {a, b}", "q0 q1 q2 q3 q4 q5 qf", "a b", "a b B", "q0", "qf",
        """
        q0, a > q1, B, R
        q0, b > q3, B, R
        q0, B > qf, B, R
        q1, a > q1, a, R
        q1, b > q1, b, R
        q1, B > q2, B, L
        q2, a > q5, B, L
        q2, B > qf, B, R
        q3, a > q3, a, R
        q3, b > q3, b, R
        q3, B > q4, B, L
        q4, b > q5, B, L
        q4, B > qf, B, R
        q5, a > q5, a, L
        q5, b > q5, b, L
        q5, B > q0, B, R
        """,
        "Borra el primer símbolo, va al final y comprueba que el último sea igual; lo borra y regresa. "
        "Se detiene con toda entrada.")


def suma_unaria() -> MaquinaTuring:
    return _m(
        "Suma unaria 1ᵐ+1ⁿ → 1ᵐ⁺ⁿ", "q0 q1 q2 q3 qf", "1 +", "1 + B", "q0", "qf",
        """
        q0, 1 > q0, 1, R
        q0, + > q1, 1, R
        q1, 1 > q1, 1, R
        q1, B > q2, B, L
        q2, 1 > q3, B, L
        q3, 1 > q3, 1, L
        q3, B > qf, B, R
        """,
        "Calcula una función: cambia el + por un 1 y borra el último 1. Al regresar al inicio sale del "
        "extremo izquierdo de la entrada, así que la cinta crece por la izquierda.")


def incremento_binario() -> MaquinaTuring:
    return _m(
        "Incremento binario n → n + 1", "q0 q1 q2 qf", "0 1", "0 1 B", "q0", "qf",
        """
        q0, 0 > q0, 0, R
        q0, 1 > q0, 1, R
        q0, B > q1, B, L
        q1, 1 > q1, 0, L
        q1, 0 > q2, 1, L
        q1, B > q2, 1, L
        q2, 0 > q2, 0, L
        q2, 1 > q2, 1, L
        q2, B > qf, B, R
        """,
        "Calcula una función: suma 1 al número binario. Con 111 el acarreo llega a la izquierda y escribe un "
        "1 en una celda nueva: la cinta crece por la izquierda.")


def nunca_se_detiene() -> MaquinaTuring:
    return _m(
        "Nunca se detiene", "q0 q1", "a b", "a b B", "q0", "q1",
        """
        q0, a > q0, a, R
        q0, b > q0, b, R
        q0, B > q0, B, R
        """,
        "Avanza a la derecha para siempre: con cualquier entrada el resultado es inconcluso, no rechazo. La "
        "cinta crece por la derecha en cada paso.")


EJEMPLOS = {
    "aⁿbⁿcⁿ": anbncn,
    "Palíndromos": palindromos,
    "Suma unaria": suma_unaria,
    "Incremento binario": incremento_binario,
    "Nunca se detiene": nunca_se_detiene,
}


def todos() -> list[MaquinaTuring]:
    return [f() for f in EJEMPLOS.values()]
