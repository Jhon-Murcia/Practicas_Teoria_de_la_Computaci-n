"""Pruebas de la Práctica 8: máquinas de Turing y máquina universal.

* Validación de la definición y de las transiciones.
* Cinta que crece por los dos lados y descripciones instantáneas.
* Aceptación, rechazo e inconcluso (una máquina que nunca se detiene).
* Mismos resultados que JFLAP: los ``.jflap.txt`` de ``automatas/practica8/``
  se obtuvieron con JFLAP 7.1 (``herramientas/jflap/ResultadosTuringJFLAP.java``).
* Máquina universal: con sólo el código binario da el mismo resultado que la
  simulación directa.
"""

import itertools
import re
from pathlib import Path

import pytest

from core import ejemplos_turing
from core.turing import (ACEPTA, INCONCLUSO, RECHAZA, ErrorTuring, desde_texto, leer_transicion, reporte,
                         reporte_markdown, simular)
from core.universal import (ErrorCodigo, cinta_decodificada, codificar, codificar_maquina, decodificar, ejecutar,
                            leer_codigo)
from formatos.jff import ErrorFormato
from formatos.turing_fmt import escribir_jff_turing, leer_jff_turing

CARPETA = Path(__file__).resolve().parents[1] / "automatas" / "practica8"


def cadenas(alfabeto, n):
    return ["".join(p) for k in range(n + 1) for p in itertools.product(alfabeto, repeat=k)]


# ---------------------------------------------------------------------------
# Definición y validación
# ---------------------------------------------------------------------------

def test_leer_transicion():
    t = leer_transicion("q0, a > q1, X, R")
    assert (t.origen, t.lee, t.destino, t.escribe, t.mueve) == ("q0", "a", "q1", "X", "R")
    assert leer_transicion("q3,B>q4,B,l").mueve == "L"
    assert t.etiqueta == "a → X, R"


@pytest.mark.parametrize("linea", ["q0 a > q1, X, R", "q0, a > q1, X", "q0, a > q1, X, S", "q0, ab > q1, X, R"])
def test_transiciones_mal_escritas(linea):
    with pytest.raises(ErrorTuring):
        leer_transicion(linea)


@pytest.mark.parametrize("campos,mensaje", [
    (("q0", "a B", "a B", "B", "q0", "", ""), "no puede pertenecer al alfabeto de entrada"),
    (("q0 q1", "a", "a B", "B", "q0", "", "q0, a > q1, Y, R"), "no pertenece al alfabeto de cinta"),
    (("q0 q1", "a", "a B", "B", "q0", "", "q0, a > q1, a, R\nq0, a > q0, a, L"), "determinista"),
    (("q0", "a", "a B", "BB", "q0", "", ""), "un solo carácter"),
    (("q0", "a", "a B", "B", "q9", "", ""), "estado inicial"),
    (("q0", "a", "a B", "B", "q0", "qf", ""), "aceptación"),
])
def test_validacion(campos, mensaje):
    with pytest.raises(ErrorTuring, match=mensaje):
        desde_texto(*campos)


def test_el_blanco_y_sigma_se_agregan_a_gamma():
    m = desde_texto("q0", "a b", "X", "B", "q0", "", "")
    assert m.alfabeto_cinta == ["X", "a", "b", "B"]


def test_tabla_de_transiciones():
    m = ejemplos_turing.suma_unaria()
    tabla = m.tabla()
    assert tabla[0] == ["δ", "1", "+", "B"]
    assert tabla[1] == ["→q0", "(q0, 1, R)", "(q1, 1, R)", "—"]
    assert tabla[-1][0] == "*qf"


# ---------------------------------------------------------------------------
# Simulación
# ---------------------------------------------------------------------------

def test_descripciones_instantaneas():
    m = ejemplos_turing.anbncn()
    r = simular(m, "abc")
    assert [p.cinta.descripcion(p.estado, m.blanco) for p in r.pasos] == [
        "q0 abc", "X q1 bc", "XY q2 c", "X q3 YZ", "q3 XYZ", "X q0 YZ", "XY q4 Z", "XYZ q4 B", "XYZB q5 B"]
    assert r.resultado == ACEPTA and r.numero_pasos == 8
    assert r.pasos[1].operacion() == "lee a, escribe X, mueve a la derecha"


def test_la_cinta_crece_por_la_izquierda():
    m = ejemplos_turing.incremento_binario()
    r = simular(m, "111")
    assert r.final.cinta.contenido(m.blanco) == "1000"
    assert r.final.cinta.origen < 0                  # se agregaron celdas a la izquierda de la entrada
    origenes = [p.cinta.origen for p in r.pasos]
    assert origenes == sorted(origenes, reverse=True) and min(origenes) == -2


