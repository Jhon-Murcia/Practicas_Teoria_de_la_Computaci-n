"""Máquina de Turing universal (Práctica 8, puntaje adicional).

**Codificación** (Hopcroft, Motwani y Ullman, 2007, sec. 9.1.2, extendida para
alfabetos y estados de aceptación cualesquiera):

* Los estados se numeran q1, q2, …; q1 es el inicial.
* Los símbolos de cinta se numeran X1, X2, …; X1 es el blanco.
* Las direcciones son D1 = L y D2 = R.
* La transición δ(qi, Xj) = (qk, Xl, Dm) se codifica ``0^i 1 0^j 1 0^k 1 0^l 1 0^m``.
* El código de la máquina son sus transiciones separadas por ``11``.
* La cadena completa que recibe la universal es

      código de M  111  estados de aceptación  111  entrada

  donde los estados de aceptación son ``0^i`` separados por ``1`` y la entrada
  son sus símbolos ``0^j`` separados por ``1`` (vacía si la entrada es λ).

Como cada bloque de ceros tiene al menos un cero, ``111`` sólo aparece como
separador y la cadena se puede leer sin ambigüedad.

**La universal** recibe sólo esa cadena de ceros y unos. Trabaja como la
máquina de tres cintas del libro:

1. Cinta 1: el código de M (no cambia).
2. Cinta 2: la cinta de M codificada, un bloque ``0^j`` por celda.
3. Cinta 3: el estado actual de M, como ``0^i``.

En cada paso busca en la cinta 1 la transición que empieza con
``0^i 1 0^j 1`` (estado de la cinta 3 y símbolo bajo la cabeza de la cinta 2),
escribe ``0^l`` en la cinta 2, mueve la cabeza según ``0^m`` y cambia la cinta 3
por ``0^k``. Si no encuentra la transición, M se detiene, y la universal
acepta si ``0^i`` está en la lista de aceptación.

La universal está implementada como un programa que hace exactamente esos
pasos sobre las tres cintas de ceros y unos, no como una tabla de transiciones
de una máquina de Turing concreta.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from core.turing import ACEPTA, DERECHA, INCONCLUSO, IZQUIERDA, LIMITE_PASOS, RECHAZA, MaquinaTuring, TransicionMT

SEPARADOR = "111"


class ErrorCodigo(ValueError):
    """La cadena no es un código válido; ``posicion`` es el índice (desde 0) donde está el problema."""

    def __init__(self, mensaje: str, posicion: Optional[int] = None):
        super().__init__(mensaje)
        self.posicion = posicion


@dataclass
class Numeracion:
    estados: list[str]          # estados[i - 1] es qi
    simbolos: list[str]         # simbolos[j - 1] es Xj

    def tabla(self) -> list[tuple[str, str]]:
        return ([(f"q{i}", q) for i, q in enumerate(self.estados, start=1)]
                + [(f"X{j}", s) for j, s in enumerate(self.simbolos, start=1)]
                + [("D1", "L"), ("D2", "R")])


def numerar(m: MaquinaTuring) -> Numeracion:
    estados = [m.inicial] + [q for q in m.estados if q != m.inicial]
    simbolos = [m.blanco] + [s for s in m.alfabeto_cinta if s != m.blanco]
    return Numeracion(estados, simbolos)


def _ceros(n: int) -> str:
    return "0" * n


def codigo_transicion(t: TransicionMT, n: Numeracion) -> str:
    i, j = n.estados.index(t.origen) + 1, n.simbolos.index(t.lee) + 1
    k, l = n.estados.index(t.destino) + 1, n.simbolos.index(t.escribe) + 1
    d = 1 if t.mueve == IZQUIERDA else 2
    return "1".join(_ceros(x) for x in (i, j, k, l, d))


def codificar_maquina(m: MaquinaTuring) -> tuple[str, Numeracion]:
    m.validar()
    n = numerar(m)
    codigo = "11".join(codigo_transicion(t, n) for t in m.transiciones.values())
    aceptacion = "1".join(_ceros(n.estados.index(q) + 1) for q in n.estados if q in m.aceptacion)
    return codigo + SEPARADOR + aceptacion, n


def codificar_entrada(cadena: str, n: Numeracion) -> str:
    return "1".join(_ceros(n.simbolos.index(s) + 1) for s in cadena)


def codificar(m: MaquinaTuring, cadena: str) -> str:
    """La cadena completa que recibe la universal: código de M, aceptación y entrada."""
    maquina, n = codificar_maquina(m)
    fuera = sorted(set(cadena) - set(m.alfabeto_entrada))
    if fuera:
        raise ErrorCodigo(f"Los símbolos {', '.join(fuera)} no están en Σ.")
    return maquina + SEPARADOR + codificar_entrada(cadena, n)


def normalizar_codigo(codigo: str) -> str:
    """El código sin espacios ni saltos de línea; las posiciones de los errores se cuentan sobre él."""
    return "".join(codigo.split())


def _bloques(texto: str, inicio: int, que: str) -> list[int]:
    """Lee bloques de ceros separados por un 1; ``inicio`` es la posición de ``texto`` en el código."""
    if texto == "":
        return []
    numeros, pos = [], inicio
    for k, parte in enumerate(texto.split("1"), start=1):
        if parte == "":
            raise ErrorCodigo(f"Posición {pos + 1}: {que} tiene un 1 de más (el bloque {k} está vacío).", pos)
        numeros.append(len(parte))
        pos += len(parte) + 1
    return numeros


def leer_codigo(codigo: str) -> tuple[list[tuple[int, int, int, int, int]], list[int], list[int]]:
    """Separa ⟨M, w⟩ en transiciones, estados de aceptación y entrada (todo como números).

    Si el código está mal formado lanza :class:`ErrorCodigo` con la posición (contando desde 1)
    del primer símbolo donde está el problema.
    """
    codigo = normalizar_codigo(codigo)
    for i, c in enumerate(codigo):
        if c not in "01":
            raise ErrorCodigo(f"Posición {i + 1}: «{c}» no es 0 ni 1; el código sólo puede tener ceros y unos.", i)
    marcas = []
    pos = codigo.find(SEPARADOR)
    while pos != -1 and len(marcas) < 3:
        marcas.append(pos)
        pos = codigo.find(SEPARADOR, pos + len(SEPARADOR))
    if len(marcas) != 2:
        donde = marcas[2] if len(marcas) > 2 else len(codigo)
        raise ErrorCodigo(f"Posición {donde + 1}: el código debe tener tres partes separadas por 111 (máquina, "
                          f"estados de aceptación y entrada) y tiene "
                          f"{len(marcas) + 1 if len(marcas) < 3 else 'más de 3'} parte(s).", donde)
    inicio_acept, inicio_entrada = marcas[0] + 3, marcas[1] + 3
    maquina, aceptacion, entrada = codigo[:marcas[0]], codigo[inicio_acept:marcas[1]], codigo[inicio_entrada:]
    transiciones: list[tuple[int, int, int, int, int]] = []
    vistas: dict[tuple[int, int], int] = {}
    pos = 0
    for n, t in enumerate(maquina.split("11") if maquina else [], start=1):
        numeros = _bloques(t, pos, f"la transición {n}")
        if len(numeros) != 5:
            raise ErrorCodigo(f"Posición {pos + 1}: la transición {n} tiene {len(numeros)} bloques de ceros y debe "
                              "tener 5 (0^i 1 0^j 1 0^k 1 0^l 1 0^m).", pos)
        if numeros[4] not in (1, 2):
            p = pos + len(t) - numeros[4]
            raise ErrorCodigo(f"Posición {p + 1}: el movimiento de la transición {n} es 0^{numeros[4]}; sólo existen "
                              "0 (L) y 00 (R).", p)
        clave = (numeros[0], numeros[1])
        if clave in vistas:
            raise ErrorCodigo(f"Posición {pos + 1}: la transición {n} es para q{clave[0]} con X{clave[1]}, igual que "
                              f"la transición {vistas[clave]}: la máquina no es determinista.", pos)
        vistas[clave] = n
        transiciones.append(tuple(numeros))
        pos += len(t) + 2
    return (transiciones, _bloques(aceptacion, inicio_acept, "la lista de estados de aceptación"),
            _bloques(entrada, inicio_entrada, "la entrada"))


def decodificar(codigo: str) -> tuple[MaquinaTuring, str]:
    """La máquina y la entrada que describe un código (estados q1…, símbolos X1… con X1 = blanco)."""
    transiciones, aceptacion, entrada = leer_codigo(codigo)
    estados = max([1] + [x for i, _, k, _, _ in transiciones for x in (i, k)] + aceptacion)
    simbolos = max([1] + [x for _, j, _, l, _ in transiciones for x in (j, l)] + entrada)
    nombre_s = {j: ("B" if j == 1 else f"{chr(ord('a') + j - 2)}") for j in range(1, simbolos + 1)}
    m = MaquinaTuring(nombre="Máquina decodificada", blanco="B", inicial="q1",
                      estados=[f"q{i}" for i in range(1, estados + 1)],
                      alfabeto_cinta=[nombre_s[j] for j in range(1, simbolos + 1)],
                      aceptacion={f"q{i}" for i in aceptacion})
    m.alfabeto_entrada = [s for s in m.alfabeto_cinta if s != "B"]
    for i, j, k, l, d in transiciones:
        m.agregar(TransicionMT(f"q{i}", nombre_s[j], f"q{k}", nombre_s[l], IZQUIERDA if d == 1 else DERECHA))
    return m, "".join(nombre_s[j] for j in entrada)


# ---------------------------------------------------------------------------
# Ejecución
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class PasoUniversal:
    numero: int
    cinta2: tuple[int, ...]       # la cinta de M: el número j de cada celda
    cabeza: int
    estado: int                   # i de la cinta 3
    transicion: Optional[str]     # el código de la transición que se usó para llegar aquí
    posicion: Optional[int]       # dónde se encontró esa transición en la cinta 1

    def cinta2_texto(self) -> str:
        return "1".join(_ceros(j) for j in self.cinta2)

    def cinta3_texto(self) -> str:
        return _ceros(self.estado)


@dataclass
class ResultadoUniversal:
    codigo: str
    resultado: str
    pasos: list[PasoUniversal]
    limite: int

    @property
    def numero_pasos(self) -> int:
        return len(self.pasos) - 1


def ejecutar(codigo: str, limite: int = LIMITE_PASOS) -> ResultadoUniversal:
    """La universal: sólo recibe la cadena de ceros y unos."""
    codigo = normalizar_codigo(codigo)
    _, aceptacion, entrada = leer_codigo(codigo)      # valida el formato antes de empezar
    maquina = codigo[:codigo.find(SEPARADOR)]
    finales = set(aceptacion)
    cinta = list(entrada) or [1]                      # 1 es el blanco (X1)
    cabeza, estado = 0, 1
    pasos = [PasoUniversal(0, tuple(cinta), cabeza, estado, None, None)]
    cinta1 = "11" + maquina + "11"                    # bordes para buscar «11 0^i 1 0^j 1»
    while True:
        prefijo = "11" + _ceros(estado) + "1" + _ceros(cinta[cabeza]) + "1"
        pos = cinta1.find(prefijo)
        if pos == -1:                                 # no hay transición: M se detiene
            return ResultadoUniversal(codigo, ACEPTA if estado in finales else RECHAZA, pasos, limite)
        if len(pasos) - 1 >= limite:
            return ResultadoUniversal(codigo, INCONCLUSO, pasos, limite)
        fin = cinta1.find("11", pos + len(prefijo))
        codigo_t = cinta1[pos + 2:fin]
        _, _, k, l, d = (len(b) for b in codigo_t.split("1"))
        cinta[cabeza] = l
        estado = k
        if d == 2:
            cabeza += 1
            if cabeza == len(cinta):
                cinta.append(1)
        elif cabeza == 0:
            cinta.insert(0, 1)
        else:
            cabeza -= 1
        pasos.append(PasoUniversal(len(pasos), tuple(cinta), cabeza, estado, codigo_t, pos))


def cinta_decodificada(paso: PasoUniversal, n: Numeracion) -> str:
    """La cinta 2 traducida a los símbolos de M, sin blancos en los extremos."""
    return "".join(n.simbolos[j - 1] for j in paso.cinta2).strip(n.simbolos[0])
