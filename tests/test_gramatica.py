"""Pruebas de la Práctica 7: gramáticas, conversiones y comparación de modelos.

* Lectura de gramáticas y analizador (Earley), comparado con definiciones
  independientes de cada lenguaje; aceptación, rechazo y λ.
* Conversión de gramática a autómata de pila: estructura numerada y mismo
  lenguaje.
* Reporte por cadena: coinciden, inconcluso y discrepancia.
* Conversión inversa (autómata de pila → gramática) con los autómatas de la
  Práctica 6.
* Comparación con JFLAP: los ``.jflap.txt`` de ``automatas/practica7/`` se
  obtuvieron con JFLAP 7.1 (``herramientas/jflap/ResultadosGramaticaJFLAP.java``).
"""

import itertools
import re
import sys
from pathlib import Path

import pytest

from algoritmos.ap_gic import ap_a_gic, normalizar
from algoritmos.gic_ap import (ACEPTA, INCONCLUSO, INICIAL, LECTURA, PRODUCCION, RECHAZA, SALIDA, comparar, gic_a_ap,
                               resultado_pila)
from core import ejemplos_gramatica, ejemplos_pila
from core.gramatica import ErrorGramatica, analizar, es_variable, genera, leer_gramatica, simbolos
from core.pila import FINAL, VACIA, acepta
from formatos.gramatica_fmt import escribir_jff_gramatica, leer_jff_gramatica, para_jflap
from formatos.jff import ErrorFormato
from formatos.pila_fmt import leer_jff_pila

RAIZ = Path(__file__).resolve().parents[1]
CARPETA = RAIZ / "automatas" / "practica7"
sys.path.insert(0, str(RAIZ / "herramientas"))
from casos_practica6 import nombre_archivo  # noqa: E402  (mismo nombre de archivo que usó el exportador)


def cadenas(alfabeto, n):
    return ["".join(p) for k in range(n + 1) for p in itertools.product(alfabeto, repeat=k)]


def expresion(w: str) -> bool:
    """Analizador descendente recursivo escrito aparte: expr := term (+ term)*, term := factor (* factor)*."""
    pos = 0

    def factor():
        nonlocal pos
        if pos < len(w) and w[pos] == "i":
            pos += 1
            return True
        if pos < len(w) and w[pos] == "(":
            pos += 1
            if not expr() or pos >= len(w) or w[pos] != ")":
                return False
            pos += 1
            return True
        return False

    def term():
        nonlocal pos
        if not factor():
            return False
        while pos < len(w) and w[pos] == "*":
            pos += 1
            if not factor():
                return False
        return True

    def expr():
        nonlocal pos
        if not term():
            return False
        while pos < len(w) and w[pos] == "+":
            pos += 1
            if not term():
                return False
        return True

    return expr() and pos == len(w)


def balanceada(w: str) -> bool:
    nivel = 0
    for c in w:
        nivel += 1 if c == "(" else -1
        if nivel < 0:
            return False
    return nivel == 0


DEFINICIONES = {
    "Ejemplo de clase (aⁿbⁿ)": lambda w: re.fullmatch("(a*)(b*)", w) is not None and w.count("a") == w.count("b"),
    "Paréntesis balanceados": balanceada,
    "Palíndromos": lambda w: w == w[::-1],
    "Igual número de a y b": lambda w: w.count("a") == w.count("b"),
    "Expresiones aritméticas": expresion,
}


# ---------------------------------------------------------------------------
# Lectura de gramáticas
# ---------------------------------------------------------------------------

def test_leer_gramatica():
    g = leer_gramatica("S -> aSb | λ\nS → ab\n# comentario\nA -> [q0,Z,q1]c")
    assert g.inicial == "S" and g.variables == ["S", "A", "[q0,Z,q1]"]
    assert [p.texto() for p in g.de("S")] == ["S → aSb", "S → λ", "S → ab"]
    assert g.terminales == ["a", "b", "c"]
    assert simbolos("a [p,X,q] B λ") == ("a", "[p,X,q]", "B")
    assert es_variable("S") and es_variable("[p,X,q]") and not es_variable("a")


