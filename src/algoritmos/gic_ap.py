"""De una gramática independiente del contexto a un autómata de pila (Práctica 7).

Construcción de Hopcroft, Motwani y Ullman (2007, sec. 6.3.1), con tres estados
como la conversión LL de JFLAP. La pila guarda lo que falta por derivar de la
forma sentencial; el autómata simula una derivación por la izquierda:

1. **Inicial**: ``q0, λ, Z / SZ -> q1`` coloca el símbolo inicial S sobre el
   fondo Z.
2. **Una por producción** A → α: ``q1, λ, A / α -> q1``. Si la variable A está
   en el tope, se cambia por el lado derecho sin leer entrada.
3. **Una por terminal** a: ``q1, a, a / λ -> q1``. Si el tope es el terminal
   que sigue en la entrada, se lee y se desapila.
4. **Salida**: ``q1, λ, Z / Z -> q2``. Cuando sólo queda el fondo, la forma
   sentencial se terminó de derivar.

Criterio de aceptación: **estado final** (q2), que exige además haber leído
toda la cadena. La pila no queda vacía porque Z se conserva, igual que en
JFLAP.

Las transiciones se numeran en ese orden y cada una queda ligada a la
producción o al terminal del que sale.

La pila sólo admite símbolos de un carácter; si la gramática tiene variables
con nombre largo (``[q0,Z,q1]``), cada una se representa en la pila con una
letra libre, y la correspondencia se informa.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from core.gramatica import Gramatica, Produccion, analizar, es_variable
from core.pila import FINAL, AutomataPila, TransicionPila, simular

INICIAL, PRODUCCION, LECTURA, SALIDA = "inicial", "produccion", "lectura", "salida"
TIPOS = {INICIAL: "Transición inicial", PRODUCCION: "Producción", LECTURA: "Lectura de terminal",
         SALIDA: "Salida"}

_LIBRES = "ABCDEFGHIJKLMNOPQRSTUVWXYZΓΔΘΛΞΠΣΦΨΩαβγδζηθκμξπρστφχψω"
_FONDOS = "Z$#@%&"


@dataclass(frozen=True)
class PasoConversion:
    numero: int
    tipo: str
    transicion: TransicionPila
    produccion: Optional[Produccion]
    explicacion: str


@dataclass
class Conversion:
    automata: AutomataPila
    pasos: list[PasoConversion]
    en_pila: dict[str, str]            # símbolo de la gramática → símbolo de pila

    @property
    def numeros(self) -> dict[TransicionPila, int]:
        return {p.transicion: p.numero for p in self.pasos}


def _simbolos_de_pila(g: Gramatica) -> tuple[dict[str, str], str]:
    usados = {s for s in (*g.variables, *g.terminales) if len(s) == 1}
    mapa = {s: s for s in usados}
    libres = (c for c in _LIBRES if c not in usados)
    for v in g.variables:
        if len(v) > 1:
            try:
                mapa[v] = next(libres)
            except StopIteration:
                raise ValueError("La gramática tiene demasiadas variables para representarlas en la pila.") from None
    fondo = next(c for c in _FONDOS if c not in mapa.values())
    return mapa, fondo


def gic_a_ap(g: Gramatica) -> Conversion:
    mapa, z = _simbolos_de_pila(g)
    s = mapa[g.inicial]
    a = AutomataPila(estados=["q0", "q1", "q2"], inicial="q0", aceptacion={"q2"}, simbolo_inicial=z,
                     criterio=FINAL, nombre=f"AP de {g.nombre}",
                     descripcion=f"Obtenido de la gramática «{g.nombre}»: simula derivaciones por la izquierda.")
    pasos: list[PasoConversion] = []

    def agregar(tipo, lee, saca, mete, origen, destino, produccion, explicacion):
        t = a.agregar(origen, lee, saca, mete, destino)
        pasos.append(PasoConversion(len(pasos) + 1, tipo, t, produccion, explicacion))

    agregar(INICIAL, "", z, s + z, "q0", "q1", None,
            f"Coloca el símbolo inicial {g.inicial} sobre el fondo {z} y pasa a q1.")
    for p in g.producciones:
        mete = "".join(mapa[x] for x in p.der)
        agregar(PRODUCCION, "", mapa[p.izq], mete, "q1", "q1", p,
                f"Si {p.izq} está en el tope, lo cambia por {p.cuerpo} sin leer entrada.")
    for t in g.terminales:
        agregar(LECTURA, t, t, "", "q1", "q1", None,
                f"Si el tope es {t} y la entrada sigue con {t}, lo lee y lo desapila.")
    agregar(SALIDA, "", z, z, "q1", "q2", None,
            f"Si sólo queda el fondo {z}, termina la derivación y pasa al estado final q2.")
    a.validar()
    return Conversion(a, pasos, {k: v for k, v in mapa.items() if k != v})


# ---------------------------------------------------------------------------
# Comparación de modelos por cadena
# ---------------------------------------------------------------------------

ACEPTA, RECHAZA, INCONCLUSO = "acepta", "rechaza", "inconcluso"


def resultado_pila(a: AutomataPila, cadena: str, criterio: Optional[str] = None) -> str:
    """acepta, rechaza o inconcluso (si la búsqueda llegó a su límite sin aceptar)."""
    r = simular(a, cadena, criterio)
    if r.aceptada:
        return ACEPTA
    return INCONCLUSO if r.limite else RECHAZA


@dataclass(frozen=True)
class FilaComparacion:
    cadena: str
    resultados: tuple[str, ...]

    @property
    def veredicto(self) -> str:
        concluyentes = {r for r in self.resultados if r != INCONCLUSO}
        if len(concluyentes) > 1:
            return "discrepancia"
        if INCONCLUSO in self.resultados:
            return "inconcluso"
        return "coinciden"


@dataclass
class Comparacion:
    modelos: list[str]
    filas: list[FilaComparacion]

    def cuenta(self, veredicto: str) -> int:
        return sum(1 for f in self.filas if f.veredicto == veredicto)

    @property
    def conclusion(self) -> str:
        if self.cuenta("discrepancia"):
            return (f"Hay {self.cuenta('discrepancia')} cadena(s) con resultados concluyentes distintos: los modelos "
                    "NO son equivalentes.")
        texto = (f"Los modelos coinciden en las {self.cuenta('coinciden')} cadenas con resultado concluyente. Esto "
                 "respalda los casos probados; la equivalencia en general la justifica la construcción.")
        if self.cuenta("inconcluso"):
            texto += (f" En {self.cuenta('inconcluso')} cadena(s) algún modelo llegó al límite de exploración y no "
                      "se puede afirmar nada.")
        return texto

    def reporte(self, titulo: str = "Reporte de comparación") -> str:
        """El reporte en Markdown, listo para guardar."""
        lineas = [f"# {titulo}", "", "| Cadena | " + " | ".join(self.modelos) + " | Veredicto |",
                  "|---|" + "---|" * (len(self.modelos) + 1)]
        for f in self.filas:
            lineas.append(f"| {f.cadena or 'λ'} | " + " | ".join(f.resultados) + f" | {f.veredicto} |")
        lineas += ["", f"- Coinciden: {self.cuenta('coinciden')}",
                   f"- Inconclusas: {self.cuenta('inconcluso')}",
                   f"- Discrepancias: {self.cuenta('discrepancia')}", "", self.conclusion, ""]
        return "\n".join(lineas)


def comparar(cadenas: list[str], gramatica: Optional[Gramatica] = None,
             automatas: Optional[list[tuple[str, AutomataPila]]] = None) -> Comparacion:
    """Procesa cada cadena con la gramática (Earley) y con cada autómata de pila."""
    modelos, funciones = [], []
    if gramatica is not None:
        modelos.append(f"Gramática «{gramatica.nombre}»")
        funciones.append(lambda w: ACEPTA if analizar(gramatica, w).aceptada else RECHAZA)
    for nombre, a in automatas or []:
        modelos.append(nombre)
        funciones.append(lambda w, a=a: resultado_pila(a, w))
    filas = []
    for cadena in cadenas:
        w = "" if cadena.strip() in ("λ", "lambda", "ε") else cadena.strip()
        filas.append(FilaComparacion(w, tuple(f(w) for f in funciones)))
    return Comparacion(modelos, filas)


def variables_en_pila(conversion: Conversion) -> list[str]:
    """Texto de la correspondencia de variables largas con su símbolo de pila."""
    return [f"{v} se representa en la pila con {c}" for v, c in conversion.en_pila.items() if es_variable(v)]
