"""Pruebas de la Práctica 9: máquina de Turing universal de cuatro cintas.

* Simulador de varias cintas: movimientos L, R y S, cintas que crecen y la
  reconstrucción de cualquier paso desde las fotos guardadas.
* Los 18 casos (tres máquinas, seis entradas cada una): la decodificación de
  ⟨M, w⟩ reconstruye la máquina original y el resultado de la MTU, el de la
  simulación directa y el esperado coinciden.
* Comparación con JFLAP: ``automatas/practica9/mtu.jflap.txt`` tiene el
  resultado y los pasos de la MTU en JFLAP 7.1, y ``<máquina>.jflap.txt`` el de
  cada máquina corrida directamente.
* Rechazo de codificaciones mal formadas, con la posición del error.
"""

from pathlib import Path

import pytest

from core import ejemplos_turing
from core.ejemplos_mtu import CASOS, MAQUINAS
from core.multicinta import CADA, ErrorMulticinta, MaquinaMulticinta, TransicionK, simular_k
from core.mtu import ALFABETOS, bloques_a_simbolos, construir_mtu, ejecutar_mtu, fase
from core.turing import ACEPTA, INCONCLUSO, RECHAZA, simular
from core.universal import ErrorCodigo, codificar, codificar_maquina, decodificar, leer_codigo
from formatos.jff import ErrorFormato
from formatos.multicinta_fmt import escribir_jff_multicinta, leer_jff_multicinta

CARPETA = Path(__file__).resolve().parents[1] / "automatas" / "practica9"
MTU = construir_mtu()


# ---------------------------------------------------------------------------
# Simulador de varias cintas
# ---------------------------------------------------------------------------

def copiadora() -> MaquinaMulticinta:
    """Copia la entrada de la cinta 1 a la 2 y regresa la cabeza 2 al inicio (usa L, R y S)."""
    m = MaquinaMulticinta(cintas=2, alfabeto_entrada=["a", "b"], alfabeto_cinta=["a", "b", "B"], blanco="B")
    for s in "ab":
        m.agregar(TransicionK("c", (s, "B"), "c", (s, s), ("R", "R")))
        m.agregar(TransicionK("r", ("B", s), "r", ("B", s), ("S", "L")))
    m.agregar(TransicionK("c", ("B", "B"), "r", ("B", "B"), ("S", "L")))
    m.agregar(TransicionK("r", ("B", "B"), "f", ("B", "B"), ("S", "R")))
    m.inicial, m.aceptacion = "c", {"f"}
    return m


def test_simulador_de_varias_cintas():
    r = simular_k(copiadora(), "abba")
    assert r.resultado == ACEPTA
    c1, c2 = r.final.cintas
    assert c1.contenido("B") == c2.contenido("B") == "abba"
    assert c2.posicion == 0 and c1.posicion == 4
    assert c2.origen == -1          # la cabeza 2 pasó a la izquierda de la celda 0: la cinta creció


def test_reconstruccion_de_cualquier_paso():
    m = ejemplos_turing.nunca_se_detiene()
    # La misma máquina como una de una cinta en el simulador de varias cintas.
    k = MaquinaMulticinta(cintas=1, alfabeto_entrada=m.alfabeto_entrada, alfabeto_cinta=m.alfabeto_cinta,
                          blanco=m.blanco, inicial=m.inicial, aceptacion=set(m.aceptacion))
    for t in m.transiciones.values():
        k.agregar(TransicionK(t.origen, (t.lee,), t.destino, (t.escribe,), (t.mueve,)))
    limite = 3 * CADA + 37
    r = simular_k(k, "ab", limite)
    directo = simular(m, "ab", limite)
    assert r.resultado == INCONCLUSO and r.numero_pasos == limite
    for paso in (0, 1, CADA - 1, CADA, CADA + 5, 2 * CADA, limite - 1, limite):
        esperado = directo.pasos[paso]
        obtenido = r.configuracion(paso)
        assert obtenido.estado == esperado.estado
        assert obtenido.cintas[0].celdas == esperado.cinta.celdas and obtenido.cintas[0].cabeza == esperado.cinta.cabeza