@pytest.mark.parametrize("texto,mensaje", [
    ("SA -> a", "una sola variable"),
    ("a -> b", "una sola variable"),
    ("S a", "flecha"),
    ("", "no tiene producciones"),
    ("S -> [abc", "corchete"),
])
def test_gramaticas_invalidas(texto, mensaje):
    with pytest.raises(ErrorGramatica, match=mensaje):
        leer_gramatica(texto)


def test_simbolos_inutiles():
    g = leer_gramatica("S -> AB | a\nA -> aA\nB -> b\nC -> c")
    s = g.simplificada()
    assert [p.texto() for p in s.producciones] == ["S → a"]


# ---------------------------------------------------------------------------
# Analizador
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("titulo", list(ejemplos_gramatica.EJEMPLOS))
def test_el_analizador_reconoce_exactamente_el_lenguaje(titulo):
    g = ejemplos_gramatica.EJEMPLOS[titulo]()
    n = 8 if len(g.terminales) == 2 else 4
    for w in cadenas(g.terminales, n):
        assert genera(g, w) == DEFINICIONES[titulo](w), (titulo, w)


@pytest.mark.parametrize("titulo", list(ejemplos_gramatica.EJEMPLOS))
def test_la_derivacion_es_por_la_izquierda_y_termina_en_la_cadena(titulo):
    g = ejemplos_gramatica.EJEMPLOS[titulo]()
    for w in cadenas(g.terminales, 6 if len(g.terminales) == 2 else 3):
        r = analizar(g, w)
        if not r.aceptada:
            assert r.derivacion() == []
            continue
        pasos = r.derivacion()
        assert pasos[0][0] == g.inicial and pasos[-1] == (w or "λ", None)
        for (forma, prod), (siguiente, _) in zip(pasos, pasos[1:]):
            simbolos_forma = simbolos(forma)
            i = next(k for k, s in enumerate(simbolos_forma) if es_variable(s))   # variable de más a la izquierda
            assert simbolos_forma[i] == prod.izq
            esperado = simbolos_forma[:i] + prod.der + simbolos_forma[i + 1:]
            assert ("".join(esperado) or "λ") == siguiente


def test_lambda_y_simbolos_ajenos():
    g = ejemplos_gramatica.clase()
    assert analizar(g, "").aceptada and analizar(g, "λ").aceptada
    r = analizar(g, "abc")
    assert not r.aceptada and "c" in r.error


def test_gramatica_recursiva_por_la_izquierda_y_ciclos_unitarios():
    g = leer_gramatica("S -> S a | A\nA -> B | b\nB -> A | λ")
    for w in cadenas(["a", "b"], 5):
        assert genera(g, w) == (re.fullmatch("b?a*", w) is not None), w


# ---------------------------------------------------------------------------
# Gramática → autómata de pila
# ---------------------------------------------------------------------------

def test_conversion_del_ejemplo_de_clase():
    c = gic_a_ap(ejemplos_gramatica.clase())
    filas = [(p.numero, p.tipo, p.transicion.texto()) for p in c.pasos]
    assert filas == [
        (1, INICIAL, "q0, λ, Z / SZ -> q1"),
        (2, PRODUCCION, "q1, λ, S / aSb -> q1"),
        (3, PRODUCCION, "q1, λ, S / λ -> q1"),
        (4, LECTURA, "q1, a, a / λ -> q1"),
        (5, LECTURA, "q1, b, b / λ -> q1"),
        (6, SALIDA, "q1, λ, Z / Z -> q2"),
    ]
    a = c.automata
    assert a.criterio == FINAL and a.aceptacion == {"q2"} and a.inicial == "q0"
    assert [p.produccion.texto() for p in c.pasos if p.tipo == PRODUCCION] == ["S → aSb", "S → λ"]


def test_los_tres_modelos_del_ejemplo_de_clase():
    g = ejemplos_gramatica.clase()
    convertido = gic_a_ap(g).automata
    original = ejemplos_gramatica.ap_clase()
    for w in ["", "ab", "aabb"]:
        assert genera(g, w) and acepta(convertido, w) and acepta(original, w), w
    for w in ["abab", "aabbab"]:
        assert not genera(g, w) and not acepta(convertido, w) and not acepta(original, w), w


