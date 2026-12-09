"""Gramáticas independientes del contexto y su analizador (Práctica 7).

Notación (la misma de JFLAP, con una extensión para nombres largos):

* Una **variable** es una letra mayúscula (``S``, ``A``…) o un nombre entre
  corchetes (``[q0,Z,q1]``), que usa la conversión de autómata de pila a
  gramática.
* Cualquier otro carácter es un **terminal**. Los espacios se ignoran.
* ``λ``, ``ε`` o ``lambda`` (o un lado derecho vacío) es la cadena vacía.
* Cada línea tiene **una sola variable** a la izquierda: ``S -> aSb | λ``.
  Se acepta ``->`` o ``→``, y ``|`` separa alternativas.
* El símbolo inicial es la variable de la primera línea.

El analizador es el algoritmo de Earley (1970). Acepta cualquier gramática
independiente del contexto, incluidas las recursivas por la izquierda, las
ambiguas y las que tienen producciones λ, y siempre termina: decide la
pertenencia sin límites de exploración. Si la cadena se acepta, se reconstruye
un árbol de derivación y, a partir de él, la derivación por la izquierda.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional

LAMBDA_TEXTO = "λ"


class ErrorGramatica(ValueError):
    """Gramática mal escrita o inválida."""


def es_variable(s: str) -> bool:
    return (len(s) == 1 and "A" <= s <= "Z") or (len(s) > 2 and s[0] == "[" and s[-1] == "]")


def simbolos(texto: str) -> tuple[str, ...]:
    """Divide un lado derecho en símbolos; λ y los espacios no cuentan."""
    texto = texto.strip()
    if texto in ("λ", "ε", "lambda", "epsilon"):
        return ()
    res: list[str] = []
    i = 0
    while i < len(texto):
        c = texto[i]
        if c.isspace() or c in "λε":
            i += 1
        elif c == "[":
            fin = texto.find("]", i)
            if fin == -1:
                raise ErrorGramatica(f"Falta cerrar el corchete en «{texto}».")
            res.append(texto[i:fin + 1].replace(" ", ""))
            i = fin + 1
        else:
            res.append(c)
            i += 1
    return tuple(res)


@dataclass(frozen=True)
class Produccion:
    izq: str
    der: tuple[str, ...]

    @property
    def cuerpo(self) -> str:
        return "".join(self.der) or LAMBDA_TEXTO

    def texto(self) -> str:
        return f"{self.izq} → {self.cuerpo}"


@dataclass
class Gramatica:
    variables: list[str] = field(default_factory=list)
    terminales: list[str] = field(default_factory=list)
    inicial: str = "S"
    producciones: list[Produccion] = field(default_factory=list)
    nombre: str = "Gramática"
    descripcion: str = ""

    def de(self, variable: str) -> list[Produccion]:
        return [p for p in self.producciones if p.izq == variable]

    def agregar(self, izq: str, der: tuple[str, ...]) -> None:
        p = Produccion(izq, tuple(der))
        if p in self.producciones:
            return
        self.producciones.append(p)
        for s in (izq, *der):
            if es_variable(s):
                if s not in self.variables:
                    self.variables.append(s)
            elif s not in self.terminales:
                self.terminales.append(s)

    def texto(self) -> str:
        """Una línea por variable, con las alternativas separadas por |."""
        lineas = []
        for v in self.variables:
            alternativas = [p.cuerpo for p in self.de(v)]
            if alternativas:
                lineas.append(f"{v} -> {' | '.join(alternativas)}")
        return "\n".join(lineas)

    def copia(self, nombre: Optional[str] = None) -> "Gramatica":
        return Gramatica(list(self.variables), list(self.terminales), self.inicial, list(self.producciones),
                         self.nombre if nombre is None else nombre, self.descripcion)

    def anulables(self) -> set[str]:
        """Variables que derivan λ."""
        res: set[str] = set()
        cambio = True
        while cambio:
            cambio = False
            for p in self.producciones:
                if p.izq not in res and all(s in res for s in p.der):
                    res.add(p.izq)
                    cambio = True
        return res

    def generadoras(self) -> set[str]:
        """Variables que derivan alguna cadena de terminales."""
        res: set[str] = set()
        cambio = True
        while cambio:
            cambio = False
            for p in self.producciones:
                if p.izq not in res and all(s in res or not es_variable(s) for s in p.der):
                    res.add(p.izq)
                    cambio = True
        return res

    def simplificada(self) -> "Gramatica":
        """Quita los símbolos inútiles: primero los no generadores y luego los inalcanzables."""
        gen = self.generadoras()
        utiles = [p for p in self.producciones if p.izq in gen and all(s in gen or not es_variable(s) for s in p.der)]
        alcanzables = {self.inicial}
        pila = [self.inicial]
        while pila:
            v = pila.pop()
            for p in utiles:
                if p.izq == v:
                    for s in p.der:
                        if es_variable(s) and s not in alcanzables:
                            alcanzables.add(s)
                            pila.append(s)
        g = Gramatica(inicial=self.inicial, nombre=self.nombre, descripcion=self.descripcion)
        g.variables.append(self.inicial)
        for p in utiles:
            if p.izq in alcanzables:
                g.agregar(p.izq, p.der)
        return g


_FLECHA = re.compile(r"->|→")


def leer_gramatica(texto: str, nombre: str = "Gramática") -> Gramatica:
    """Lee una producción por línea (``A -> α | β``); las líneas que empiezan con ``#`` se ignoran."""
    g = Gramatica(nombre=nombre)
    inicial: Optional[str] = None
    for n, linea in enumerate(texto.splitlines(), start=1):
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        partes = _FLECHA.split(linea, maxsplit=1)
        if len(partes) != 2:
            raise ErrorGramatica(f"Línea {n}: falta la flecha (-> o →) en «{linea}».")
        try:
            izq = simbolos(partes[0])
        except ErrorGramatica as exc:
            raise ErrorGramatica(f"Línea {n}: {exc}") from None
        if len(izq) != 1 or not es_variable(izq[0]):
            raise ErrorGramatica(f"Línea {n}: a la izquierda debe haber una sola variable (una mayúscula o un "
                                 f"nombre entre corchetes), y hay «{partes[0].strip()}».")
        if inicial is None:
            inicial = izq[0]
            g.variables.append(inicial)
        for alternativa in partes[1].split("|"):
            try:
                g.agregar(izq[0], simbolos(alternativa))
            except ErrorGramatica as exc:
                raise ErrorGramatica(f"Línea {n}: {exc}") from None
    if inicial is None:
        raise ErrorGramatica("La gramática no tiene producciones.")
    g.inicial = inicial
    return g


