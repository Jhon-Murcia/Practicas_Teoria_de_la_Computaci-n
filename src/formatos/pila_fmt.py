"""Archivos de autómatas de pila: ``.jff`` de JFLAP y ``.json`` propio.

Formato de JFLAP 7 para autómatas de pila::

    <structure>
      <type>pda</type>
      <automaton>
        <state id="0" name="q0"><x>80.0</x><y>120.0</y><initial/></state>
        <transition>
          <from>0</from><to>0</to>
          <read>a</read><pop>Z</pop><push>AZ</push>
        </transition>
      </automaton>
    </structure>

* ``<read/>``, ``<pop/>`` o ``<push/>`` vacíos son λ.
* ``push`` se escribe con el tope a la izquierda, igual que en este programa.
* JFLAP empieza siempre con **Z** en la pila y no guarda el criterio de
  aceptación (se elige al simular). Al importar se usa Z y el criterio de
  estado final. Al exportar un autómata cuyo símbolo inicial no es Z, se
  agrega un estado inicial nuevo con la transición ``λ, Z / X`` que cambia Z
  por el símbolo inicial X, así JFLAP simula exactamente el mismo autómata.

El ``.json`` guarda las siete componentes, incluidos el símbolo inicial y el
criterio.
"""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET

from core.disposicion import SEP_X
from core.pila import CRITERIOS, FINAL, AutomataPila, ErrorPila, TransicionPila, grafo, leer_cadena
from formatos.jff import ErrorFormato

SIMBOLO_JFLAP = "Z"


def leer_jff_pila(texto: str | bytes, nombre: str = "Autómata de pila") -> AutomataPila:
    try:
        raiz = ET.fromstring(texto)
    except ET.ParseError as exc:
        raise ErrorFormato(f"El archivo .jff no es un XML válido: {exc}") from exc
    tipo = (raiz.findtext("type") or "").strip()
    if raiz.tag != "structure" or tipo != "pda":
        raise ErrorFormato(f"El archivo es de tipo «{tipo or 'desconocido'}»; aquí se abren autómatas de pila "
                           "(<type>pda</type>).")
    cuerpo = raiz.find("automaton")
    if cuerpo is None:
        cuerpo = raiz
    a = AutomataPila(nombre=nombre, simbolo_inicial=SIMBOLO_JFLAP, criterio=FINAL)
    por_id: dict[str, str] = {}
    for e in cuerpo.findall("state"):
        ident = e.get("id")
        if ident is None or ident in por_id:
            raise ErrorFormato("Hay un <state> sin id o con el id repetido.")
        q = (e.get("name") or f"q{ident}").strip() or f"q{ident}"
        base, k = q, 1
        while q in a.estados:
            q, k = f"{base}_{k}", k + 1
        por_id[ident] = q
        a.agregar_estado(q)
        try:
            a.posiciones[q] = (float(e.findtext("x", "0")), float(e.findtext("y", "0")))
        except ValueError:
            pass
        if e.find("initial") is not None and a.inicial is None:
            a.inicial = q
        if e.find("final") is not None:
            a.aceptacion.add(q)
    if a.inicial is None:
        raise ErrorFormato("Ningún estado está marcado como inicial (<initial/>).")
    for t in cuerpo.findall("transition"):
        origen, destino = (t.findtext("from") or "").strip(), (t.findtext("to") or "").strip()
        if origen not in por_id or destino not in por_id:
            raise ErrorFormato(f"Una transición usa un id de estado inexistente ({origen} → {destino}).")
        lee, saca, mete = ((t.findtext(x) or "").strip() for x in ("read", "pop", "push"))
        if len(lee) > 1:
            raise ErrorFormato(f"La transición {por_id[origen]} → {por_id[destino]} lee «{lee}»; este programa "
                               "lee un símbolo por transición.")
        a.agregar(por_id[origen], lee, saca, mete, por_id[destino])
    try:
        a.validar()
    except ErrorPila as exc:
        raise ErrorFormato(str(exc)) from exc
    return a


def para_jflap(a: AutomataPila) -> AutomataPila:
    """El mismo autómata empezando con Z en la pila, como lo simula JFLAP."""
    if a.simbolo_inicial == SIMBOLO_JFLAP:
        return a
    b = a.copia()
    grafo(b)                      # asegura las posiciones antes de agregar el estado nuevo
    nuevo, k = "ini", 1
    while nuevo in b.estados:
        nuevo, k = f"ini{k}", k + 1
    b.estados.insert(0, nuevo)
    b.transiciones.insert(0, TransicionPila(nuevo, "", SIMBOLO_JFLAP, a.simbolo_inicial, a.inicial))
    x, y = b.posiciones[a.inicial]
    b.posiciones[nuevo] = (x - SEP_X, y)
    b.inicial = nuevo
    b.simbolo_inicial = SIMBOLO_JFLAP
    return b


