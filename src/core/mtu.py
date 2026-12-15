"""Máquina de Turing universal de cuatro cintas (Práctica 9).

Es una máquina de Turing de verdad: una tabla de transiciones fija, que no
depende de la máquina que simula. Recibe en la cinta 1 la cadena ⟨M, w⟩ con la
codificación de :mod:`core.universal` (la de Hopcroft, Motwani y Ullman,
sec. 9.1.2, con los estados de aceptación)::

    transiciones de M (0^i 1 0^j 1 0^k 1 0^l 1 0^m, separadas por 11)
    111  estados de aceptación (0^i separados por 1)  111  entrada (0^j separados por 1)

Cintas:

1. **Código** ⟨M, w⟩. Sólo se lee.
2. **Cinta de M.** Cada celda de M es un bloque ``|`` seguido de exactamente K
   celdas: j marcas ``x`` y K − j puntos ``.`` representan el símbolo Xj. Como
   todos los bloques miden lo mismo, escribir un símbolo nunca obliga a
   desplazar el resto de la cinta.
3. **Regla**: K ceros, el ancho de los bloques. K es la racha de ceros más
   larga del código, así que alcanza para cualquier símbolo de M.
4. **Estado** actual de M: ``0^i`` para qi.

Funcionamiento:

* **Preparación.** Mide K recorriendo la cinta 1 (cinta 3), copia la entrada w a
  la cinta 2 en bloques (un bloque de blanco si w = λ) y escribe q1 en la cinta 4.
* **Ciclo.** Recorre las transiciones de la cinta 1 desde el principio. En cada
  una compara ``0^i`` con la cinta 4 y ``0^j`` con las marcas del bloque bajo la
  cabeza de la cinta 2. Si no coinciden, salta a la siguiente (después de
  ``11``). Si coinciden, copia ``0^k`` a la cinta 4, escribe ``0^l`` en el
  bloque, mueve la cabeza de la cinta 2 un bloque según ``0^m`` (creando un
  bloque de blanco si llega a una celda nueva) y vuelve al principio.
* **Parada.** Si llega a ``111`` sin encontrar transición, M se detuvo: compara
  la cinta 4 con cada estado de la lista de aceptación y termina en
  ``acepta`` (estado final) o en ``rechaza``.

Así la MTU acepta si M acepta, rechaza si M rechaza y no se detiene si M no se
detiene; con el límite de pasos del simulador eso último se ve como inconcluso.
"""

from __future__ import annotations

import itertools
from typing import Optional

from core.multicinta import DERECHA, IZQUIERDA, QUIETO, MaquinaMulticinta, ResultadoK, TransicionK, simular_k

B = "B"
ALFABETOS = (("0", "1", B), ("|", "x", ".", B), ("0", B), ("0", B))
NOMBRES_CINTAS = ("Código ⟨M, w⟩", "Cinta de M (bloques)", "Regla (ancho K)", "Estado de M")


class _Constructor:
    def __init__(self):
        self.m = MaquinaMulticinta(cintas=4, alfabeto_entrada=["0", "1"], alfabeto_cinta=["0", "1", "|", "x", ".", B],
                                   blanco=B, nombre="Máquina de Turing universal (4 cintas)")

    def regla(self, origen: str, lee: dict, destino: str, escribe: Optional[dict] = None,
              mueve: Optional[dict] = None) -> None:
        """Agrega las transiciones de una regla; las cintas que no se mencionan aceptan cualquier símbolo
        de su alfabeto y lo dejan igual."""
        escribe, mueve = escribe or {}, mueve or {}
        opciones = [lee[i] if i in lee else ALFABETOS[i] for i in range(4)]
        opciones = [(o,) if isinstance(o, str) else tuple(o) for o in opciones]
        for combinacion in itertools.product(*opciones):
            self.m.agregar(TransicionK(origen, combinacion, destino,
                                       tuple(escribe.get(i, combinacion[i]) for i in range(4)),
                                       tuple(mueve.get(i, QUIETO) for i in range(4))))

    def rebobinar_ceros(self, nombre: str, cinta: int, destino: str) -> None:
        """Lleva la cabeza al primer cero de una cinta que tiene 0^n desde su inicio (n ≥ 1)."""
        a, b = f"{nombre}_a", f"{nombre}_b"
        self.regla(nombre, {cinta: B}, a, mueve={cinta: IZQUIERDA})
        self.regla(nombre, {cinta: "0"}, b, mueve={cinta: IZQUIERDA})
        self.regla(a, {cinta: B}, a, mueve={cinta: IZQUIERDA})
        self.regla(a, {cinta: "0"}, b, mueve={cinta: IZQUIERDA})
        self.regla(b, {cinta: "0"}, b, mueve={cinta: IZQUIERDA})
        self.regla(b, {cinta: B}, destino, mueve={cinta: DERECHA})

    def volver_a_la_barra(self, nombre: str, destino: str) -> None:
        """Regresa la cabeza de la cinta 2 a la barra «|» del bloque en el que está (estando a su derecha)."""
        buscar = f"{nombre}_busca"
        self.regla(nombre, {}, buscar, mueve={1: IZQUIERDA})
        self.regla(buscar, {1: ("x", ".")}, buscar, mueve={1: IZQUIERDA})
        self.regla(buscar, {1: "|"}, destino)