def test_la_cinta_crece_por_la_derecha():
    r = simular(ejemplos_turing.nunca_se_detiene(), "ab", 20)
    tamanos = [len(p.cinta.celdas) for p in r.pasos]
    assert tamanos[0] == 2 and tamanos[-1] == 21 and r.final.cinta.origen == 0


def test_descripcion_compacta_de_rachas_de_blancos():
    r = simular(ejemplos_turing.nunca_se_detiene(), "ab", 30)
    p = r.final
    assert p.cinta.descripcion(p.estado, "B") == "ab" + "B" * 28 + " q0 B"
    assert p.cinta.descripcion(p.estado, "B", 8) == "ab[28×B] q0 B"


def test_cadena_vacia_empieza_sobre_un_blanco():
    m = ejemplos_turing.anbncn()
    r = simular(m, "")
    assert r.pasos[0].cinta.celdas == ("B",) and r.resultado == ACEPTA


def test_maquina_que_nunca_se_detiene_es_inconclusa():
    m = ejemplos_turing.nunca_se_detiene()
    for limite in (10, 100, 1000):
        r = simular(m, "ab", limite)
        assert r.resultado == INCONCLUSO and r.numero_pasos == limite
        assert "no se ha detenido" in r.explicacion(m)


def test_rechazo_al_detenerse_fuera_de_la_aceptacion():
    m = ejemplos_turing.palindromos()
    r = simular(m, "ab")
    assert r.resultado == RECHAZA and "no es de aceptación" in r.explicacion(m)


def test_simbolo_fuera_de_sigma():
    r = simular(ejemplos_turing.palindromos(), "abc")
    assert r.resultado == RECHAZA and r.error


@pytest.mark.parametrize("titulo,definicion,n", [
    ("aⁿbⁿcⁿ", lambda w: re.fullmatch("a*b*c*", w) is not None and w.count("a") == w.count("b") == w.count("c"), 7),
    ("Palíndromos", lambda w: w == w[::-1], 9),
])
def test_reconocen_exactamente_su_lenguaje_y_siempre_se_detienen(titulo, definicion, n):
    m = ejemplos_turing.EJEMPLOS[titulo]()
    for w in cadenas(m.alfabeto_entrada, n):
        r = simular(m, w, 10000)
        assert r.resultado != INCONCLUSO, (titulo, w)
        assert (r.resultado == ACEPTA) == definicion(w), (titulo, w)


def test_funciones():
    suma = ejemplos_turing.suma_unaria()
    for x, y in itertools.product(range(5), repeat=2):
        r = simular(suma, "1" * x + "+" + "1" * y)
        assert r.resultado == ACEPTA and r.final.cinta.contenido("B") == "1" * (x + y)
    inc = ejemplos_turing.incremento_binario()
    for n in range(64):
        r = simular(inc, bin(n)[2:])
        assert r.resultado == ACEPTA and r.final.cinta.contenido("B") == bin(n + 1)[2:]


def test_reporte_de_varias_cadenas():
    m = ejemplos_turing.palindromos()
    filas = reporte(m, ["aba", "ab", "λ"], 100)
    assert [(f.cadena, f.resultado) for f in filas] == [("aba", ACEPTA), ("ab", RECHAZA), ("", ACEPTA)]
    assert all(f.pasos > 0 for f in filas)
    texto = reporte_markdown(m, filas, 100)
    assert "| aba | acepta |" in texto and "Límite de pasos: 100" in texto
    inf = reporte(ejemplos_turing.nunca_se_detiene(), ["a"], 50)[0]
    assert inf.resultado == INCONCLUSO and inf.pasos == 50


# ---------------------------------------------------------------------------
# Comparación con JFLAP
# ---------------------------------------------------------------------------

ARCHIVOS_JFLAP = sorted(CARPETA.glob("*.jflap.txt"))


def test_hay_resultados_de_jflap_para_cada_maquina():
    assert len(ARCHIVOS_JFLAP) == len(ejemplos_turing.EJEMPLOS)