# ---------------------------------------------------------------------------
# Analizador de Earley
# ---------------------------------------------------------------------------

@dataclass
class Nodo:
    """Nodo del árbol de derivación."""
    simbolo: str
    hijos: list["Nodo"] = field(default_factory=list)
    produccion: Optional[Produccion] = None

    def hoja(self) -> str:
        if self.produccion is None:
            return self.simbolo
        return "".join(h.hoja() for h in self.hijos)


@dataclass
class ResultadoGramatica:
    cadena: str
    aceptada: bool
    arbol: Optional[Nodo] = None
    error: Optional[str] = None

    def derivacion(self) -> list[tuple[str, Optional[Produccion]]]:
        """Derivación por la izquierda: cada forma sentencial con la producción que se aplica después."""
        if self.arbol is None:
            return []
        pasos: list[tuple[str, Optional[Produccion]]] = []
        forma: list[Nodo] = [self.arbol]
        while True:
            i = next((k for k, x in enumerate(forma) if x.produccion is not None), None)
            texto = "".join(x.simbolo for x in forma) or LAMBDA_TEXTO
            if i is None:
                pasos.append((texto, None))
                return pasos
            pasos.append((texto, forma[i].produccion))
            forma = forma[:i] + forma[i].hijos + forma[i + 1:]


