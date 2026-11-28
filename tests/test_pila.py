"""Pruebas de los autómatas de pila (Práctica 6, ejercicio 2.3).

* Operaciones de pila: apilar, desapilar, reemplazar y no tocar la pila.
* Transiciones λ: se toman sin consumir entrada y no se cuelgan en ciclos.
* Aceptación y rechazo con los dos criterios, comparados con una definición
  independiente de cada lenguaje.
* Comparación con JFLAP: los ``.jflap.txt`` de ``automatas/practica6/`` se
  obtuvieron con el simulador de JFLAP 7.1
  (``herramientas/jflap/ResultadosJFLAP.java``); el programa debe dar el mismo
  resultado en cada cadena.
"""

import itertools
import math
import re
from pathlib import Path

import pytest

from core import ejemplos_pila
from core.pila import (FINAL, VACIA, AutomataPila, ErrorPila, TransicionPila, acepta, aplicables, aplicar,
                       cuadros, desde_texto, grafo, leer_transicion, simular, transiciones_texto)
from formatos.jff import ErrorFormato
from formatos.pila_fmt import cargar_pila, escribir_jff_pila, escribir_json_pila, leer_jff_pila, leer_json_pila
from ui.geometria import RADIO

CARPETA = Path(__file__).resolve().parents[1] / "automatas" / "practica6"


def cadenas(alfabeto, n):
    return ["".join(p) for k in range(n + 1) for p in itertools.product(alfabeto, repeat=k)]


def balanceada(w: str) -> bool:
    nivel = 0
    for c in w:
        nivel += 1 if c == "(" else -1
        if nivel < 0:
            return False
    return nivel == 0


DEFINICIONES = {
    "aⁿbⁿ (Anexo 1)": lambda w: re.fullmatch(r"(a+)(b+)", w) is not None and w.count("a") == w.count("b"),
    "w c wᴿ": lambda w: w.count("c") == 1 and w.split("c")[0] == w.split("c")[1][::-1],
    "w wᴿ": lambda w: "c" not in w and len(w) % 2 == 0 and w == w[::-1],
    "Paréntesis balanceados": balanceada,
    "Igual número de a y b": lambda w: w.count("a") == w.count("b"),
}


# ---------------------------------------------------------------------------
# Operaciones de pila
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("saca,mete,pila,esperada,operacion", [
    ("X", "YX", "X", "YX", "apila Y"),          # apilar sobre el tope
    ("Y", "", "YYX", "YX", "desapila Y"),        # desapilar
    ("X", "X", "X", "X", "no cambia la pila"),   # nop
    ("", "A", "Z", "AZ", "apila A"),             # no retira nada: sirve con cualquier tope
    ("A", "B", "AZ", "BZ", "cambia A por B"),    # reemplazar
    ("AB", "", "ABZ", "Z", "desapila AB"),       # retirar dos símbolos
    ("Z", "", "Z", "", "desapila Z"),            # vaciar la pila
])
def test_operaciones_de_pila(saca, mete, pila, esperada, operacion):
    t = TransicionPila("p", "a", saca, mete, "q")
    assert aplicar(t, pila) == esperada
    assert t.operacion() == operacion


def test_no_se_puede_sacar_lo_que_no_esta_en_el_tope():
    with pytest.raises(ErrorPila):
        aplicar(TransicionPila("p", "a", "Y", "", "q"), "XY")


def test_transiciones_aplicables_miran_entrada_y_tope():
    a = ejemplos_pila.anbn()
    assert {t.etiqueta for t in aplicables(a, "q0", "ab", "X")} == {"a, X / YX"}
    assert {t.etiqueta for t in aplicables(a, "q0", "b", "YX")} == {"b, Y / λ"}
    assert aplicables(a, "q0", "b", "X") == []
    assert {t.etiqueta for t in aplicables(a, "q1", "", "X")} == {"λ, X / X"}


# ---------------------------------------------------------------------------
# Definición escrita por el usuario
# ---------------------------------------------------------------------------

def test_leer_transicion_con_lambda():
    t = leer_transicion("q0, λ, Z / lambda -> q1")
    assert (t.origen, t.lee, t.saca, t.mete, t.destino) == ("q0", "", "Z", "", "q1")
    assert t.etiqueta == "λ, Z / λ"
    assert leer_transicion("p, (, P / PP -> p").lee == "("


@pytest.mark.parametrize("linea", ["q0 a Z / AZ -> q0", "q0, ab, Z / AZ -> q0", "q0, a, Z / AZ q0"])
def test_transiciones_mal_escritas(linea):
    with pytest.raises(ErrorPila):
        leer_transicion(linea)


