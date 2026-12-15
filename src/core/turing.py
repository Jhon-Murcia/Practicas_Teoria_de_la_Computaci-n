"""Máquinas de Turing de una cinta (Práctica 8).

Notación de Hopcroft, Motwani y Ullman (2007, cap. 8): M = (Q, Σ, Γ, δ, q0, B, F).

* El blanco B pertenece a Γ pero no a Σ.
* La cabeza empieza sobre el primer símbolo de la entrada (sobre un blanco si
  la entrada es λ).
* δ es determinista: a lo sumo una transición por (estado, símbolo).
* La máquina **se detiene** cuando no hay transición para el estado y el
  símbolo leído. **Acepta** si se detiene en un estado de aceptación y
  **rechaza** si se detiene en otro. Como puede no detenerse nunca, la
  simulación tiene un límite de pasos; si se alcanza, el resultado es
  **inconcluso**, no rechazo.

Cada transición se escribe ``estado, símbolo > siguiente, escribe, dirección``,
por ejemplo ``q0, a > q1, X, R``; la dirección es L o R.

La cinta es infinita hacia los dos lados: se guarda como una lista de
celdas y un desplazamiento, y crece por la izquierda o por la derecha cuando la
cabeza llega a una celda que todavía no existía.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional

from core.automata import Automata
from core.disposicion import asegurar_posiciones

BLANCO = "B"
IZQUIERDA, DERECHA = "L", "R"
ACEPTA, RECHAZA, INCONCLUSO = "acepta", "rechaza", "inconcluso"
LIMITE_PASOS = 1000


class ErrorTuring(ValueError):
    """Definición inválida de una máquina de Turing."""


@dataclass(frozen=True)
class TransicionMT:
    origen: str
    lee: str
    destino: str
    escribe: str
    mueve: str

    @property
    def etiqueta(self) -> str:
        """Lo que se dibuja en el diagrama: leído → escrito, movimiento."""
        return f"{self.lee} → {self.escribe}, {self.mueve}"

    def texto(self) -> str:
        return f"{self.origen}, {self.lee} > {self.destino}, {self.escribe}, {self.mueve}"


@dataclass
class MaquinaTuring:
    estados: list[str] = field(default_factory=list)
    alfabeto_entrada: list[str] = field(default_factory=list)
    alfabeto_cinta: list[str] = field(default_factory=list)
    blanco: str = BLANCO
    inicial: Optional[str] = None
    aceptacion: set[str] = field(default_factory=set)
    transiciones: dict[tuple[str, str], TransicionMT] = field(default_factory=dict)
    nombre: str = "Máquina de Turing"
    descripcion: str = ""
    posiciones: dict[str, tuple[float, float]] = field(default_factory=dict)

    def lista(self) -> list[TransicionMT]:
        return list(self.transiciones.values())

    def copia(self, nombre: Optional[str] = None) -> "MaquinaTuring":
        return MaquinaTuring(list(self.estados), list(self.alfabeto_entrada), list(self.alfabeto_cinta), self.blanco,
                             self.inicial, set(self.aceptacion), dict(self.transiciones),
                             self.nombre if nombre is None else nombre, self.descripcion, dict(self.posiciones))

    def agregar(self, t: TransicionMT) -> None:
        clave = (t.origen, t.lee)
        if clave in self.transiciones and self.transiciones[clave] != t:
            raise ErrorTuring(f"Ya hay una transición para ({t.origen}, {t.lee}): "
                              f"{self.transiciones[clave].texto()}. La máquina debe ser determinista.")
        self.transiciones[clave] = t
        for q in (t.origen, t.destino):
            if q not in self.estados:
                self.estados.append(q)

    def validar(self) -> None:
        if not self.estados:
            raise ErrorTuring("La máquina no tiene estados.")
        if self.inicial not in self.estados:
            raise ErrorTuring("Falta el estado inicial o no está entre los estados.")
        faltan = sorted(self.aceptacion - set(self.estados))
        if faltan:
            raise ErrorTuring(f"Los estados de aceptación {', '.join(faltan)} no están entre los estados.")
        if len(self.blanco) != 1:
            raise ErrorTuring("El símbolo blanco debe ser un solo carácter.")
        if self.blanco in self.alfabeto_entrada:
            raise ErrorTuring(f"El blanco {self.blanco} no puede pertenecer al alfabeto de entrada Σ.")
        if self.blanco not in self.alfabeto_cinta:
            raise ErrorTuring(f"El blanco {self.blanco} debe pertenecer al alfabeto de cinta Γ.")
        for s in self.alfabeto_entrada + self.alfabeto_cinta:
            if len(s) != 1:
                raise ErrorTuring(f"«{s}» no es un símbolo de un carácter.")
        fuera = sorted(set(self.alfabeto_entrada) - set(self.alfabeto_cinta))
        if fuera:
            raise ErrorTuring(f"Σ debe estar contenido en Γ; faltan en Γ: {', '.join(fuera)}.")
        for t in self.transiciones.values():
            for s in (t.lee, t.escribe):
                if s not in self.alfabeto_cinta:
                    raise ErrorTuring(f"En «{t.texto()}» el símbolo {s} no pertenece al alfabeto de cinta Γ.")
            if t.mueve not in (IZQUIERDA, DERECHA):
                raise ErrorTuring(f"En «{t.texto()}» la dirección debe ser L o R.")
            for q in (t.origen, t.destino):
                if q not in self.estados:
                    raise ErrorTuring(f"En «{t.texto()}» el estado {q} no está entre los estados.")

    def tabla(self) -> list[list[str]]:
        """δ como tabla: una fila por estado y una columna por símbolo de cinta."""
        filas = [["δ", *self.alfabeto_cinta]]
        for q in self.estados:
            marca = ("→" if q == self.inicial else "") + ("*" if q in self.aceptacion else "")
            fila = [f"{marca}{q}"]
            for s in self.alfabeto_cinta:
                t = self.transiciones.get((q, s))
                fila.append(f"({t.destino}, {t.escribe}, {t.mueve})" if t else "—")
            filas.append(fila)
        return filas

    def definicion(self) -> str:
        return (f"Q = {{{', '.join(self.estados)}}}\nΣ = {{{', '.join(self.alfabeto_entrada)}}}\n"
                f"Γ = {{{', '.join(self.alfabeto_cinta)}}}\nq0 = {self.inicial}\nB = {self.blanco}\n"
                f"F = {{{', '.join(q for q in self.estados if q in self.aceptacion)}}}")


# ---------------------------------------------------------------------------
# Lectura de la definición escrita por el usuario
# ---------------------------------------------------------------------------

_TRANSICION = re.compile(r"^\s*([^,>]+?)\s*,\s*(\S)\s*>\s*([^,]+?)\s*,\s*(\S)\s*,\s*([A-Za-z])\s*$")


def leer_transicion(linea: str) -> TransicionMT:
    """Interpreta ``estado, símbolo > siguiente, escribe, dirección``."""
    m = _TRANSICION.match(linea)
    if not m:
        raise ErrorTuring(f"«{linea.strip()}» no tiene la forma «estado, símbolo > siguiente, escribe, L o R».")
    origen, lee, destino, escribe, mueve = m.groups()
    mueve = mueve.upper()
    if mueve not in (IZQUIERDA, DERECHA):
        raise ErrorTuring(f"«{linea.strip()}»: la dirección debe ser L o R.")
    return TransicionMT(origen.strip(), lee, destino.strip(), escribe, mueve)


def _lista(texto: str) -> list[str]:
    return [x for x in re.split(r"[,\s]+", texto.strip()) if x]


def desde_texto(estados: str, entrada: str, cinta: str, blanco: str, inicial: str, aceptacion: str,
                transiciones: str, nombre: str = "Máquina de Turing") -> MaquinaTuring:
    """Construye y valida la máquina con los campos de la pantalla.

    El blanco se agrega a Γ y Σ se incluye en Γ si el usuario no los escribió.
    """
    m = MaquinaTuring(nombre=nombre, blanco=blanco.strip() or BLANCO)
    m.estados = _lista(estados)
    m.alfabeto_entrada = _lista(entrada)
    m.alfabeto_cinta = _lista(cinta)
    for s in m.alfabeto_entrada + [m.blanco]:
        if s not in m.alfabeto_cinta:
            m.alfabeto_cinta.append(s)
    m.inicial = inicial.strip() or (m.estados[0] if m.estados else None)
    m.aceptacion = set(_lista(aceptacion))
    for n, linea in enumerate(transiciones.splitlines(), start=1):
        if not linea.strip() or linea.strip().startswith("#"):
            continue
        try:
            m.agregar(leer_transicion(linea))
        except ErrorTuring as exc:
            raise ErrorTuring(f"Línea {n}: {exc}") from None
    m.validar()
    return m


def transiciones_texto(m: MaquinaTuring) -> str:
    return "\n".join(t.texto() for t in m.transiciones.values())


def grafo(m: MaquinaTuring) -> Automata:
    """El diagrama para el lienzo de la Práctica 5: cada arista lleva «leído → escrito, movimiento».

    El diccionario de posiciones se comparte con la máquina, así que arrastrar un
    estado en el lienzo lo mueve también en la máquina.
    """
    g = Automata(nombre=m.nombre)
    g.estados = list(m.estados)
    g.inicial = m.inicial
    g.aceptacion = set(m.aceptacion)
    for t in m.transiciones.values():
        g.transiciones.setdefault((t.origen, t.etiqueta), set()).add(t.destino)
    g.posiciones = dict(m.posiciones)
    asegurar_posiciones(g)
    m.posiciones.update(g.posiciones)
    g.posiciones = m.posiciones
    return g


# ---------------------------------------------------------------------------
# Cinta y simulación
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Cinta:
    """Foto de la cinta: celdas visitadas, posición de la cabeza y la posición absoluta de la celda 0."""
    celdas: tuple[str, ...]
    cabeza: int                 # índice dentro de ``celdas``
    origen: int                 # posición absoluta de celdas[0] (la entrada empieza en 0)

    def contenido(self, blanco: str) -> str:
        """Lo escrito en la cinta, sin los blancos de los extremos."""
        return "".join(self.celdas).strip(blanco)

    def descripcion(self, estado: str, blanco: str, compactar: int = 0) -> str:
        """Descripción instantánea X1…X(i-1) q Xi…Xn, sin blancos sobrantes en los extremos.

        Con ``compactar`` > 0, las rachas de más de ese número de blancos se escriben
        ``[n×B]`` para que quepan en pantalla.
        """
        izq, der = 0, len(self.celdas)
        while izq < self.cabeza and self.celdas[izq] == blanco:
            izq += 1
        while der - 1 > self.cabeza and self.celdas[der - 1] == blanco:
            der -= 1
        antes = "".join(self.celdas[izq:self.cabeza])
        despues = "".join(self.celdas[self.cabeza:der])
        if compactar:
            racha = re.compile(re.escape(blanco) + "{" + str(compactar + 1) + ",}")
            antes, despues = (racha.sub(lambda m: f"[{len(m.group())}×{blanco}]", x) for x in (antes, despues))
        return f"{antes} {estado} {despues}".strip()


@dataclass(frozen=True)
class PasoMT:
    numero: int                          # 0 es la configuración inicial
    estado: str
    cinta: Cinta
    transicion: Optional[TransicionMT]   # la que llevó a esta configuración

    def operacion(self) -> str:
        if self.transicion is None:
            return "configuración inicial"
        t = self.transicion
        lado = "izquierda" if t.mueve == IZQUIERDA else "derecha"
        return f"lee {t.lee}, escribe {t.escribe}, mueve a la {lado}"


@dataclass
class ResultadoMT:
    cadena: str
    resultado: str                       # acepta, rechaza o inconcluso
    pasos: list[PasoMT]
    limite: int
    error: Optional[str] = None

    @property
    def numero_pasos(self) -> int:
        return len(self.pasos) - 1

    @property
    def final(self) -> PasoMT:
        return self.pasos[-1]

    def explicacion(self, m: MaquinaTuring) -> str:
        if self.error:
            return self.error
        p = self.final
        if self.resultado == INCONCLUSO:
            return (f"Inconcluso: después de {self.limite} pasos la máquina no se ha detenido (puede no detenerse "
                    "nunca). Se puede subir el límite de pasos.")
        leido = p.cinta.celdas[p.cinta.cabeza]
        detenida = f"se detiene en {p.estado} leyendo {leido} (no hay transición para ({p.estado}, {leido}))"
        if self.resultado == ACEPTA:
            return f"Acepta: {detenida}, que es estado de aceptación, tras {self.numero_pasos} pasos."
        return f"Rechaza: {detenida}, que no es de aceptación, tras {self.numero_pasos} pasos."


def simular(m: MaquinaTuring, cadena: str, limite: int = LIMITE_PASOS) -> ResultadoMT:
    m.validar()
    w = "" if cadena.strip() in ("λ", "lambda", "ε") else cadena
    fuera = sorted(set(w) - set(m.alfabeto_entrada))
    celdas = list(w) or [m.blanco]
    inicio = PasoMT(0, m.inicial, Cinta(tuple(celdas), 0, 0), None)
    if fuera:
        return ResultadoMT(w, RECHAZA, [inicio], limite,
                           f"Los símbolos {', '.join(fuera)} no están en Σ = {{{', '.join(m.alfabeto_entrada)}}}.")
    estado, cabeza, origen = m.inicial, 0, 0
    pasos = [inicio]
    while True:
        t = m.transiciones.get((estado, celdas[cabeza]))
        if t is None:
            return ResultadoMT(w, ACEPTA if estado in m.aceptacion else RECHAZA, pasos, limite)
        if len(pasos) - 1 >= limite:
            return ResultadoMT(w, INCONCLUSO, pasos, limite)
        celdas[cabeza] = t.escribe
        estado = t.destino
        if t.mueve == DERECHA:
            cabeza += 1
            if cabeza == len(celdas):            # la cinta crece por la derecha
                celdas.append(m.blanco)
        else:
            if cabeza == 0:                      # la cinta crece por la izquierda
                celdas.insert(0, m.blanco)
                origen -= 1
            else:
                cabeza -= 1
        pasos.append(PasoMT(len(pasos), estado, Cinta(tuple(celdas), cabeza, origen), t))


def resultado(m: MaquinaTuring, cadena: str, limite: int = LIMITE_PASOS) -> str:
    return simular(m, cadena, limite).resultado


@dataclass(frozen=True)
class FilaReporte:
    cadena: str
    resultado: str
    pasos: int
    cinta_final: str


def reporte(m: MaquinaTuring, cadenas: list[str], limite: int = LIMITE_PASOS) -> list[FilaReporte]:
    filas = []
    for c in cadenas:
        r = simular(m, c, limite)
        filas.append(FilaReporte(r.cadena, r.resultado, r.numero_pasos, r.final.cinta.contenido(m.blanco)))
    return filas


def reporte_markdown(m: MaquinaTuring, filas: list[FilaReporte], limite: int) -> str:
    lineas = [f"# Reporte: {m.nombre}", "", f"Límite de pasos: {limite}.", "",
              "| Cadena | Resultado | Pasos | Cinta final |", "|---|---|---|---|"]
    for f in filas:
        lineas.append(f"| {f.cadena or 'λ'} | {f.resultado} | {f.pasos} | {f.cinta_final or 'λ'} |")
    cuenta = {r: sum(1 for f in filas if f.resultado == r) for r in (ACEPTA, RECHAZA, INCONCLUSO)}
    lineas += ["", f"Aceptadas: {cuenta[ACEPTA]} · rechazadas: {cuenta[RECHAZA]} · inconclusas: {cuenta[INCONCLUSO]}",
               ""]
    return "\n".join(lineas)