def escribir_jff_pila(a: AutomataPila) -> str:
    """Genera un ``.jff`` que JFLAP 7 abre como autómata de pila."""
    a.validar()
    b = para_jflap(a)
    grafo(b)
    ids = {q: str(i) for i, q in enumerate(b.estados)}
    raiz = ET.Element("structure")
    ET.SubElement(raiz, "type").text = "pda"
    cuerpo = ET.SubElement(raiz, "automaton")
    cuerpo.append(ET.Comment("Lista de estados."))
    for q in b.estados:
        e = ET.SubElement(cuerpo, "state", id=ids[q], name=q)
        x, y = b.posiciones[q]
        ET.SubElement(e, "x").text = f"{float(x):.1f}"
        ET.SubElement(e, "y").text = f"{float(y):.1f}"
        if q == b.inicial:
            ET.SubElement(e, "initial")
        if q in b.aceptacion:
            ET.SubElement(e, "final")
    cuerpo.append(ET.Comment("Lista de transiciones."))
    for t in b.transiciones:
        nodo = ET.SubElement(cuerpo, "transition")
        ET.SubElement(nodo, "from").text = ids[t.origen]
        ET.SubElement(nodo, "to").text = ids[t.destino]
        for etiqueta, valor in (("read", t.lee), ("pop", t.saca), ("push", t.mete)):
            ET.SubElement(nodo, etiqueta).text = valor or None
    ET.indent(raiz, space="\t")
    return ('<?xml version="1.0" encoding="UTF-8" standalone="no"?><!--Created with AutómataLab.-->\n'
            + ET.tostring(raiz, encoding="unicode") + "\n")


def escribir_json_pila(a: AutomataPila) -> str:
    a.validar()
    grafo(a)
    datos = {
        "tipo": "automata_de_pila",
        "nombre": a.nombre,
        "descripcion": a.descripcion,
        "estados": a.estados,
        "inicial": a.inicial,
        "aceptacion": [q for q in a.estados if q in a.aceptacion],
        "simbolo_inicial_pila": a.simbolo_inicial,
        "criterio": a.criterio,
        "transiciones": [{"origen": t.origen, "lee": t.lee, "saca": t.saca, "mete": t.mete, "destino": t.destino}
                         for t in a.transiciones],
        "posiciones": {q: [round(x, 1), round(y, 1)] for q, (x, y) in a.posiciones.items()},
    }
    return json.dumps(datos, ensure_ascii=False, indent=2) + "\n"


def leer_json_pila(texto: str | bytes, nombre: str = "Autómata de pila") -> AutomataPila:
    try:
        datos = json.loads(texto)
    except json.JSONDecodeError as exc:
        raise ErrorFormato(f"El archivo no es un JSON válido: {exc}") from exc
    if not isinstance(datos, dict) or datos.get("tipo") != "automata_de_pila":
        raise ErrorFormato("El JSON no describe un autómata de pila («tipo»: «automata_de_pila»).")
    criterio = datos.get("criterio", FINAL)
    if criterio not in CRITERIOS:
        raise ErrorFormato(f"Criterio de aceptación desconocido: {criterio}.")
    try:
        a = AutomataPila(nombre=datos.get("nombre") or nombre, descripcion=datos.get("descripcion", ""),
                         inicial=datos.get("inicial"), aceptacion=set(datos.get("aceptacion", [])),
                         simbolo_inicial=leer_cadena(datos.get("simbolo_inicial_pila", "Z")), criterio=criterio)
        for q in datos.get("estados", []):
            a.agregar_estado(q)
        for t in datos.get("transiciones", []):
            a.agregar(t["origen"], leer_cadena(t.get("lee", "")), leer_cadena(t.get("saca", "")),
                      leer_cadena(t.get("mete", "")), t["destino"])
        for q, (x, y) in datos.get("posiciones", {}).items():
            a.posiciones[q] = (float(x), float(y))
        a.validar()
    except (KeyError, TypeError, ValueError) as exc:
        raise ErrorFormato(f"El JSON del autómata de pila está incompleto: {exc}") from exc
    return a


def cargar_pila(nombre: str, contenido: bytes | str) -> AutomataPila:
    """Abre un autómata de pila según la extensión del archivo."""
    base = nombre.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
    titulo = base.rsplit(".", 1)[0] or "Autómata de pila"
    if base.lower().endswith(".jff"):
        return leer_jff_pila(contenido, titulo)
    if base.lower().endswith(".json"):
        return leer_json_pila(contenido, titulo)
    raise ErrorFormato("Los autómatas de pila se abren desde archivos .jff o .json.")