def test_fondo_distinto_si_la_gramatica_usa_z():
    c = gic_a_ap(leer_gramatica("S -> aZ | λ\nZ -> b"))
    assert c.automata.simbolo_inicial != "Z" and c.pasos[0].transicion.saca == c.automata.simbolo_inicial


def test_variables_largas_se_representan_con_un_simbolo_de_pila():
    g = leer_gramatica("S -> [x]b\n[x] -> a | λ")
    c = gic_a_ap(g)
    assert len(c.en_pila["[x]"]) == 1
    assert all(acepta(c.automata, w) == genera(g, w) for w in cadenas(["a", "b"], 3))


@pytest.mark.parametrize("titulo", list(ejemplos_gramatica.EJEMPLOS))
def test_gramatica_y_automata_convertido_coinciden(titulo):
    g = ejemplos_gramatica.EJEMPLOS[titulo]()
    a = gic_a_ap(g).automata
    n = 6 if len(g.terminales) == 2 else 2
    for w in cadenas(g.terminales, n):
        esperado = ACEPTA if genera(g, w) else RECHAZA
        obtenido = resultado_pila(a, w)
        assert obtenido in (esperado, INCONCLUSO), (titulo, w)
        if esperado == ACEPTA:
            assert obtenido == ACEPTA, (titulo, w)      # si se acepta, la búsqueda en anchura lo encuentra


# ---------------------------------------------------------------------------
# Reporte por cadena
# ---------------------------------------------------------------------------

def test_reporte_coinciden_discrepancia_e_inconcluso():
    g = ejemplos_gramatica.clase()
    c = comparar(["λ", "ab", "abab"], g, [("convertido", gic_a_ap(g).automata), ("n ≥ 1", ejemplos_pila.anbn())])
    assert [f.veredicto for f in c.filas] == ["discrepancia", "coinciden", "coinciden"]
    assert c.filas[0].resultados == (ACEPTA, ACEPTA, RECHAZA)
    assert "NO son equivalentes" in c.conclusion
    texto = c.reporte()
    assert "| λ | acepta | acepta | rechaza | discrepancia |" in texto

    e = ejemplos_gramatica.expresiones()
    r = comparar(["i+i", "i+"], e, [("AP", gic_a_ap(e).automata)])
    assert [f.veredicto for f in r.filas] == ["coinciden", "inconcluso"]
    assert r.filas[1].resultados == (RECHAZA, INCONCLUSO)
    assert r.cuenta("discrepancia") == 0 and "límite" in r.conclusion


# ---------------------------------------------------------------------------
# Autómata de pila → gramática (conversión inversa)
# ---------------------------------------------------------------------------

AUTOMATAS = ejemplos_pila.todos() + [ejemplos_gramatica.ap_clase()]


@pytest.mark.parametrize("a", AUTOMATAS, ids=lambda a: a.nombre)
def test_normalizacion_conserva_el_lenguaje(a):
    b, notas = normalizar(a)
    assert b.criterio == VACIA and all(len(t.saca) == 1 for t in b.transiciones)
    assert ("estado final" in notas[0]) == (a.criterio == FINAL)
    for w in cadenas(a.alfabeto, 6 if len(a.alfabeto) == 2 else 4):
        assert acepta(b, w) == acepta(a, w), (a.nombre, w)


@pytest.mark.parametrize("a", AUTOMATAS, ids=lambda a: a.nombre)
def test_la_gramatica_de_las_triplas_genera_el_mismo_lenguaje(a):
    c = ap_a_gic(a)
    g = c.gramatica
    assert g.inicial == "S" and c.total_producciones >= len(g.producciones)
    assert all(es_variable(v) for v in g.variables)
    for w in cadenas(a.alfabeto, 6 if len(a.alfabeto) == 2 else 4):
        assert genera(g, w) == acepta(a, w), (a.nombre, w)


