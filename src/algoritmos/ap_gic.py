"""De un autómata de pila a una gramática independiente del contexto (Práctica 7).

Construcción de las triplas (Hopcroft, Motwani y Ullman, 2007, sec. 6.3.2). La
variable ``[p,X,q]`` genera exactamente las cadenas que llevan al autómata del
estado p al estado q y, en el camino, retiran X de la pila (sin tocar lo que
había debajo).

La construcción supone dos cosas, así que antes se **normaliza** el autómata
sin cambiar su lenguaje:

1. **Criterio de aceptación.** Las triplas describen la aceptación por **pila
   vacía**. Si el autómata acepta por estado final, se convierte:

   * un fondo nuevo X0 y un estado inicial nuevo que pone Z0 sobre X0
     (``λ, X0 / Z0X0``). Así el autómata original nunca vacía la pila por
     accidente: X0 sólo sale en el paso siguiente;
   * desde cada estado final, una transición λ a un estado de vaciado, que
     desapila todo (incluido X0) con transiciones λ.

   Entonces la pila queda vacía exactamente cuando el original llegaba a un
   estado final tras leer toda la cadena.

2. **Cada transición retira exactamente un símbolo.**

   * ``saca = λ`` (se aplica con cualquier tope) se reemplaza por una
     transición por cada símbolo Y de la pila: saca Y y vuelve a meterlo debajo
     de lo que se apilaba.
   * Si ``saca`` tiene varios símbolos, se retira uno por uno con estados
     intermedios y transiciones λ.

Con el autómata normalizado, cada transición ``p, a, X / Y1…Yk -> q`` aporta,
para toda elección de estados r1…rk, la producción

    [p,X,rk] → a [q,Y1,r1] [r1,Y2,r2] … [r(k-1),Yk,rk]

y si k = 0, ``[p,X,q] → a``. El símbolo inicial es S, con S → [q0,Z0,r] para
cada estado r. Al final se quitan los símbolos inútiles.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field

from core.gramatica import Gramatica, Produccion
from core.pila import FINAL, VACIA, AutomataPila, TransicionPila

MAX_PRODUCCIONES = 50000


@dataclass
class ConversionInversa:
    gramatica: Gramatica                      # ya simplificada
    normalizado: AutomataPila
    notas: list[str]
    aportes: list[tuple[int, TransicionPila, list[Produccion]]] = field(default_factory=list)
    total_producciones: int = 0               # antes de simplificar


def _libre(usados: set[str], candidatos: str) -> str:
    return next(c for c in candidatos if c not in usados)


def _nombre_libre(base: str, estados: list[str]) -> str:
    nombre, k = base, 1
    while nombre in estados:
        nombre, k = f"{base}{k}", k + 1
    return nombre


def normalizar(a: AutomataPila) -> tuple[AutomataPila, list[str]]:
    """Autómata equivalente que acepta por pila vacía y cuyas transiciones retiran un solo símbolo."""
    a.validar()
    b = AutomataPila(list(a.estados), a.inicial, set(a.aceptacion), [], a.simbolo_inicial, VACIA,
                     f"{a.nombre} (normalizado)")
    notas: list[str] = []
    transiciones = list(a.transiciones)
    if a.criterio == FINAL:
        x0 = _libre(set(a.alfabeto_pila) | set(a.alfabeto), "#$@%&XYW")
        inicio = _nombre_libre("i0", b.estados)
        vaciar = _nombre_libre("v", b.estados + [inicio])
        b.estados = [inicio] + b.estados + [vaciar]
        b.inicial, b.simbolo_inicial = inicio, x0
        gamma = list(a.alfabeto_pila) + [x0]
        nuevas = [TransicionPila(inicio, "", x0, a.simbolo_inicial + x0, a.inicial)]
        for f in [q for q in a.estados if q in a.aceptacion]:
            nuevas += [TransicionPila(f, "", y, "", vaciar) for y in gamma]
        nuevas += [TransicionPila(vaciar, "", y, "", vaciar) for y in gamma]
        transiciones = nuevas[:1] + transiciones + nuevas[1:]
        notas.append(f"El autómata acepta por estado final y la construcción usa pila vacía. Se agregó un fondo "
                     f"nuevo {x0} y el estado {inicio}, que pone {a.simbolo_inicial} sobre {x0}; desde cada estado "
                     f"final se pasa con λ al estado {vaciar}, que vacía la pila. La pila sólo queda vacía si el "
                     "autómata original llegó a un estado final.")
    else:
        notas.append("El autómata ya acepta por pila vacía, que es el criterio de la construcción.")
    gamma = sorted({b.simbolo_inicial} | {s for t in transiciones for s in t.saca + t.mete})
    hubo_lambda = hubo_varios = False
    for t in transiciones:
        if t.saca == "":
            hubo_lambda = True
            for y in gamma:
                b.agregar(t.origen, t.lee, y, t.mete + y, t.destino)
        elif len(t.saca) > 1:
            hubo_varios = True
            actual = t.origen
            for i, y in enumerate(t.saca):
                ultimo = i == len(t.saca) - 1
                siguiente = t.destino if ultimo else _nombre_libre(f"{t.origen}_{i + 1}", b.estados)
                b.agregar(actual, t.lee if i == 0 else "", y, t.mete if ultimo else "", siguiente)
                actual = siguiente
        else:
            b.agregar(t.origen, t.lee, t.saca, t.mete, t.destino)
    if hubo_lambda:
        notas.append("Las transiciones que no retiraban nada (saca = λ) se cambiaron por una por cada símbolo de la "
                     "pila, que lo retira y lo vuelve a meter debajo.")
    if hubo_varios:
        notas.append("Las transiciones que retiraban varios símbolos se dividieron en pasos λ con estados intermedios.")
    b.validar()
    return b, notas


def tripla(p: str, x: str, q: str) -> str:
    return f"[{p},{x},{q}]"


def ap_a_gic(a: AutomataPila) -> ConversionInversa:
    b, notas = normalizar(a)
    g = Gramatica(inicial="S", nombre=f"Gramática de {a.nombre}")
    g.variables.append("S")
    for r in b.estados:
        g.agregar("S", (tripla(b.inicial, b.simbolo_inicial, r),))
    aportes = []
    total = len(b.estados)
    for n, t in enumerate(b.transiciones, start=1):
        propias = []
        k = len(t.mete)
        for rs in itertools.product(b.estados, repeat=k):
            if k == 0:
                izq, der = tripla(t.origen, t.saca, t.destino), (t.lee,) if t.lee else ()
            else:
                cadena = [t.destino, *rs]
                der = ((t.lee,) if t.lee else ()) + tuple(tripla(cadena[i], t.mete[i], cadena[i + 1]) for i in range(k))
                izq = tripla(t.origen, t.saca, rs[-1])
            p = Produccion(izq, der)
            propias.append(p)
            g.agregar(izq, der)
            total += 1
            if total > MAX_PRODUCCIONES:
                raise ValueError("La gramática tendría demasiadas producciones; pruebe con un autómata más pequeño.")
        aportes.append((n, t, propias))
    simple = g.simplificada()
    simple.descripcion = (f"Obtenida por la construcción de las triplas: {total} producciones; tras quitar los "
                          f"símbolos inútiles quedan {len(simple.producciones)}.")
    return ConversionInversa(simple, b, notas, aportes, total)
