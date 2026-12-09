"""Autómatas de pila: definición, dibujo y simulación gráfica (Práctica 6).

La pantalla sólo muestra lo que calcula :mod:`core.pila`. La simulación gráfica
(lienzo de la Práctica 5, avance por transición, pila y configuraciones) está en
:class:`ui.componentes.simulador_pila.SimuladorPila`, que comparte con la
pantalla de gramáticas.
"""

from __future__ import annotations

import flet as ft

from core import ejemplos_pila
from core.pila import CRITERIOS, FINAL, AutomataPila, ErrorPila, desde_texto, transiciones_texto
from formatos.jff import ErrorFormato
from formatos.pila_fmt import cargar_pila, escribir_jff_pila, escribir_json_pila
from ui.componentes.comunes import aviso, boton, campo, chip, refrescar, tarjeta, texto, titulo_pagina
from ui.componentes.simulador_pila import SimuladorPila
from ui.estado import Estado
from ui.tema import RADIO_CHICO, T


class PaginaPila:
    def __init__(self, estado: Estado):
        self.estado = estado
        estado.contexto_ia = self._contexto_ia
        if not estado.pilas:
            estado.pilas = ejemplos_pila.todos()
            estado.indice_pila = 0
        self.simulador = SimuladorPila(estado, "pila")
        self.selector = ft.Container()
        self.campo_estados = campo("Estados (Q)", ayuda="Separados por comas o espacios")
        self.campo_inicial = campo("Estado inicial (q0)")
        self.campo_finales = campo("Estados finales (F)", ayuda="Puede quedar vacío si acepta por pila vacía")
        self.campo_simbolo = campo("Símbolo inicial de pila (Z0)", ayuda="Un carácter")
        self.criterio = ft.Dropdown(label="Criterio de aceptación", dense=True, border_radius=RADIO_CHICO,
                                    border_color=T.borde,
                                    options=[ft.DropdownOption(key=k, text=v) for k, v in CRITERIOS.items()])
        self.campo_transiciones = campo(
            "Transiciones (una por línea)", multiline=True, min_lines=6, max_lines=14,
            ayuda="origen, lee, saca / mete -> destino   ·   λ = no lee, no saca o no mete   ·   "
                  "el primer símbolo de «mete» queda en el tope")
        self.resumen = ft.Container()
        self.error_definicion = ft.Container()
        self._usar_automata()

    @property
    def a(self) -> AutomataPila:
        return self.estado.pilas[self.estado.indice_pila]

    # ------------------------------------------------------------------
    # Elegir, definir, importar y exportar
    # ------------------------------------------------------------------
    def _construir_selector(self) -> None:
        self.selector.content = ft.Row([
            ft.Dropdown(value=str(self.estado.indice_pila), label="Autómata de pila", width=330, dense=True,
                        border_radius=RADIO_CHICO, border_color=T.borde,
                        options=[ft.DropdownOption(key=str(i), text=f"{x.nombre}  ·  {x.tipo}")
                                 for i, x in enumerate(self.estado.pilas)],
                        on_select=lambda e: self._elegir(int(e.control.value))),
            boton("Nuevo", lambda e: self.nuevo(), ft.Icons.ADD, "secundario"),
            boton("Importar .jff / .json", self.importar, ft.Icons.UPLOAD_FILE, "secundario"),
            boton("Exportar .jff", self._exportar_jff, ft.Icons.DOWNLOAD_ROUNDED, "fantasma"),
            boton("Exportar .json", self._exportar_json, ft.Icons.DOWNLOAD_ROUNDED, "fantasma"),
        ], spacing=10, wrap=True, vertical_alignment=ft.CrossAxisAlignment.CENTER)

    def _elegir(self, i: int) -> None:
        self.estado.indice_pila = i
        self._usar_automata()
        self._refrescar_todo()

    def _usar_automata(self) -> None:
        a = self.a
        self.campo_estados.value = ", ".join(a.estados)
        self.campo_inicial.value = a.inicial or ""
        self.campo_finales.value = ", ".join(q for q in a.estados if q in a.aceptacion)
        self.campo_simbolo.value = a.simbolo_inicial
        self.criterio.value = a.criterio
        self.campo_transiciones.value = transiciones_texto(a)
        self.error_definicion.content = None
        self._construir_selector()
        self._construir_resumen()
        self.simulador.usar(a)

    def _construir_resumen(self) -> None:
        a = self.a
        self.resumen.content = ft.Column([
            ft.Row([chip(a.tipo, T.acento if a.es_determinista() else T.primario),
                    chip(f"Σ = {{{', '.join(a.alfabeto)}}}", T.texto_2, mono=True),
                    chip(f"Γ = {{{', '.join(a.alfabeto_pila)}}}", T.texto_2, mono=True),
                    chip(f"Z0 = {a.simbolo_inicial}", T.texto_2, mono=True),
                    chip(f"acepta por {CRITERIOS[a.criterio].lower()}", T.exito)], spacing=8, wrap=True),
            *([texto(a.descripcion, 12.5, T.texto_3)] if a.descripcion else []),
        ], spacing=8)

    def aplicar_definicion(self, e=None) -> None:
        anterior = self.a
        try:
            nuevo = desde_texto(self.campo_estados.value or "", self.campo_inicial.value or "",
                                self.campo_finales.value or "", self.campo_simbolo.value or "",
                                self.criterio.value or FINAL, self.campo_transiciones.value or "", anterior.nombre)
        except ErrorPila as exc:
            self.error_definicion.content = aviso(str(exc), "error")
            refrescar(self.error_definicion)
            return
        nuevo.descripcion = anterior.descripcion
        nuevo.posiciones = {q: p for q, p in anterior.posiciones.items() if q in nuevo.estados}
        self.estado.pilas[self.estado.indice_pila] = nuevo
        self.estado.registrar(f"Autómata de pila «{nuevo.nombre}» actualizado", ft.Icons.LAYERS)
        self._usar_automata()
        self._refrescar_todo()
        self.estado.notificar("Definición aplicada.", "exito")

    def nuevo(self) -> None:
        a = AutomataPila(estados=["q0", "q1"], inicial="q0", aceptacion={"q1"}, nombre=self._nombre_libre())
        a.agregar("q0", "", "Z", "Z", "q1")
        self.estado.pilas.append(a)
        self._elegir(len(self.estado.pilas) - 1)

    def _nombre_libre(self, base: str = "Autómata de pila") -> str:
        nombres, k, nombre = {x.nombre for x in self.estado.pilas}, 2, base
        while nombre in nombres:
            nombre, k = f"{base} ({k})", k + 1
        return nombre

    async def importar(self, e=None) -> None:
        archivo = await self.estado.abrir(["jff", "json"])
        if archivo is None:
            return
        nombre, datos = archivo
        try:
            a = cargar_pila(nombre, datos)
        except ErrorFormato as exc:
            self.estado.notificar(str(exc), "error")
            return
        a.nombre = self._nombre_libre(a.nombre)
        self.estado.pilas.append(a)
        self.estado.registrar(f"Importado «{nombre}»", ft.Icons.UPLOAD_FILE)
        self._elegir(len(self.estado.pilas) - 1)

    async def _exportar_jff(self, e=None) -> None:
        await self.exportar("jff")

    async def _exportar_json(self, e=None) -> None:
        await self.exportar("json")

    async def exportar(self, extension: str) -> None:
        contenido = escribir_jff_pila(self.a) if extension == "jff" else escribir_json_pila(self.a)
        base = "".join(c if c.isalnum() or c in "-_" else "_" for c in self.a.nombre).strip("_") or "automata_pila"
        await self.estado.guardar(f"{base}.{extension}", contenido, [extension])

    # ------------------------------------------------------------------
    def _refrescar_todo(self) -> None:
        refrescar(self.selector, self.campo_estados, self.campo_inicial, self.campo_finales, self.campo_simbolo,
                  self.criterio, self.campo_transiciones, self.resumen, self.error_definicion)

    def _contexto_ia(self) -> str:
        a = self.a
        partes = [f"Autómata de pila «{a.nombre}» ({a.tipo}).", a.definicion(),
                  "Transiciones (origen, lee, saca / mete -> destino; el primer símbolo de mete queda en el tope):",
                  transiciones_texto(a), self.simulador.contexto()]
        return "\n".join(partes)

    def vista(self) -> ft.Control:
        definicion = tarjeta(ft.Column([
            self.selector,
            self.resumen,
            ft.ResponsiveRow([
                ft.Container(self.campo_estados, col={"xs": 12, "md": 4}),
                ft.Container(self.campo_inicial, col={"xs": 6, "md": 2}),
                ft.Container(self.campo_finales, col={"xs": 6, "md": 2}),
                ft.Container(self.campo_simbolo, col={"xs": 6, "md": 2}),
                ft.Container(self.criterio, col={"xs": 6, "md": 2}),
            ], spacing=12, run_spacing=12),
            self.campo_transiciones,
            self.error_definicion,
            ft.Row([boton("Aplicar definición", self.aplicar_definicion, ft.Icons.CHECK)]),
        ], spacing=12), "Definición del autómata", ft.Icons.EDIT_NOTE)
        return ft.Column([
            titulo_pagina("Autómatas de pila",
                          "Defina el autómata, simule una cadena y siga el estado y la pila transición por transición.",
                          ft.Icons.LAYERS_ROUNDED, "Práctica 6"),
            definicion,
            *self.simulador.vista(),
        ], spacing=20, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)


def construir(estado: Estado) -> ft.Control:
    return PaginaPila(estado).vista()