def test_desde_texto_y_vuelta():
    original = ejemplos_pila.wcwr()
    a = desde_texto(" ".join(original.estados), "q0", "q2", "Z", FINAL, transiciones_texto(original))
    assert a.transiciones == original.transiciones and a.aceptacion == {"q2"}
    with pytest.raises(ErrorPila, match="Línea 2"):
        desde_texto("q0", "q0", "", "Z", FINAL, "q0, a, Z / AZ -> q0\nmal")
    with pytest.raises(ErrorPila, match="símbolo inicial"):
        desde_texto("q0", "q0", "", "ZZ", FINAL, "")


def test_alfabetos_y_determinismo():
    a = ejemplos_pila.anbn()
    assert a.alfabeto == ["a", "b"] and a.alfabeto_pila == ["X", "Y"]
    assert ejemplos_pila.wcwr().es_determinista()
    assert not ejemplos_pila.wwr().es_determinista()


# ---------------------------------------------------------------------------
# Simulación
# ---------------------------------------------------------------------------

def test_recorrido_del_anexo_1():
    """La tabla del Anexo 1 de la práctica: aabb en aⁿbⁿ (tope a la derecha)."""
    r = simular(ejemplos_pila.anbn(), "aabb")
    filas = [(c.estado, c.pendiente or "λ", c.pila_visible) for c in cuadros(r)]
    assert filas == [("q0", "aabb", "X"), ("q0", "abb", "XY"), ("q0", "bb", "XYY"),
                     ("q1", "b", "XY"), ("q1", "λ", "X"), ("q2", "λ", "X")]
    assert r.aceptada and cuadros(r)[-1].veredicto is True


def test_la_transicion_lambda_no_consume_entrada():
    r = simular(ejemplos_pila.anbn(), "ab")
    ultimo, penultimo = cuadros(r)[-1], cuadros(r)[-2]
    assert ultimo.transicion.lee == "" and ultimo.pendiente == penultimo.pendiente == ""
    assert ultimo.pila == penultimo.pila and ultimo.estado == "q2"


def test_no_determinismo_distingue_configuraciones():
    r = simular(ejemplos_pila.wwr(), "abba")
    assert r.aceptada
    claves = [(c.estado, c.pos, c.pila) for c in r.configuraciones]
    assert len(claves) == len(set(claves))          # cada configuración aparece una sola vez
    # En algún nivel hay varias configuraciones a la vez (los recorridos que se abren con λ).
    assert max(len(n) for n in r.niveles) > 1
    assert [c.estado for c in r.recorrido] == ["q0", "q0", "q0", "q1", "q1", "q1", "q2"]


def test_cada_paso_del_recorrido_es_una_transicion_valida():
    for a in ejemplos_pila.todos():
        for w in cadenas(a.alfabeto, 5 if len(a.alfabeto) == 2 else 3):
            r = simular(a, w)
            lista = cuadros(r)
            assert lista[0].estado == a.inicial and lista[0].pila == a.simbolo_inicial
            for antes, despues in zip(lista, lista[1:]):
                t = despues.transicion
                assert t in aplicables(a, antes.estado, antes.pendiente, antes.pila)
                assert despues.estado == t.destino and despues.pila == aplicar(t, antes.pila)
                assert despues.leido == antes.leido + t.lee
            assert all(c.veredicto is None for c in lista[:-1])
            assert lista[-1].veredicto == r.aceptada


@pytest.mark.parametrize("titulo", list(ejemplos_pila.EJEMPLOS))
def test_acepta_exactamente_el_lenguaje(titulo):
    a = ejemplos_pila.EJEMPLOS[titulo]()
    for w in cadenas(a.alfabeto, 8 if len(a.alfabeto) == 2 else 5):
        assert acepta(a, w) == DEFINICIONES[titulo](w), (titulo, w)


def test_criterios_de_aceptacion():
    p = ejemplos_pila.parentesis()                 # acepta por pila vacía y no tiene estados finales
    assert acepta(p, "(())", VACIA) and not acepta(p, "(())", FINAL)
    a = ejemplos_pila.anbn()                       # acepta por estado final y nunca vacía la pila
    assert acepta(a, "ab", FINAL) and not acepta(a, "ab", VACIA)


def test_no_acepta_sin_consumir_toda_la_cadena():
    p = ejemplos_pila.parentesis()
    r = simular(p, "())")
    assert not r.aceptada and r.recorrido[-1].pila == ""   # la pila se vació pero sobra entrada