def test_validacion_de_varias_cintas():
    m = copiadora()
    with pytest.raises(ErrorMulticinta, match="determinista"):
        m.agregar(TransicionK("c", ("a", "B"), "r", ("a", "a"), ("R", "R")))
    with pytest.raises(ErrorMulticinta, match="2 símbolos"):
        m.agregar(TransicionK("c", ("a",), "c", ("a",), ("R",)))
    m.agregar(TransicionK("x", ("a", "a"), "c", ("a", "a"), ("R", "Q")))
    with pytest.raises(ErrorMulticinta, match="L, R o S"):
        m.validar()


# ---------------------------------------------------------------------------
# La MTU
# ---------------------------------------------------------------------------

def test_la_mtu_es_una_maquina_de_turing_determinista_de_cuatro_cintas():
    assert MTU.cintas == 4 and MTU.inicial == "mide" and MTU.aceptacion == {"acepta"}
    for t in MTU.transiciones.values():
        for i in range(4):
            assert t.lee[i] in ALFABETOS[i] and t.escribe[i] in ALFABETOS[i]
    assert all(fase(MTU, q) for q in MTU.estados)        # cada estado explica qué hace


def test_el_jff_de_la_mtu_es_la_misma_maquina():
    texto = (CARPETA / "mtu.jff").read_text(encoding="utf-8")
    assert texto == escribir_jff_multicinta(construir_mtu())
    leida = leer_jff_multicinta(texto)
    assert leida.cintas == 4 and leida.transiciones == MTU.transiciones and leida.inicial == MTU.inicial


def _traducir(decodificada, numeracion):
    """Pone los nombres originales a la máquina decodificada (qi → estado, Xj → símbolo)."""
    estado = {f"q{i}": q for i, q in enumerate(numeracion.estados, start=1)}
    simbolo = {d: o for d, o in zip(decodificada.alfabeto_cinta, numeracion.simbolos)}
    transiciones = {(estado[t.origen], simbolo[t.lee]): (estado[t.destino], simbolo[t.escribe], t.mueve)
                    for t in decodificada.transiciones.values()}
    return transiciones, {estado[q] for q in decodificada.aceptacion}, estado[decodificada.inicial]


@pytest.mark.parametrize("caso", CASOS, ids=lambda c: f"{c.maquina}-{c.entrada or 'λ'}")
def test_los_18_casos(caso):
    m = MAQUINAS[caso.maquina]()
    codigo = codificar(m, caso.entrada)
    _, numeracion = codificar_maquina(m)
    # La decodificación reconstruye la máquina original y la entrada.
    decodificada, entrada = decodificar(codigo)
    transiciones, aceptacion, inicial = _traducir(decodificada, numeracion)
    assert transiciones == {(t.origen, t.lee): (t.destino, t.escribe, t.mueve) for t in m.transiciones.values()}
    assert aceptacion == m.aceptacion and inicial == m.inicial
    assert "".join(numeracion.simbolos[decodificada.alfabeto_cinta.index(s)] for s in entrada) == caso.entrada
    # MTU, simulación directa y resultado esperado coinciden.
    directa = simular(m, caso.entrada)
    mtu = ejecutar_mtu(codigo, mtu=MTU)
    assert mtu.resultado == directa.resultado == caso.esperado
    # La cinta 2 de la MTU, traducida, es la cinta final de M.
    cinta2 = "".join(mtu.final.cintas[1].celdas)
    final = "".join(numeracion.simbolos[j - 1] for j in bloques_a_simbolos(cinta2)).strip(m.blanco)
    assert final == directa.final.cinta.contenido(m.blanco)
    if caso.cinta_esperada:
        assert final == caso.cinta_esperada


def test_hay_tres_maquinas_con_tres_aceptadas_y_tres_rechazadas():
    for nombre in MAQUINAS:
        resultados = [c.esperado for c in CASOS if c.maquina == nombre]
        assert resultados.count(ACEPTA) == 3 and resultados.count(RECHAZA) == 3


def test_archivo_de_codificaciones():
    lineas = [x.split("\t") for x in (CARPETA / "codificaciones.txt").read_text(encoding="utf-8").splitlines()
              if not x.startswith("#")]
    assert len(lineas) == 18
    for (maquina, entrada, codigo, esperado), caso in zip(lineas, CASOS):
        assert (maquina, entrada, esperado) == (caso.maquina, caso.entrada or "λ", caso.esperado)
        assert codigo == codificar(MAQUINAS[maquina](), caso.entrada)