def construir_mtu() -> MaquinaMulticinta:
    c = _Constructor()
    r = c.regla
    m = c.m
    fases = m.fases

    # --- Preparación 1: regla K en la cinta 3 (la racha de ceros más larga de la cinta 1) -----------------
    fases["mide"] = "Mide K: recorre la cinta 1 buscando rachas de ceros"
    r("mide", {0: "0"}, "mide_racha")
    r("mide", {0: "1"}, "mide", mueve={0: DERECHA})
    r("mide", {0: B}, "mide_fin")
    fases["mide_racha"] = "Mide K: compara la racha de ceros con la regla y la alarga si hace falta"
    r("mide_racha", {0: "0", 2: "0"}, "mide_racha", mueve={0: DERECHA, 2: DERECHA})
    r("mide_racha", {0: "0", 2: B}, "mide_racha", escribe={2: "0"}, mueve={0: DERECHA, 2: DERECHA})
    r("mide_racha", {0: ("1", B)}, "mide_reb")
    c.rebobinar_ceros("mide_reb", 2, "mide")
    fases["mide_fin"] = "Mide K: asegura al menos un cero en la regla"
    r("mide_fin", {2: B}, "inicio_c1", escribe={2: "0"})
    r("mide_fin", {2: "0"}, "inicio_c1")
    fases["inicio_c1"] = "Regresa la cabeza de la cinta 1 al principio"
    r("inicio_c1", {0: B}, "inicio_c1_b", mueve={0: IZQUIERDA})
    r("inicio_c1_b", {0: ("0", "1")}, "inicio_c1_b", mueve={0: IZQUIERDA})
    r("inicio_c1_b", {0: B}, "sep1", mueve={0: DERECHA})

    # --- Preparación 2: saltar las dos marcas 111 hasta la entrada w ---------------------------------------
    for parte, (a, b, c_, sig) in enumerate((("sep1", "sep1_1", "sep1_11", "sep2"),
                                            ("sep2", "sep2_1", "sep2_11", "copia_ini")), start=1):
        fases[a] = f"Busca la marca 111 número {parte} en la cinta 1"
        r(a, {0: "0"}, a, mueve={0: DERECHA})
        r(a, {0: "1"}, b, mueve={0: DERECHA})
        r(b, {0: "0"}, a, mueve={0: DERECHA})
        r(b, {0: "1"}, c_, mueve={0: DERECHA})
        r(c_, {0: "0"}, a, mueve={0: DERECHA})
        r(c_, {0: "1"}, sig, mueve={0: DERECHA})

    # --- Preparación 3: copiar w a la cinta 2 en bloques de ancho K ---------------------------------------
    fases["copia_ini"] = "Copia la entrada w a la cinta 2, un bloque por símbolo"
    r("copia_ini", {0: "0"}, "copia_marcas", escribe={1: "|"}, mueve={1: DERECHA})
    r("copia_ini", {0: B}, "vacia_x", escribe={1: "|"}, mueve={1: DERECHA})
    fases["copia"] = "Copia la entrada: empieza el bloque del siguiente símbolo"
    r("copia", {0: "0"}, "copia_marcas", escribe={1: "|"}, mueve={1: DERECHA})
    r("copia", {0: B}, "cinta2_fin")
    fases["copia_marcas"] = "Copia la entrada: una x por cada cero del símbolo y puntos hasta completar K"
    r("copia_marcas", {0: "0", 2: "0"}, "copia_marcas", escribe={1: "x"}, mueve={0: DERECHA, 1: DERECHA, 2: DERECHA})
    r("copia_marcas", {0: ("1", B), 2: "0"}, "copia_marcas", escribe={1: "."}, mueve={1: DERECHA, 2: DERECHA})
    r("copia_marcas", {2: B}, "copia_reb")
    c.rebobinar_ceros("copia_reb", 2, "copia_sig")
    r("copia_sig", {0: "1"}, "copia", mueve={0: DERECHA})
    r("copia_sig", {0: B}, "cinta2_fin")
    fases["vacia_x"] = "La entrada es λ: escribe un bloque de blanco (X1)"
    r("vacia_x", {}, "vacia_puntos", escribe={1: "x"}, mueve={1: DERECHA, 2: DERECHA})
    fases["vacia_puntos"] = "La entrada es λ: completa el bloque de blanco con puntos"
    r("vacia_puntos", {2: "0"}, "vacia_puntos", escribe={1: "."}, mueve={1: DERECHA, 2: DERECHA})
    r("vacia_puntos", {2: B}, "vacia_reb")
    c.rebobinar_ceros("vacia_reb", 2, "cinta2_fin")
    fases["cinta2_fin"] = "Regresa la cabeza de la cinta 2 al primer bloque"
    r("cinta2_fin", {1: B}, "cinta2_fin_b", mueve={1: IZQUIERDA})
    r("cinta2_fin_b", {1: ("|", "x", ".")}, "cinta2_fin_b", mueve={1: IZQUIERDA})
    r("cinta2_fin_b", {1: B}, "cinta1_fin", mueve={1: DERECHA})
    fases["cinta1_fin"] = "Regresa la cabeza de la cinta 1 al principio del código"
    r("cinta1_fin", {0: B}, "cinta1_fin_b", mueve={0: IZQUIERDA})
    r("cinta1_fin_b", {0: ("0", "1")}, "cinta1_fin_b", mueve={0: IZQUIERDA})
    r("cinta1_fin_b", {0: B}, "estado_q1", mueve={0: DERECHA})
    fases["estado_q1"] = "Escribe el estado inicial q1 (un cero) en la cinta 4"
    r("estado_q1", {3: B}, "busca", escribe={3: "0"})

    # --- Ciclo: buscar la transición aplicable --------------------------------------------------------------
    fases["busca"] = "Ciclo: empieza a revisar una transición de M (o llegó a 111: M se detuvo)"
    r("busca", {0: "0"}, "compara_estado")
    r("busca", {0: "1"}, "alto_1", mueve={0: DERECHA})
    fases["alto"] = "M no tiene transiciones: pasa la marca 111 hacia los estados de aceptación"
    r("alto_1", {0: "1"}, "alto_2", mueve={0: DERECHA})
    r("alto_2", {0: "1"}, "acepta?", mueve={0: DERECHA})
    fases["compara_estado"] = "Compara el estado 0^i de la transición con la cinta 4"
    r("compara_estado", {0: "0", 3: "0"}, "compara_estado", mueve={0: DERECHA, 3: DERECHA})
    r("compara_estado", {0: "1", 3: B}, "estado_igual_reb")
    r("compara_estado", {0: "1", 3: "0"}, "distinta_reb")
    r("compara_estado", {0: "0", 3: B}, "distinta_reb")
    c.rebobinar_ceros("estado_igual_reb", 3, "a_simbolo")
    fases["a_simbolo"] = "El estado coincide: pasa a comparar el símbolo"
    r("a_simbolo", {0: "1"}, "compara_simbolo", mueve={0: DERECHA, 1: DERECHA})
    fases["compara_simbolo"] = "Compara el símbolo 0^j con las marcas x del bloque de la cinta 2"
    r("compara_simbolo", {0: "0", 1: "x"}, "compara_simbolo", mueve={0: DERECHA, 1: DERECHA})
    r("compara_simbolo", {0: "1", 1: (".", "|", B)}, "simbolo_igual")
    r("compara_simbolo", {0: "1", 1: "x"}, "simbolo_distinto")
    r("compara_simbolo", {0: "0", 1: (".", "|", B)}, "simbolo_distinto")
    fases["simbolo_igual"] = "El símbolo coincide: regresa la cabeza de la cinta 2 a la barra del bloque"
    fases["simbolo_distinto"] = "El símbolo no coincide: regresa a la barra del bloque para probar otra transición"
    c.volver_a_la_barra("simbolo_igual", "a_nuevo_estado")
    c.volver_a_la_barra("simbolo_distinto", "salta")
    c.rebobinar_ceros("distinta_reb", 3, "salta")
    fases["salta"] = "No es la transición aplicable: salta hasta la siguiente (después de 11)"
    r("salta", {0: "0"}, "salta", mueve={0: DERECHA})
    r("salta", {0: "1"}, "salta_1", mueve={0: DERECHA})
    r("salta_1", {0: "0"}, "salta", mueve={0: DERECHA})
    r("salta_1", {0: "1"}, "salta_11", mueve={0: DERECHA})
    r("salta_11", {0: "0"}, "busca")
    r("salta_11", {0: "1"}, "acepta?", mueve={0: DERECHA})

    # --- Ciclo: aplicar la transición -----------------------------------------------------------------------
    fases["a_nuevo_estado"] = "Encontró la transición: va al estado siguiente 0^k"
    r("a_nuevo_estado", {0: "1"}, "nuevo_estado", mueve={0: DERECHA})
    fases["nuevo_estado"] = "Copia el estado siguiente 0^k a la cinta 4"
    r("nuevo_estado", {0: "0"}, "nuevo_estado", escribe={3: "0"}, mueve={0: DERECHA, 3: DERECHA})
    r("nuevo_estado", {0: "1"}, "borra_estado")
    fases["borra_estado"] = "Borra lo que sobra del estado anterior en la cinta 4"
    r("borra_estado", {3: "0"}, "borra_estado", escribe={3: B}, mueve={3: DERECHA})
    r("borra_estado", {3: B}, "estado_reb")
    c.rebobinar_ceros("estado_reb", 3, "a_escribir")
    fases["a_escribir"] = "Va al símbolo que se escribe 0^l"
    r("a_escribir", {0: "1"}, "escribe", mueve={0: DERECHA, 1: DERECHA})
    fases["escribe"] = "Escribe el símbolo 0^l en el bloque: una x por cada cero"
    r("escribe", {0: "0"}, "escribe", escribe={1: "x"}, mueve={0: DERECHA, 1: DERECHA})
    r("escribe", {0: "1"}, "completa")
    fases["completa"] = "Completa el bloque con puntos"
    r("completa", {1: ("x", ".")}, "completa", escribe={1: "."}, mueve={1: DERECHA})
    r("completa", {1: ("|", B)}, "escrito")
    fases["escrito"] = "Ya escribió el símbolo: regresa la cabeza de la cinta 2 a la barra del bloque"
    c.volver_a_la_barra("escrito", "a_mover")
    fases["a_mover"] = "Lee el movimiento 0^m (0 = L, 00 = R)"
    r("a_mover", {0: "1"}, "mueve_1", mueve={0: DERECHA})
    fases["mueve"] = fases["a_mover"]
    r("mueve_1", {0: "0"}, "mueve_2", mueve={0: DERECHA})
    r("mueve_2", {0: "0"}, "derecha")
    r("mueve_2", {0: "1"}, "izquierda")
    fases["izquierda"] = "Mueve la cabeza de M un bloque a la izquierda"
    r("izquierda", {1: "|"}, "izquierda_1", mueve={1: IZQUIERDA})
    r("izquierda_1", {1: ("x", ".")}, "izquierda_2", mueve={1: IZQUIERDA})
    r("izquierda_1", {1: B}, "nuevo_izq")
    r("izquierda_2", {1: ("x", ".")}, "izquierda_2", mueve={1: IZQUIERDA})
    r("izquierda_2", {1: "|"}, "regresa")
    fases["nuevo_izq"] = "La cabeza llegó a una celda nueva por la izquierda: crea un bloque de blanco"
    r("nuevo_izq", {2: "0"}, "nuevo_izq_puntos", mueve={2: DERECHA})
    r("nuevo_izq_puntos", {2: "0"}, "nuevo_izq_puntos", escribe={1: "."}, mueve={1: IZQUIERDA, 2: DERECHA})
    r("nuevo_izq_puntos", {2: B}, "nuevo_izq_barra", escribe={1: "x"}, mueve={1: IZQUIERDA})
    r("nuevo_izq_barra", {}, "nuevo_reb", escribe={1: "|"})
    fases["derecha"] = "Mueve la cabeza de M un bloque a la derecha"
    r("derecha", {1: "|"}, "derecha_1", mueve={1: DERECHA})
    r("derecha_1", {1: ("x", ".")}, "derecha_1", mueve={1: DERECHA})
    r("derecha_1", {1: "|"}, "regresa")
    r("derecha_1", {1: B}, "nuevo_der", escribe={1: "|"}, mueve={1: DERECHA})
    fases["nuevo_der"] = "La cabeza llegó a una celda nueva por la derecha: crea un bloque de blanco"
    r("nuevo_der", {2: "0"}, "nuevo_der_puntos", escribe={1: "x"}, mueve={1: DERECHA, 2: DERECHA})
    r("nuevo_der_puntos", {2: "0"}, "nuevo_der_puntos", escribe={1: "."}, mueve={1: DERECHA, 2: DERECHA})
    r("nuevo_der_puntos", {2: B}, "nuevo_der_reb")
    c.rebobinar_ceros("nuevo_der_reb", 2, "nuevo_der_barra")
    fases["nuevo_der_barra"] = "Regresa a la barra del bloque nuevo"
    c.volver_a_la_barra("nuevo_der_barra", "regresa")
    c.rebobinar_ceros("nuevo_reb", 2, "regresa")
    fases["regresa"] = "Regresa la cabeza de la cinta 1 al principio para el siguiente paso de M"
    r("regresa", {0: ("0", "1")}, "regresa", mueve={0: IZQUIERDA})
    r("regresa", {0: B}, "busca", mueve={0: DERECHA})

    # --- Parada: ¿el estado en que se detuvo M es de aceptación? -------------------------------------------
    fases["acepta?"] = "M se detuvo: busca su estado en la lista de aceptación"
    r("acepta?", {0: "0"}, "compara_final")
    r("acepta?", {0: "1"}, "rechaza")
    fases["compara_final"] = "Compara un estado de aceptación 0^i con la cinta 4"
    r("compara_final", {0: "0", 3: "0"}, "compara_final", mueve={0: DERECHA, 3: DERECHA})
    r("compara_final", {0: "1", 3: B}, "acepta")
    r("compara_final", {0: "1", 3: "0"}, "final_reb")
    r("compara_final", {0: "0", 3: B}, "final_reb")
    c.rebobinar_ceros("final_reb", 3, "final_salta")
    fases["final_salta"] = "No coincide: pasa al siguiente estado de aceptación"
    r("final_salta", {0: "0"}, "final_salta", mueve={0: DERECHA})
    r("final_salta", {0: "1"}, "final_sig", mueve={0: DERECHA})
    fases["final_sig"] = "Revisa si queda otro estado de aceptación en la lista o si ya llegó a 111"
    r("final_sig", {0: "0"}, "compara_final")
    r("final_sig", {0: "1"}, "rechaza")
    fases["acepta"] = "M se detuvo en un estado de aceptación: la MTU acepta"
    fases["rechaza"] = "M se detuvo en un estado que no es de aceptación: la MTU rechaza"
    for q in ("acepta", "rechaza"):
        if q not in m.estados:
            m.estados.append(q)

    m.inicial = "mide"
    m.aceptacion = {"acepta"}
    m.descripcion = ("MTU de cuatro cintas: código ⟨M, w⟩, cinta de M en bloques, regla K y estado de M. "
                     f"{len(m.estados)} estados y {len(m.transiciones)} transiciones.")
    m.validar()
    return m


def fase(m: MaquinaMulticinta, estado: str) -> str:
    """Qué está haciendo la MTU en un estado.

    Los estados auxiliares (``…_1``, ``…_busca``, ``…_a``) heredan la explicación del
    estado del que salen; los ``…_reb`` regresan una cabeza al principio de su cinta.
    """
    if estado in m.fases:
        return m.fases[estado]
    if "_reb" in estado:
        return "Regresa la cabeza de la regla (cinta 3) o del estado (cinta 4) al principio"
    candidatos = [k for k in m.fases if estado.startswith(k + "_")]
    return m.fases[max(candidatos, key=len)] if candidatos else ""


def ejecutar_mtu(codigo: str, limite: int = 2_000_000, mtu: Optional[MaquinaMulticinta] = None) -> ResultadoK:
    """Corre la MTU sobre ⟨M, w⟩ (sin espacios)."""
    return simular_k(mtu or construir_mtu(), "".join(codigo.split()), limite)


def bloques_a_simbolos(cinta2: str) -> list[int]:
    """Traduce la cinta 2 (bloques «|xx..») a los números j de los símbolos de M."""
    return [b.count("x") for b in cinta2.strip(B).split("|")[1:]]
