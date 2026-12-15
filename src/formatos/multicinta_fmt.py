"""Máquinas de Turing de varias cintas en el formato ``.jff`` de JFLAP::

    <structure>
      <type>turing</type>
      <tapes>4</tapes>
      <automaton>
        <state id="0" name="mide"><x>…</x><y>…</y><initial/></state>
        <transition>
          <from>0</from><to>0</to>
          <read tape="1">0</read><write tape="1">0</write><move tape="1">R</move>
          <read tape="2"/><write tape="2"/><move tape="2">S</move>
          …
        </transition>
      </automaton>
    </structure>

El blanco se escribe vacío, como en las máquinas de una cinta. Se leen
máquinas hechas con estados; las que usan bloques de JFLAP (sub-máquinas
dentro de un estado) o el comodín ``~`` no se admiten, y se dice por qué.
"""

from __future__ import annotations

import math
import xml.etree.ElementTree as ET

from core.multicinta import MOVIMIENTOS, ErrorMulticinta, MaquinaMulticinta, TransicionK
from formatos.jff import ErrorFormato


def escribir_jff_multicinta(m: MaquinaMulticinta) -> str:
    m.validar()
    ids = {q: str(i) for i, q in enumerate(m.estados)}
    columnas = max(1, math.ceil(math.sqrt(len(m.estados))))
    raiz = ET.Element("structure")
    ET.SubElement(raiz, "type").text = "turing"
    ET.SubElement(raiz, "tapes").text = str(m.cintas)
    cuerpo = ET.SubElement(raiz, "automaton")
    cuerpo.append(ET.Comment("Lista de estados."))
    for n, q in enumerate(m.estados):
        e = ET.SubElement(cuerpo, "state", id=ids[q], name=q)
        ET.SubElement(e, "x").text = f"{90.0 + 170 * (n % columnas):.1f}"
        ET.SubElement(e, "y").text = f"{90.0 + 120 * (n // columnas):.1f}"
        if q == m.inicial:
            ET.SubElement(e, "initial")
        if q in m.aceptacion:
            ET.SubElement(e, "final")
    cuerpo.append(ET.Comment("Lista de transiciones; los elementos vacíos son el blanco."))
    for t in m.transiciones.values():
        nodo = ET.SubElement(cuerpo, "transition")
        ET.SubElement(nodo, "from").text = ids[t.origen]
        ET.SubElement(nodo, "to").text = ids[t.destino]
        for i in range(m.cintas):
            cinta = str(i + 1)
            ET.SubElement(nodo, "read", tape=cinta).text = None if t.lee[i] == m.blanco else t.lee[i]
            ET.SubElement(nodo, "write", tape=cinta).text = None if t.escribe[i] == m.blanco else t.escribe[i]
            ET.SubElement(nodo, "move", tape=cinta).text = t.mueve[i]
    ET.indent(raiz, space="\t")
    return ('<?xml version="1.0" encoding="UTF-8" standalone="no"?><!--Created with AutómataLab.-->\n'
            + ET.tostring(raiz, encoding="unicode") + "\n")


def leer_jff_multicinta(texto: str | bytes, nombre: str = "Máquina de varias cintas",
                        blanco: str = "B") -> MaquinaMulticinta:
    try:
        raiz = ET.fromstring(texto)
    except ET.ParseError as exc:
        raise ErrorFormato(f"El archivo .jff no es un XML válido: {exc}") from exc
    if raiz.tag != "structure" or (raiz.findtext("type") or "").strip() != "turing":
        raise ErrorFormato("El archivo no es una máquina de Turing (<type>turing</type>).")
    try:
        k = int((raiz.findtext("tapes") or "1").strip())
    except ValueError as exc:
        raise ErrorFormato("El número de cintas (<tapes>) no es válido.") from exc
    cuerpo = raiz.find("automaton")
    if cuerpo is None:
        cuerpo = raiz
    if cuerpo.find("block") is not None:
        raise ErrorFormato("La máquina usa bloques de JFLAP (sub-máquinas dentro de un estado); aquí se simulan "
                           "máquinas definidas sólo con estados y transiciones.")
    m = MaquinaMulticinta(cintas=k, nombre=nombre, blanco=blanco)
    por_id: dict[str, str] = {}
    for e in cuerpo.findall("state"):
        ident = e.get("id")
        q = (e.get("name") or f"q{ident}").strip()
        if ident is None or ident in por_id or q in m.estados:
            raise ErrorFormato("Hay un <state> sin id, con el id repetido o con el nombre repetido.")
        por_id[ident] = q
        m.estados.append(q)
        if e.find("initial") is not None and m.inicial is None:
            m.inicial = q
        if e.find("final") is not None:
            m.aceptacion.add(q)
    simbolos: set[str] = set()
    for nodo in cuerpo.findall("transition"):
        origen, destino = (nodo.findtext("from") or "").strip(), (nodo.findtext("to") or "").strip()
        if origen not in por_id or destino not in por_id:
            raise ErrorFormato(f"Una transición usa un id de estado inexistente ({origen} → {destino}).")
        lee, escribe, mueve = [], [], []
        for i in range(1, k + 1):
            def campo(etiqueta: str) -> str:
                for x in nodo.findall(etiqueta):
                    if x.get("tape", "1") == str(i):
                        return (x.text or "").strip()
                return ""
            leido, escrito, mov = campo("read"), campo("write"), campo("move").upper()
            if "~" in (leido, escrito):
                raise ErrorFormato("La máquina usa el comodín ~ de JFLAP; escriba cada transición con sus símbolos.")
            if len(leido) > 1 or len(escrito) > 1 or mov not in MOVIMIENTOS:
                raise ErrorFormato(f"Transición no válida de {por_id[origen]} a {por_id[destino]} en la cinta {i}.")
            lee.append(leido or blanco)
            escribe.append(escrito or blanco)
            mueve.append(mov)
        simbolos |= set(lee) | set(escribe)
        try:
            m.agregar(TransicionK(por_id[origen], tuple(lee), por_id[destino], tuple(escribe), tuple(mueve)))
        except ErrorMulticinta as exc:
            raise ErrorFormato(str(exc)) from exc
    m.alfabeto_cinta = sorted(simbolos | {blanco})
    m.alfabeto_entrada = sorted(s for s in simbolos if s != blanco and not ("A" <= s <= "Z"))
    if m.inicial is None:
        raise ErrorFormato("Ningún estado está marcado como inicial (<initial/>).")
    try:
        m.validar()
    except ErrorMulticinta as exc:
        raise ErrorFormato(str(exc)) from exc
    return m