def test_la_mtu_no_se_detiene_si_m_no_se_detiene():
    r = ejecutar_mtu(codificar(ejemplos_turing.nunca_se_detiene(), "ab"), 30000, MTU)
    assert r.resultado == INCONCLUSO and r.numero_pasos == 30000


def test_mtu_con_las_maquinas_de_la_practica_8():
    for m in ejemplos_turing.todos()[:4]:
        for w in ["", m.alfabeto_entrada[0], "".join(m.alfabeto_entrada)]:
            assert ejecutar_mtu(codificar(m, w), mtu=MTU).resultado == simular(m, w).resultado, (m.nombre, w)


# ---------------------------------------------------------------------------
# Comparación con JFLAP
# ---------------------------------------------------------------------------

def _filas(nombre):
    return [x.split("\t") for x in (CARPETA / nombre).read_text(encoding="utf-8").splitlines()
            if x and not x.startswith("#")]


def test_la_mtu_da_lo_mismo_que_en_jflap():
    filas = _filas("mtu.jflap.txt")
    assert len(filas) == 18
    codigos = {(f[0], f[1]): f[2] for f in _filas("codificaciones.txt")}
    for maquina, entrada, resultado, pasos in filas:
        r = ejecutar_mtu(codigos[(maquina, entrada)], mtu=MTU)
        assert (r.resultado, r.numero_pasos) == (resultado, int(pasos)), (maquina, entrada)


@pytest.mark.parametrize("archivo", ["palindromos", "0-1", "suma-binaria"])
def test_las_tres_maquinas_dan_lo_mismo_que_en_jflap(archivo):
    from formatos.turing_fmt import leer_jff_turing
    m = leer_jff_turing((CARPETA / f"{archivo}.jff").read_text(encoding="utf-8"))
    for w, resultado, pasos, cinta in _filas(f"{archivo}.jflap.txt"):
        r = simular(m, "" if w == "λ" else w)
        assert (r.resultado, r.numero_pasos, r.final.cinta.contenido(m.blanco) or "λ") == (resultado, int(pasos), cinta)


# ---------------------------------------------------------------------------
# Codificaciones mal formadas
# ---------------------------------------------------------------------------

BUENO = codificar(MAQUINAS["0*1*"](), "01")


def _t(*bloques):
    return "1".join("0" * b for b in bloques)


@pytest.mark.parametrize("codigo,posicion,mensaje", [
    (BUENO[:5] + "2" + BUENO[6:], 5, "no es 0 ni 1"),                                    # símbolo extraño
    (BUENO.replace("111", "11", 1).replace("111", "11", 1), None, "tres partes"),         # faltan las marcas
    (_t(1, 2, 2, 1) + "111" + "000" + "111" + "0", 0, "debe tener 5"),                    # transición incompleta
    (_t(1, 2, 2, 1, 3) + "111" + "000" + "111", 10, "movimiento"),                        # 0^3 no es L ni R
    (_t(1, 1, 1, 1, 2) + "11" + _t(1, 1, 2, 1, 1) + "111" + "111", 12, "determinista"),  # dos para (q1, X1)
    (_t(1, 1, 1, 1, 2) + "111" + "0110" + "111", 15, "bloque 2 está vacío"),              # 1 de más en F
])
def test_codificaciones_mal_formadas(codigo, posicion, mensaje):
    with pytest.raises(ErrorCodigo, match=mensaje) as error:
        leer_codigo(codigo)
    if posicion is not None:
        assert error.value.posicion == posicion
        assert f"Posición {posicion + 1}:" in str(error.value)


def test_jff_con_bloques_o_comodines_se_rechaza():
    with pytest.raises(ErrorFormato, match="bloques"):
        leer_jff_multicinta("<structure><type>turing</type><tapes>4</tapes><automaton><block id='0' name='A'/>"
                            "</automaton></structure>")
    comodin = ("<structure><type>turing</type><tapes>1</tapes><automaton><state id='0' name='q'><initial/></state>"
               "<transition><from>0</from><to>0</to><read tape='1'>~</read><write tape='1'>~</write>"
               "<move tape='1'>R</move></transition></automaton></structure>")
    with pytest.raises(ErrorFormato, match="comodín"):
        leer_jff_multicinta(comodin)