def analizar(g: Gramatica, cadena: str) -> ResultadoGramatica:
    """Decide si la gramática genera la cadena (Earley) y, si es así, da una derivación."""
    w = "" if cadena.strip() in (LAMBDA_TEXTO, "lambda", "ε") else cadena
    fuera = sorted(set(w) - set(g.terminales))
    if fuera:
        return ResultadoGramatica(w, False, error=f"Los símbolos {', '.join(fuera)} no son terminales de la gramática.")
    prods = g.producciones
    anulables = g.anulables()
    n = len(w)
    # Un ítem es (índice de producción, posición del punto, posición donde empezó).
    chart: list[set[tuple[int, int, int]]] = [set() for _ in range(n + 1)]
    for k, p in enumerate(prods):
        if p.izq == g.inicial:
            chart[0].add((k, 0, 0))
    for j in range(n + 1):
        pendientes = list(chart[j])
        while pendientes:
            k, punto, origen = pendientes.pop()
            der = prods[k].der

            def agregar(item):
                if item not in chart[j]:
                    chart[j].add(item)
                    pendientes.append(item)

            if punto < len(der):
                s = der[punto]
                if es_variable(s):
                    for m, q in enumerate(prods):          # predicción
                        if q.izq == s:
                            agregar((m, 0, j))
                    if s in anulables:                       # Aycock y Horspool: avanzar sobre una anulable
                        agregar((k, punto + 1, origen))
                elif j < n and w[j] == s:                    # lectura
                    chart[j + 1].add((k, punto + 1, origen))
            else:                                            # compleción
                for (m, p2, o2) in list(chart[origen]):
                    d2 = prods[m].der
                    if p2 < len(d2) and d2[p2] == prods[k].izq:
                        agregar((m, p2 + 1, o2))
    acepta = any(prods[k].izq == g.inicial and punto == len(prods[k].der) and origen == 0
                 for k, punto, origen in chart[n])
    if not acepta:
        return ResultadoGramatica(w, False)
    completos = {(prods[k].izq, origen, j): None for j in range(n + 1) for k, punto, origen in chart[j]
                 if punto == len(prods[k].der)}
    return ResultadoGramatica(w, True, _arbol(g, w, chart, completos))


def _arbol(g: Gramatica, w: str, chart, completos) -> Optional[Nodo]:
    """Reconstruye un árbol de derivación desde el chart, evitando ciclos de producciones unitarias o λ."""
    prods = g.producciones
    en_curso: set[tuple[str, int, int]] = set()
    memo: dict[tuple[str, int, int], Optional[Nodo]] = {}

    def nodo(variable: str, i: int, j: int) -> Optional[Nodo]:
        clave = (variable, i, j)
        if clave in memo:
            return memo[clave]
        if clave in en_curso or clave not in completos:
            return None
        en_curso.add(clave)
        res = None
        for k, punto, origen in sorted(chart[j]):
            p = prods[k]
            if p.izq == variable and origen == i and punto == len(p.der):
                hijos = cubrir(p.der, 0, i, j)
                if hijos is not None:
                    res = Nodo(variable, hijos, p)
                    break
        en_curso.discard(clave)
        if res is not None:
            memo[clave] = res
        return res

    def cubrir(der: tuple[str, ...], k: int, pos: int, fin: int) -> Optional[list[Nodo]]:
        if k == len(der):
            return [] if pos == fin else None
        s = der[k]
        if not es_variable(s):
            if pos < fin and w[pos] == s:
                resto = cubrir(der, k + 1, pos + 1, fin)
                return None if resto is None else [Nodo(s), *resto]
            return None
        for medio in range(pos, fin + 1):
            if (s, pos, medio) in completos:
                sub = nodo(s, pos, medio)
                if sub is not None:
                    resto = cubrir(der, k + 1, medio, fin)
                    if resto is not None:
                        return [sub, *resto]
        return None

    return nodo(g.inicial, 0, len(w))


def genera(g: Gramatica, cadena: str) -> bool:
    return analizar(g, cadena).aceptada
