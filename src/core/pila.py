"""Autómatas de pila (Práctica 6): modelo, simulación y cuadros de la animación.

Un autómata de pila es M = (Q, Σ, Γ, δ, q0, Z0, F). Cada transición se escribe

    origen, lee, saca / mete -> destino

* ``lee`` es un símbolo de Σ o λ (no consume entrada).
* ``saca`` es la cadena que debe estar en el tope y se retira (λ: no se retira
  nada, la transición se aplica con cualquier tope).
* ``mete`` es la cadena que se coloca en su lugar; su **primer** símbolo queda
  en el tope. Es la convención de JFLAP: ``a, Z / AZ`` apila A sobre Z.

La pila se guarda como una cadena con el tope en la posición 0. En pantalla se
muestra al revés, con el fondo a la izquierda y el tope a la derecha.

Criterios de aceptación (los mismos dos de JFLAP):

* ``final``: se consumió toda la entrada y el estado es de aceptación.
* ``vacia``: se consumió toda la entrada y la pila quedó vacía.

La simulación sigue todos los recorridos a la vez con una búsqueda en anchura
sobre configuraciones (estado, entrada pendiente, pila). Las transiciones λ
pueden generar recorridos infinitos (por ejemplo, apilar sin leer), por lo que
se acotan el número de configuraciones y la altura de la pila; si se alcanza
el límite sin aceptar, el resultado lo indica.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional

from core.automata import Automata
from core.disposicion import asegurar_posiciones

LAMBDA = ""
SIMBOLO_LAMBDA = "λ"
FINAL, VACIA = "final", "vacia"
CRITERIOS = {FINAL: "Estado final", VACIA: "Pila vacía"}

MAX_CONFIGURACIONES = 20000


class ErrorPila(ValueError):
    """Definición inválida de un autómata de pila."""


def mostrar(s: str) -> str:
    return s if s else SIMBOLO_LAMBDA


def leer_cadena(texto: str) -> str:
    """``λ``, ``lambda``, ``ε`` o vacío representan la cadena vacía."""
    texto = texto.strip()
    return LAMBDA if texto in ("", SIMBOLO_LAMBDA, "lambda", "ε", "epsilon") else texto


@dataclass(frozen=True)
class TransicionPila:
    origen: str
    lee: str
    saca: str
    mete: str
    destino: str

    @property
    def etiqueta(self) -> str:
        return f"{mostrar(self.lee)}, {mostrar(self.saca)} / {mostrar(self.mete)}"

    def texto(self) -> str:
        return f"{self.origen}, {self.etiqueta} -> {self.destino}"

    def operacion(self) -> str:
        """Lo que hace sobre la pila, en palabras."""
        if self.saca == self.mete:
            return "no cambia la pila"
        if self.mete.endswith(self.saca) and self.saca:
            return f"apila {self.mete[:len(self.mete) - len(self.saca)]}"
        if not self.saca:
            return f"apila {self.mete}"
        if not self.mete:
            return f"desapila {self.saca}"
        return f"cambia {self.saca} por {self.mete}"


@dataclass
class AutomataPila:
    estados: list[str] = field(default_factory=list)
    inicial: Optional[str] = None
    aceptacion: set[str] = field(default_factory=set)
    transiciones: list[TransicionPila] = field(default_factory=list)
    simbolo_inicial: str = "Z"
    criterio: str = FINAL
    nombre: str = "Autómata de pila"
    descripcion: str = ""
    posiciones: dict[str, tuple[float, float]] = field(default_factory=dict)

    # ------------------------------------------------------------------
    @property
    def alfabeto(self) -> list[str]:
        """Σ: los símbolos que leen las transiciones."""
        return sorted({t.lee for t in self.transiciones if t.lee})

    @property
    def alfabeto_pila(self) -> list[str]:
        """Γ: el símbolo inicial y los que aparecen en saca o mete."""
        simbolos = {self.simbolo_inicial} if self.simbolo_inicial else set()
        for t in self.transiciones:
            simbolos |= set(t.saca) | set(t.mete)
        return sorted(simbolos)

    @property
    def tipo(self) -> str:
        return "APD" if self.es_determinista() else "AP no determinista"

    def es_determinista(self) -> bool:
        """Determinista si nunca hay dos transiciones aplicables a la vez."""
        for i, t in enumerate(self.transiciones):
            for u in self.transiciones[i + 1:]:
                if t.origen != u.origen:
                    continue
                lecturas = t.lee == u.lee or not t.lee or not u.lee
                topes = t.saca.startswith(u.saca) or u.saca.startswith(t.saca)
                if lecturas and topes:
                    return False
        return True

    def salientes(self, q: str) -> list[TransicionPila]:
        return [t for t in self.transiciones if t.origen == q]

    def copia(self, nombre: Optional[str] = None) -> "AutomataPila":
        c = AutomataPila(list(self.estados), self.inicial, set(self.aceptacion), list(self.transiciones),
                         self.simbolo_inicial, self.criterio, self.nombre, self.descripcion, dict(self.posiciones))
        if nombre is not None:
            c.nombre = nombre
        return c

    # ------------------------------------------------------------------
    def agregar_estado(self, q: str) -> None:
        if q not in self.estados:
            self.estados.append(q)

    def agregar(self, origen: str, lee: str, saca: str, mete: str, destino: str) -> TransicionPila:
        t = TransicionPila(origen, lee, saca, mete, destino)
        self.agregar_estado(origen)
        self.agregar_estado(destino)
        if t not in self.transiciones:
            self.transiciones.append(t)
        return t

    def validar(self) -> None:
        if not self.estados:
            raise ErrorPila("El autómata no tiene estados.")
        if self.inicial not in self.estados:
            raise ErrorPila("Falta el estado inicial o no está entre los estados.")
        faltan = sorted(self.aceptacion - set(self.estados))
        if faltan:
            raise ErrorPila(f"Los estados finales {', '.join(faltan)} no están entre los estados.")
        if len(self.simbolo_inicial) != 1:
            raise ErrorPila("El símbolo inicial de la pila debe ser un solo carácter.")
        if self.criterio not in CRITERIOS:
            raise ErrorPila(f"Criterio de aceptación desconocido: {self.criterio}.")
        for t in self.transiciones:
            if len(t.lee) > 1:
                raise ErrorPila(f"La transición {t.texto()} lee más de un símbolo.")
            if t.origen not in self.estados or t.destino not in self.estados:
                raise ErrorPila(f"La transición {t.texto()} usa un estado inexistente.")

    def definicion(self) -> str:
        """Las siete componentes, como en el libro."""
        return (f"Q = {{{', '.join(self.estados)}}}\n"
                f"Σ = {{{', '.join(self.alfabeto)}}}\n"
                f"Γ = {{{', '.join(self.alfabeto_pila)}}}\n"
                f"q0 = {self.inicial}\n"
                f"Z0 = {self.simbolo_inicial}\n"
                f"F = {{{', '.join(q for q in self.estados if q in self.aceptacion)}}}\n"
                f"Aceptación: {CRITERIOS[self.criterio].lower()}")


# ---------------------------------------------------------------------------
# Lectura de la definición escrita por el usuario
# ---------------------------------------------------------------------------

_TRANSICION = re.compile(r"^\s*([^,]+?)\s*,\s*([^,]*?)\s*,\s*([^/]*?)\s*/\s*(.*?)\s*->\s*(\S+)\s*$")


def leer_transicion(linea: str) -> TransicionPila:
    """Interpreta ``origen, lee, saca / mete -> destino``."""
    m = _TRANSICION.match(linea)
    if not m:
        raise ErrorPila(f"«{linea.strip()}» no tiene la forma «origen, lee, saca / mete -> destino».")
    origen, lee, saca, mete, destino = m.groups()
    lee, saca, mete = (leer_cadena(x).replace(" ", "") for x in (lee, saca, mete))
    if len(lee) > 1:
        raise ErrorPila(f"«{linea.strip()}»: se lee un solo símbolo por transición (o λ).")
    return TransicionPila(origen.strip(), lee, saca, mete, destino.strip())


def _lista(texto: str) -> list[str]:
    return [x for x in re.split(r"[,\s]+", texto.strip()) if x]


def desde_texto(estados: str, inicial: str, finales: str, simbolo_inicial: str, criterio: str,
                transiciones: str, nombre: str = "Autómata de pila") -> AutomataPila:
    """Construye el autómata a partir de los campos de la pantalla."""
    a = AutomataPila(nombre=nombre, criterio=criterio, simbolo_inicial=leer_cadena(simbolo_inicial))
    for q in _lista(estados):
        a.agregar_estado(q)
    a.inicial = inicial.strip() or (a.estados[0] if a.estados else None)
    a.aceptacion = set(_lista(finales))
    for n, linea in enumerate(transiciones.splitlines(), start=1):
        if not linea.strip() or linea.strip().startswith("#"):
            continue
        try:
            t = leer_transicion(linea)
        except ErrorPila as exc:
            raise ErrorPila(f"Línea {n}: {exc}") from None
        a.agregar(t.origen, t.lee, t.saca, t.mete, t.destino)
    a.validar()
    return a


def transiciones_texto(a: AutomataPila) -> str:
    return "\n".join(t.texto() for t in a.transiciones)


# ---------------------------------------------------------------------------
# Dibujo: el mismo lienzo y la misma disposición de la Práctica 5
# ---------------------------------------------------------------------------

def grafo(a: AutomataPila, numeros: Optional[dict[TransicionPila, int]] = None) -> Automata:
    """El diagrama del autómata de pila como grafo dirigido para el lienzo.

    Cada arista lleva como «símbolos» las etiquetas ``lee, saca / mete`` de sus
    transiciones; con ``numeros`` cada etiqueta empieza con el número de su
    transición (Práctica 7). El diccionario de posiciones es el mismo objeto, así
    que al arrastrar un estado en el lienzo se mueve también en el autómata de pila.
    """
    g = Automata(nombre=a.nombre)
    g.estados = list(a.estados)
    g.inicial = a.inicial
    g.aceptacion = set(a.aceptacion)
    for t in a.transiciones:
        etiqueta = f"{numeros[t]}) {t.etiqueta}" if numeros and t in numeros else t.etiqueta
        g.transiciones.setdefault((t.origen, etiqueta), set()).add(t.destino)
    # Se calculan las posiciones que falten (procedimiento por capas de la
    # Práctica 5) y se comparte el diccionario con el autómata de pila.
    g.posiciones = dict(a.posiciones)
    asegurar_posiciones(g)
    a.posiciones.update(g.posiciones)
    g.posiciones = a.posiciones
    return g


# ---------------------------------------------------------------------------
# Simulación
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Configuracion:
    """Configuración instantánea: estado, posición en la entrada y pila (tope en 0)."""
    id: int
    estado: str
    pos: int
    pila: str
    padre: Optional[int]
    transicion: Optional[TransicionPila]
    nivel: int


@dataclass
class ResultadoPila:
    cadena: str
    criterio: str
    aceptada: bool
    configuraciones: list[Configuracion]
    recorrido: list[Configuracion]
    limite: bool = False
    error: Optional[str] = None

    def pendiente(self, c: Configuracion) -> str:
        return self.cadena[c.pos:]

    @property
    def niveles(self) -> list[list[Configuracion]]:
        grupos: dict[int, list[Configuracion]] = {}
        for c in self.configuraciones:
            grupos.setdefault(c.nivel, []).append(c)
        return [grupos[k] for k in sorted(grupos)]

    def explicacion(self, a: AutomataPila) -> str:
        if self.error:
            return self.error
        ultimo = self.recorrido[-1]
        if self.aceptada:
            if self.criterio == FINAL:
                return (f"Aceptada: un recorrido consume toda la cadena y termina en {ultimo.estado}, que es "
                        "estado final.")
            return "Aceptada: un recorrido consume toda la cadena y deja la pila vacía."
        razon = ("termina en un estado final" if self.criterio == FINAL else "deja la pila vacía")
        texto = (f"Rechazada: ninguna de las {len(self.configuraciones)} configuraciones exploradas consume "
                 f"toda la cadena y {razon}.")
        if self.limite:
            texto += (" Se detuvo la búsqueda al llegar al límite de configuraciones o de altura de la pila "
                      "(hay transiciones λ que pueden repetirse sin fin).")
        return texto


def aplicables(a: AutomataPila, estado: str, pendiente: str, pila: str) -> list[TransicionPila]:
    """Transiciones que se pueden tomar desde una configuración."""
    return [t for t in a.salientes(estado)
            if (not t.lee or pendiente.startswith(t.lee)) and pila.startswith(t.saca)]


def aplicar(t: TransicionPila, pila: str) -> str:
    """Retira ``saca`` del tope y coloca ``mete`` (su primer símbolo queda en el tope)."""
    if not pila.startswith(t.saca):
        raise ErrorPila(f"No se puede sacar {mostrar(t.saca)}: el tope es {mostrar(pila[:1])}.")
    return t.mete + pila[len(t.saca):]


def acepta_configuracion(a: AutomataPila, estado: str, pendiente: str, pila: str, criterio: str) -> bool:
    if pendiente:
        return False
    return estado in a.aceptacion if criterio == FINAL else pila == ""


def simular(a: AutomataPila, cadena: str, criterio: Optional[str] = None,
            max_configuraciones: int = MAX_CONFIGURACIONES, max_pila: Optional[int] = None) -> ResultadoPila:
    """Búsqueda en anchura sobre las configuraciones; se detiene en la primera que acepta."""
    criterio = criterio or a.criterio
    cadena = leer_cadena(cadena) if cadena.strip() in (SIMBOLO_LAMBDA, "lambda", "ε") else cadena
    a.validar()
    fuera = sorted(set(cadena) - set(a.alfabeto))
    inicio = Configuracion(0, a.inicial, 0, a.simbolo_inicial, None, None, 0)
    if fuera:
        return ResultadoPila(cadena, criterio, False, [inicio], [inicio],
                             error=f"Los símbolos {', '.join(fuera)} no están en Σ = {{{', '.join(a.alfabeto)}}}.")
    # Una pila más alta que esto ya no puede vaciarse a tiempo en los autómatas usuales;
    # sólo se alcanza con transiciones λ que apilan sin fin.
    max_pila = max_pila or 2 * len(cadena) + 2 * len(a.estados) + 10
    configs = [inicio]
    vistas = {(inicio.estado, 0, inicio.pila)}
    cola = [inicio]
    limite = False
    aceptadora: Optional[Configuracion] = None
    if acepta_configuracion(a, inicio.estado, cadena, inicio.pila, criterio):
        aceptadora = inicio
    while cola and aceptadora is None:
        c = cola.pop(0)
        for t in aplicables(a, c.estado, cadena[c.pos:], c.pila):
            pila = aplicar(t, c.pila)
            pos = c.pos + len(t.lee)
            clave = (t.destino, pos, pila)
            if clave in vistas:
                continue
            if len(pila) > max_pila or len(configs) >= max_configuraciones:
                limite = True
                continue
            vistas.add(clave)
            nueva = Configuracion(len(configs), t.destino, pos, pila, c.id, t, c.nivel + 1)
            configs.append(nueva)
            cola.append(nueva)
            if acepta_configuracion(a, t.destino, cadena[pos:], pila, criterio):
                aceptadora = nueva
                break
    final = aceptadora or _mas_avanzada(configs)
    return ResultadoPila(cadena, criterio, aceptadora is not None, configs, _camino(configs, final), limite)


def _mas_avanzada(configs: list[Configuracion]) -> Configuracion:
    """Para una cadena rechazada se muestra el recorrido que más entrada consumió."""
    return max(configs, key=lambda c: (c.pos, c.nivel, -c.id))


def _camino(configs: list[Configuracion], final: Configuracion) -> list[Configuracion]:
    camino = [final]
    while camino[-1].padre is not None:
        camino.append(configs[camino[-1].padre])
    return camino[::-1]


def acepta(a: AutomataPila, cadena: str, criterio: Optional[str] = None) -> bool:
    return simular(a, cadena, criterio).aceptada


# ---------------------------------------------------------------------------
# Cuadros de la simulación gráfica (lo que se resalta en cada paso)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CuadroPila:
    indice: int
    estado: str
    transicion: Optional[TransicionPila]
    leido: str
    pendiente: str
    pila: str                 # tope en la posición 0
    veredicto: Optional[bool]

    @property
    def tope(self) -> str:
        return self.pila[:1]

    @property
    def pila_visible(self) -> str:
        """Fondo a la izquierda y tope a la derecha, como en el Anexo 1 de la práctica."""
        return self.pila[::-1]

    @property
    def arista(self) -> Optional[tuple[str, str]]:
        return (self.transicion.origen, self.transicion.destino) if self.transicion else None

    def operacion(self) -> str:
        if self.transicion is None:
            return "configuración inicial"
        t = self.transicion
        lectura = f"al leer {t.lee}" if t.lee else "sin leer (transición λ)"
        return f"{t.operacion()} {lectura}"


def cuadros(r: ResultadoPila) -> list[CuadroPila]:
    """Un cuadro por transición del recorrido mostrado, más la configuración inicial."""
    lista = []
    n = len(r.recorrido)
    for k, c in enumerate(r.recorrido):
        lista.append(CuadroPila(k, c.estado, c.transicion, r.cadena[:c.pos], r.cadena[c.pos:], c.pila,
                                (r.aceptada and not r.error) if k == n - 1 else None))
    return lista