def test_aportes_de_cada_transicion():
    c = ap_a_gic(ejemplos_pila.parentesis())       # ya acepta por pila vacía: no se agregan estados
    assert "ya acepta por pila vacía" in c.notas[0]
    n, t, prods = c.aportes[0]
    assert t.texto() == "q, (, Z / PZ -> q"
    assert [p.texto() for p in prods] == ["[q,Z,q] → ([q,P,q][q,Z,q]"]


# ---------------------------------------------------------------------------
# Archivos
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("g", ejemplos_gramatica.todos(), ids=lambda g: g.nombre)
def test_jff_de_gramatica_ida_y_vuelta(g):
    h = leer_jff_gramatica(escribir_jff_gramatica(g))
    assert h.inicial == "S" and h.producciones == g.producciones


def test_para_jflap_renombra_el_inicial_y_las_variables_largas():
    g = leer_gramatica("E -> E+[t] | [t]\n[t] -> S | i\nS -> x")
    h, mapa = para_jflap(g)
    assert h.inicial == "S" and mapa["E"] == "S" and mapa["S"] == "E"
    assert all(len(v) == 1 for v in h.variables)
    assert all(genera(g, w) == genera(h, w) for w in cadenas(["i", "x", "+"], 3))


def test_jff_de_gramatica_invalido():
    with pytest.raises(ErrorFormato, match="grammar"):
        leer_jff_gramatica("<structure><type>pda</type></structure>")
    with pytest.raises(ErrorFormato, match="una sola variable"):
        leer_jff_gramatica("<structure><type>grammar</type><production><left>AB</left><right>a</right>"
                           "</production></structure>")


# ---------------------------------------------------------------------------
# Comparación con JFLAP
# ---------------------------------------------------------------------------

ARCHIVOS_JFLAP = sorted(CARPETA.rglob("*.jflap.txt"))


def leer_resultados(ruta: Path):
    casos = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if linea and not linea.startswith("#"):
            w, g, a = linea.split("\t")
            casos.append(("" if w == "λ" else w, g, a))
    return casos


def test_hay_resultados_de_jflap():
    assert len([p for p in ARCHIVOS_JFLAP if p.parent == CARPETA]) == len(ejemplos_gramatica.EJEMPLOS)
    assert len([p for p in ARCHIVOS_JFLAP if p.parent.name == "inversa"]) == len(ejemplos_pila.EJEMPLOS)


@pytest.mark.parametrize("ruta", ARCHIVOS_JFLAP, ids=lambda p: f"{p.parent.name}/{p.name}")
def test_mismo_resultado_que_jflap(ruta):
    base = ruta.name.replace(".jflap.txt", "")
    g = leer_jff_gramatica(ruta.with_name(base + ".gramatica.jff").read_text(encoding="utf-8"))
    propio = gic_a_ap(g).automata
    de_jflap = leer_jff_pila(ruta.with_name(base + ".ap-jflap.jff").read_text(encoding="utf-8"))
    for w, en_gramatica, en_automata in leer_resultados(ruta):
        # El analizador de JFLAP decidió todas las cadenas; el de Earley debe coincidir.
        assert en_gramatica in (ACEPTA, RECHAZA)
        assert (ACEPTA if genera(g, w) else RECHAZA) == en_gramatica, (ruta.name, w)
        # Autómatas: si los dos resultados son concluyentes deben coincidir.
        for nuestro in (resultado_pila(propio, w), resultado_pila(de_jflap, w)):
            if nuestro != INCONCLUSO and en_automata != "limite":
                assert nuestro == en_automata, (ruta.name, w)


@pytest.mark.parametrize("titulo", list(ejemplos_pila.EJEMPLOS))
def test_gramaticas_de_la_conversion_inversa_en_jflap(titulo):
    """La gramática exportada a JFLAP desde cada autómata de la Práctica 6 da lo mismo que el autómata."""
    a = ejemplos_pila.EJEMPLOS[titulo]()
    ruta = CARPETA / "inversa" / f"{nombre_archivo(titulo)}.jflap.txt"
    for w, en_gramatica, _ in leer_resultados(ruta):
        assert (en_gramatica == ACEPTA) == acepta(a, w), (titulo, w)