@pytest.mark.parametrize("ruta", ARCHIVOS_JFLAP, ids=lambda p: p.name)
def test_mismo_resultado_pasos_y_cinta_que_jflap(ruta):
    m = leer_jff_turing(ruta.with_name(ruta.name.replace(".jflap.txt", ".jff")).read_text(encoding="utf-8"))
    casos = [linea.split("\t") for linea in ruta.read_text(encoding="utf-8").splitlines()
             if linea and not linea.startswith("#")]
    assert casos
    for w, esperado, pasos, cinta in casos:
        w = "" if w == "λ" else w
        r = simular(m, w, 1000)
        obtenido = "limite" if r.resultado == INCONCLUSO else r.resultado
        assert (obtenido, r.numero_pasos, r.final.cinta.contenido(m.blanco) or "λ") == \
               (esperado, int(pasos), cinta), (ruta.name, w)


# ---------------------------------------------------------------------------
# Archivos .jff
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("m", ejemplos_turing.todos(), ids=lambda m: m.nombre)
def test_jff_ida_y_vuelta(m):
    n = leer_jff_turing(escribir_jff_turing(m))
    assert n.transiciones == m.transiciones and n.inicial == m.inicial and n.aceptacion == m.aceptacion
    assert n.alfabeto_entrada == sorted(m.alfabeto_entrada) and set(n.alfabeto_cinta) == set(m.alfabeto_cinta)


JFF_CON_S = """<structure><type>turing</type><automaton>
<state id="0" name="q0"><initial/></state><state id="1" name="q1"><final/></state>
<transition><from>0</from><to>1</to><read>a</read><write>b</write><move>S</move></transition>
<transition><from>1</from><to>1</to><read>b</read><write>c</write><move>R</move></transition>
</automaton></structure>"""


def test_movimiento_s_se_cambia_por_r_y_l():
    notas = []
    m = leer_jff_turing(JFF_CON_S, notas=notas)
    assert all(t.mueve in ("L", "R") for t in m.transiciones.values())
    assert "movimiento S" in notas[0]
    r = simular(m, "a")
    # Con S: a se cambia por b sin moverse; luego q1 lee esa b, escribe c y avanza.
    assert r.final.cinta.contenido(m.blanco) == "c" and r.final.estado == "q1" and r.resultado == ACEPTA


def test_archivos_jff_invalidos():
    with pytest.raises(ErrorFormato, match="turing"):
        leer_jff_turing("<structure><type>fa</type></structure>")
    with pytest.raises(ErrorFormato, match="2 cintas"):
        leer_jff_turing("<structure><type>turing</type><tapes>2</tapes></structure>")


# ---------------------------------------------------------------------------
# Máquina universal
# ---------------------------------------------------------------------------

def test_codigo_de_una_transicion():
    m = desde_texto("q0 q1", "a", "a B", "B", "q0", "q1", "q0, a > q1, B, R")
    codigo, n = codificar_maquina(m)
    # q0 = q1 del código, a = X2, q1 = q2, B = X1, R = D2  →  0 1 00 1 00 1 0 1 00
    assert codigo == "0100100101" + "00" + "111" + "00"
    assert codificar(m, "aa") == codigo + "111" + "00100"


@pytest.mark.parametrize("m", ejemplos_turing.todos(), ids=lambda m: m.nombre)
def test_la_universal_simula_igual_que_la_maquina(m):
    _, numeracion = codificar_maquina(m)
    for w in cadenas(m.alfabeto_entrada, 4):
        directa = simular(m, w, 300)
        universal = ejecutar(codificar(m, w), 300)
        assert universal.resultado == directa.resultado, (m.nombre, w)
        assert universal.numero_pasos == directa.numero_pasos, (m.nombre, w)
        assert cinta_decodificada(universal.pasos[-1], numeracion) == directa.final.cinta.contenido(m.blanco)


def test_decodificar_devuelve_una_maquina_equivalente():
    m = ejemplos_turing.palindromos()
    for w in ["", "abba", "abab"]:
        decodificada, entrada = decodificar(codificar(m, w))
        assert simular(decodificada, entrada).resultado == simular(m, w).resultado


def _t(*bloques):
    return "1".join("0" * b for b in bloques)


@pytest.mark.parametrize("codigo,mensaje", [
    ("01001001010", "tres partes"),
    ("0102111111", "ceros y unos"),
    (_t(1, 2, 2, 1) + "111" + "00" + "111", "transición"),                              # faltan bloques
    (_t(1, 1, 1, 1, 2) + "11" + _t(1, 1, 2, 1, 2) + "111" + "111", "determinista"),    # dos para (q1, X1)
])
def test_codigos_invalidos(codigo, mensaje):
    with pytest.raises(ErrorCodigo, match=mensaje):
        leer_codigo(codigo)


def test_universal_inconclusa():
    r = ejecutar(codificar(ejemplos_turing.nunca_se_detiene(), "a"), 40)
    assert r.resultado == INCONCLUSO and r.numero_pasos == 40