def test_ciclo_lambda_que_apila_sin_fin_termina():
    a = desde_texto("q", "q", "q", "Z", FINAL, "q, λ, λ / A -> q\nq, a, A / λ -> q")
    r = simular(a, "aaa")
    assert r.aceptada                              # el ciclo no impide encontrar la aceptación
    b = desde_texto("q f", "q", "f", "Z", FINAL, "q, λ, λ / A -> q")
    r = simular(b, "")
    assert not r.aceptada and r.limite and "límite" in r.explicacion(b)


def test_simbolo_fuera_del_alfabeto():
    r = simular(ejemplos_pila.anbn(), "abc")
    assert not r.aceptada and "Σ" in r.error and cuadros(r)[-1].veredicto is False


# ---------------------------------------------------------------------------
# Comparación con JFLAP
# ---------------------------------------------------------------------------

ARCHIVOS_JFLAP = sorted(CARPETA.glob("*.jflap.txt"))


def leer_resultados(ruta: Path):
    criterio, casos = FINAL, []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if linea.startswith("# Criterio"):
            criterio = VACIA if "vacía" in linea else FINAL
        elif linea and not linea.startswith("#"):
            w, resultado = linea.split("\t")
            casos.append(("" if w == "λ" else w, resultado))
    return criterio, casos


def test_hay_resultados_de_jflap_para_cada_ejemplo():
    assert len(ARCHIVOS_JFLAP) == len(ejemplos_pila.EJEMPLOS)


@pytest.mark.parametrize("ruta", ARCHIVOS_JFLAP, ids=lambda p: p.name)
def test_mismo_resultado_que_jflap(ruta):
    jff = ruta.with_name(ruta.name.replace(".jflap.txt", ".jff"))
    a = leer_jff_pila(jff.read_text(encoding="utf-8"))
    criterio, casos = leer_resultados(ruta)
    assert len(casos) > 300 and all(r in ("acepta", "rechaza") for _, r in casos)
    for w, resultado in casos:
        assert acepta(a, w, criterio) == (resultado == "acepta"), (ruta.name, w)


# ---------------------------------------------------------------------------
# Archivos y dibujo
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("a", ejemplos_pila.todos(), ids=lambda a: a.nombre)
def test_json_ida_y_vuelta(a):
    b = leer_json_pila(escribir_json_pila(a))
    assert (b.estados, b.inicial, b.aceptacion, b.transiciones, b.simbolo_inicial, b.criterio) == \
           (a.estados, a.inicial, a.aceptacion, a.transiciones, a.simbolo_inicial, a.criterio)
    assert escribir_json_pila(b) == escribir_json_pila(a)


@pytest.mark.parametrize("a", ejemplos_pila.todos(), ids=lambda a: a.nombre)
def test_jff_conserva_el_lenguaje(a):
    """JFLAP empieza con Z: si el símbolo inicial es otro, se agrega un estado que lo cambia."""
    b = leer_jff_pila(escribir_jff_pila(a))
    assert b.simbolo_inicial == "Z"
    if a.simbolo_inicial != "Z":
        assert len(b.estados) == len(a.estados) + 1
    for w in cadenas(a.alfabeto, 6 if len(a.alfabeto) == 2 else 4):
        assert acepta(b, w, a.criterio) == acepta(a, w), (a.nombre, w)


def test_archivos_de_la_carpeta_coinciden_con_los_ejemplos():
    for a in ejemplos_pila.todos():
        nombres = {p.name for p in CARPETA.glob("*.json")}
        assert any(leer_json_pila((CARPETA / n).read_text(encoding="utf-8")).transiciones == a.transiciones
                   for n in nombres), a.nombre


def test_archivos_invalidos():
    with pytest.raises(ErrorFormato, match="pda"):
        leer_jff_pila("<structure><type>fa</type></structure>")
    with pytest.raises(ErrorFormato):
        leer_json_pila('{"tipo": "otro"}')
    with pytest.raises(ErrorFormato):
        cargar_pila("x.xml", b"")


@pytest.mark.parametrize("a", ejemplos_pila.todos(), ids=lambda a: a.nombre)
def test_dibujo_posiciones_unicas_y_compartidas(a):
    g = grafo(a)
    assert g.posiciones is a.posiciones and set(g.posiciones) == set(a.estados)
    for (p, x), (q, y) in itertools.combinations(g.posiciones.items(), 2):
        assert math.dist(x, y) >= 2 * RADIO, (a.nombre, p, q)
    etiquetas = {s for (_, s) in g.transiciones}
    assert etiquetas == {t.etiqueta for t in a.transiciones}
