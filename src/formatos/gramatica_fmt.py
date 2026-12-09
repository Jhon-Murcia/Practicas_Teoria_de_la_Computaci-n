"""Gramáticas en el formato ``.jff`` de JFLAP::

    <structure>
      <type>grammar</type>
      <production><left>S</left><right>aSb</right></production>
      <production><left>S</left><right/></production>      ← λ
    </structure>

JFLAP sólo admite variables de una letra mayúscula y toma **S** como símbolo
inicial. Al exportar, las variables con nombre largo (las triplas ``[p,X,q]``
de la conversión de autómata de pila a gramática) se cambian por letras
libres y, si el símbolo inicial no es S, se intercambia su nombre con el de S;
la función devuelve la correspondencia para documentarla.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET

from core.gramatica import ErrorGramatica, Gramatica, es_variable, simbolos
from formatos.jff import ErrorFormato

LETRAS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def leer_jff_gramatica(texto: str | bytes, nombre: str = "Gramática") -> Gramatica:
    try:
        raiz = ET.fromstring(texto)
    except ET.ParseError as exc:
        raise ErrorFormato(f"El archivo .jff no es un XML válido: {exc}") from exc
    tipo = (raiz.findtext("type") or "").strip()
    if raiz.tag != "structure" or tipo != "grammar":
        raise ErrorFormato(f"El archivo es de tipo «{tipo or 'desconocido'}»; aquí se abren gramáticas "
                           "(<type>grammar</type>).")
    g = Gramatica(nombre=nombre)
    for p in raiz.iter("production"):
        izq = (p.findtext("left") or "").strip()
        if not (len(izq) == 1 and es_variable(izq)):
            raise ErrorFormato(f"El lado izquierdo «{izq}» no es una sola variable: no es una gramática "
                               "independiente del contexto.")
        if not g.producciones:
            g.inicial = izq
            g.variables.append(izq)
        try:
            g.agregar(izq, simbolos(p.findtext("right") or ""))
        except ErrorGramatica as exc:
            raise ErrorFormato(str(exc)) from exc
    if not g.producciones:
        raise ErrorFormato("La gramática no tiene producciones.")
    return g


def para_jflap(g: Gramatica) -> tuple[Gramatica, dict[str, str]]:
    """La misma gramática con variables de una letra y con S como símbolo inicial."""
    largas = [v for v in g.variables if len(v) > 1]
    if not largas and g.inicial == "S":
        return g, {}
    usadas = {v for v in g.variables if len(v) == 1}
    libres = [c for c in LETRAS if c not in usadas]
    if len(libres) < len(largas):
        raise ErrorFormato(f"La gramática tiene {len(g.variables)} variables y JFLAP sólo admite 26 letras.")
    mapa = dict(zip(largas, libres))
    inicial = mapa.get(g.inicial, g.inicial)
    if inicial != "S":
        # Se intercambian los nombres del símbolo inicial y de S (si S ya se usaba).
        cambio = {inicial: "S", "S": inicial}
        mapa = {v: cambio.get(c, c) for v, c in mapa.items()}
        for v in ("S", g.inicial):
            if len(v) == 1 and (v in g.variables or v == g.inicial):
                mapa[v] = cambio[v]
    h = Gramatica(inicial=mapa.get(g.inicial, g.inicial), nombre=g.nombre, descripcion=g.descripcion)
    h.variables.append(h.inicial)
    for p in g.producciones:
        h.agregar(mapa.get(p.izq, p.izq), tuple(mapa.get(s, s) for s in p.der))
    return h, mapa


def escribir_jff_gramatica(g: Gramatica) -> str:
    h, _ = para_jflap(g)
    raiz = ET.Element("structure")
    ET.SubElement(raiz, "type").text = "grammar"
    raiz.append(ET.Comment("Lista de producciones; el símbolo inicial es el lado izquierdo de la primera."))
    orden = [p for p in h.producciones if p.izq == h.inicial] + [p for p in h.producciones if p.izq != h.inicial]
    for p in orden:
        nodo = ET.SubElement(raiz, "production")
        ET.SubElement(nodo, "left").text = p.izq
        ET.SubElement(nodo, "right").text = "".join(p.der) or None
    ET.indent(raiz, space="\t")
    return ('<?xml version="1.0" encoding="UTF-8" standalone="no"?><!--Created with AutómataLab.-->\n'
            + ET.tostring(raiz, encoding="unicode") + "\n")
