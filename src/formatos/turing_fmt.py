"""Máquinas de Turing de una cinta en el formato ``.jff`` de JFLAP::

    <structure>
      <type>turing</type>
      <tapes>1</tapes>
      <automaton>
        <state id="0" name="q0"><x>…</x><y>…</y><initial/></state>
        <transition>
          <from>0</from><to>1</to>
          <read>a</read><write>X</write><move>R</move>
        </transition>
      </automaton>
    </structure>

* El blanco (□ en JFLAP) se escribe como ``<read/>`` o ``<write/>`` vacíos.
  Al importar se usa B como blanco, o □ si la máquina ya usa la letra B.
* JFLAP no guarda Σ ni Γ. Al importar, Γ son todos los símbolos de las
  transiciones más el blanco, y Σ son los de Γ que no son el blanco ni letras
  mayúsculas (la convención usual para los símbolos de trabajo, como X o Y).
  Σ se puede corregir después en la pantalla.
* JFLAP admite el movimiento **S** (la cabeza no se mueve). Este programa usa
  sólo L y R, así que al importar cada ``q, a > p, b, S`` se cambia por
  ``q, a > t, b, R`` y ``t, x > p, x, L`` para todo x de Γ, con un estado
  intermedio t: el mismo efecto con un movimiento a la derecha y otro a la
  izquierda.
* Sólo se importan máquinas de una cinta.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET

from core.turing import DERECHA, IZQUIERDA, ErrorTuring, MaquinaTuring, TransicionMT
from formatos.jff import ErrorFormato

QUIETO = "S"


def leer_jff_turing(texto: str | bytes, nombre: str = "Máquina de Turing",
                    notas: list[str] | None = None) -> MaquinaTuring:
    notas = notas if notas is not None else []
    try:
        raiz = ET.fromstring(texto)
    except ET.ParseError as exc:
        raise ErrorFormato(f"El archivo .jff no es un XML válido: {exc}") from exc
    tipo = (raiz.findtext("type") or "").strip()
    if raiz.tag != "structure" or tipo != "turing":
        raise ErrorFormato(f"El archivo es de tipo «{tipo or 'desconocido'}»; aquí se abren máquinas de Turing "
                           "(<type>turing</type>).")
    cintas = (raiz.findtext("tapes") or "1").strip()
    if cintas not in ("", "1"):
        raise ErrorFormato(f"La máquina usa {cintas} cintas; aquí se simulan máquinas de una cinta.")
    cuerpo = raiz.find("automaton")
    if cuerpo is None:
        cuerpo = raiz
    por_id: dict[str, str] = {}
    m = MaquinaTuring(nombre=nombre)
    for e in cuerpo.findall("state"):
        ident = e.get("id")
        if ident is None or ident in por_id:
            raise ErrorFormato("Hay un <state> sin id o con el id repetido.")
        q = (e.get("name") or f"q{ident}").strip() or f"q{ident}"
        base, k = q, 1
        while q in m.estados:
            q, k = f"{base}_{k}", k + 1
        por_id[ident] = q
        m.estados.append(q)
        try:
            m.posiciones[q] = (float(e.findtext("x", "0")), float(e.findtext("y", "0")))
        except ValueError:
            pass
        if e.find("initial") is not None and m.inicial is None:
            m.inicial = q
        if e.find("final") is not None:
            m.aceptacion.add(q)
    if m.inicial is None:
        raise ErrorFormato("Ningún estado está marcado como inicial (<initial/>).")
    crudas = []
    for t in cuerpo.findall("transition"):
        origen, destino = (t.findtext("from") or "").strip(), (t.findtext("to") or "").strip()
        if origen not in por_id or destino not in por_id:
            raise ErrorFormato(f"Una transición usa un id de estado inexistente ({origen} → {destino}).")
        lee, escribe = (t.findtext("read") or "").strip(), (t.findtext("write") or "").strip()
        mueve = (t.findtext("move") or "").strip().upper()
        if len(lee) > 1 or len(escribe) > 1 or mueve not in (IZQUIERDA, DERECHA, QUIETO):
            raise ErrorFormato(f"Transición no válida de {por_id[origen]} a {por_id[destino]}.")
        crudas.append((por_id[origen], lee, por_id[destino], escribe, mueve))
    simbolos = {s for _, lee, _, escribe, _ in crudas for s in (lee, escribe) if s}
    m.blanco = "B" if "B" not in simbolos else "□"
    m.alfabeto_cinta = sorted(simbolos) + [m.blanco]
    m.alfabeto_entrada = sorted(s for s in simbolos if not ("A" <= s <= "Z"))
    quietas = 0
    for origen, lee, destino, escribe, mueve in crudas:
        lee, escribe = lee or m.blanco, escribe or m.blanco
        try:
            if mueve != QUIETO:
                m.agregar(TransicionMT(origen, lee, destino, escribe, mueve))
                continue
            quietas += 1
            t = f"{origen}_S{quietas}"
            m.agregar(TransicionMT(origen, lee, t, escribe, DERECHA))
            for x in m.alfabeto_cinta:
                m.agregar(TransicionMT(t, x, destino, x, IZQUIERDA))
        except ErrorTuring as exc:
            raise ErrorFormato(str(exc)) from exc
    if quietas:
        notas.append(f"La máquina usaba el movimiento S en {quietas} transición(es). Cada una se cambió por un "
                     "movimiento a la derecha hacia un estado intermedio y, desde él, uno a la izquierda que no "
                     "cambia el símbolo: la cabeza termina en la misma celda.")
    try:
        m.validar()
    except ErrorTuring as exc:
        raise ErrorFormato(str(exc)) from exc
    return m


def escribir_jff_turing(m: MaquinaTuring) -> str:
    """Genera un ``.jff`` que JFLAP 7 abre como máquina de Turing de una cinta."""
    from core.turing import grafo
    m.validar()
    grafo(m)
    ids = {q: str(i) for i, q in enumerate(m.estados)}
    raiz = ET.Element("structure")
    ET.SubElement(raiz, "type").text = "turing"
    ET.SubElement(raiz, "tapes").text = "1"          # sin este dato JFLAP pregunta cuántas cintas tiene
    cuerpo = ET.SubElement(raiz, "automaton")
    cuerpo.append(ET.Comment("Lista de estados."))
    for q in m.estados:
        e = ET.SubElement(cuerpo, "state", id=ids[q], name=q)
        x, y = m.posiciones[q]
        ET.SubElement(e, "x").text = f"{float(x):.1f}"
        ET.SubElement(e, "y").text = f"{float(y):.1f}"
        if q == m.inicial:
            ET.SubElement(e, "initial")
        if q in m.aceptacion:
            ET.SubElement(e, "final")
    cuerpo.append(ET.Comment("Lista de transiciones; <read/> y <write/> vacíos son el blanco."))
    for t in m.transiciones.values():
        nodo = ET.SubElement(cuerpo, "transition")
        ET.SubElement(nodo, "from").text = ids[t.origen]
        ET.SubElement(nodo, "to").text = ids[t.destino]
        ET.SubElement(nodo, "read").text = None if t.lee == m.blanco else t.lee
        ET.SubElement(nodo, "write").text = None if t.escribe == m.blanco else t.escribe
        ET.SubElement(nodo, "move").text = t.mueve
    ET.indent(raiz, space="\t")
    return ('<?xml version="1.0" encoding="UTF-8" standalone="no"?><!--Created with AutómataLab.-->\n'
            + ET.tostring(raiz, encoding="unicode") + "\n")
