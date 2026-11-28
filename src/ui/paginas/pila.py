"""Autómatas de pila: definición, dibujo y simulación gráfica (Práctica 6).

La pantalla sólo muestra lo que calcula :mod:`core.pila`: el recorrido, las
configuraciones exploradas y los cuadros de la animación. El diagrama usa el
mismo lienzo de la Práctica 5.
"""

from __future__ import annotations

from typing import Optional

import flet as ft

from core import ejemplos_pila
from core.pila import (CRITERIOS, FINAL, AutomataPila, CuadroPila, ErrorPila, ResultadoPila, cuadros, desde_texto,
                       grafo, mostrar, simular, transiciones_texto)
from formatos.jff import ErrorFormato
from formatos.pila_fmt import cargar_pila, escribir_jff_pila, escribir_json_pila
from ui.componentes.comunes import (aviso, boton, boton_icono, campo, chip, pestanas, refrescar, tarjeta, texto,
                                    titulo_pagina)
from ui.componentes.lienzo import Lienzo
from ui.estado import Estado
from ui.geometria import una_por_linea
from ui.tema import FUENTE_MONO, RADIO_CHICO, T, alfa

PESTANAS = [("recorrido", "Recorrido"), ("configuraciones", "Configuraciones"), ("lote", "Varias cadenas")]


class PaginaPila:
    def __init__(self, estado: Estado):
        self.estado = estado
        estado.contexto_ia = self._contexto_ia
        if not estado.pilas:
            estado.pilas = ejemplos_pila.todos()
            estado.indice_pila = 0
        self.pestana = estado.recuperar("pila.pestana", "recorrido")
        self.resultado: Optional[ResultadoPila] = None
        self.cuadros: list[CuadroPila] = []
        self.k = 0

        self.lienzo = Lienzo(None, editable=False, alto=430)
        self.lienzo.resumir = una_por_linea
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

        self.entrada = campo("Cadena de entrada", estado.recuperar("pila.cadena", "aabb"),
                             "λ o vacío para la cadena vacía", al_enviar=lambda e: self.simular(), expand=True)
        self.controles = ft.Container()
        self.cinta = ft.Container()
        self.panel_pila = ft.Container()
        self.banner = ft.Container()
        self.inferior = ft.Column(spacing=12)
        self.lote = campo("Una cadena por línea", estado.recuperar("pila.lote", "ab\naabb\naab\nλ\nabab"),
                          multiline=True, min_lines=6, max_lines=12)
        self.tabla_lote = ft.Column(spacing=4)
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
        self.lienzo.usar(grafo(a))
        self._construir_selector()
        self._construir_resumen()
        self.simular(registrar=False)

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
    # Simulación
    # ------------------------------------------------------------------
    def simular(self, registrar: bool = True) -> None:
        cadena = self.entrada.value or ""
        self.estado.recordar("pila.cadena", cadena)
        self.resultado = simular(self.a, cadena)
        self.cuadros = cuadros(self.resultado)
        self.k = len(self.cuadros) - 1
        if registrar:
            r = self.resultado
            self.estado.registrar(f"«{mostrar(r.cadena)}» {'aceptada' if r.aceptada else 'rechazada'} por "
                                  f"«{self.a.nombre}»", ft.Icons.LAYERS, T.exito if r.aceptada else T.error)
        self._actualizar()

    def ir(self, k: int) -> None:
        self.k = max(0, min(k, len(self.cuadros) - 1))
        self._actualizar()

    @property
    def cuadro(self) -> CuadroPila:
        return self.cuadros[self.k]

    def _actualizar(self) -> None:
        c = self.cuadro
        color = (T.exito if c.veredicto else T.error) if c.veredicto is not None else T.acento
        self.lienzo.resaltar({c.estado}, {c.arista} if c.arista else set(), color)
        self._construir_controles()
        self._construir_cinta()
        self._construir_pila()
        self._construir_banner()
        self._construir_inferior()
        refrescar(self.controles, self.cinta, self.panel_pila, self.banner, self.inferior)

    def _construir_controles(self) -> None:
        n = len(self.cuadros) - 1
        self.controles.content = ft.Row([
            boton("Simular", lambda e: self.simular(), ft.Icons.PLAY_ARROW_ROUNDED),
            ft.Container(ft.Row([
                boton_icono(ft.Icons.FIRST_PAGE, lambda e: self.ir(0), "Configuración inicial"),
                boton_icono(ft.Icons.CHEVRON_LEFT, lambda e: self.ir(self.k - 1), "Transición anterior"),
                boton_icono(ft.Icons.CHEVRON_RIGHT, lambda e: self.ir(self.k + 1), "Transición siguiente"),
                boton_icono(ft.Icons.LAST_PAGE, lambda e: self.ir(n), "Configuración final"),
            ], spacing=0, tight=True), border_radius=11, bgcolor=T.superficie_2, border=ft.Border.all(1, T.borde)),
            chip(f"transición {self.k} / {n}", T.primario, mono=True),
        ], spacing=10, wrap=True, vertical_alignment=ft.CrossAxisAlignment.CENTER)

    def _construir_cinta(self) -> None:
        c = self.cuadro
        r = self.resultado
        celdas = []
        for i, s in enumerate(r.cadena):
            leido = i < len(c.leido)
            actual = c.transicion is not None and c.transicion.lee and i == len(c.leido) - 1
            color = T.primario if actual else (T.texto_3 if leido else T.texto)
            celdas.append(ft.Container(
                texto(s, 16, color, mono=True, peso=ft.FontWeight.W_700), width=44, height=44,
                alignment=ft.Alignment.CENTER, border_radius=8,
                bgcolor=alfa(color, 0.16) if actual else (T.superficie_2 if leido else T.superficie_3),
                border=ft.Border.all(2 if actual else 1, color if actual else T.borde)))
        if not r.cadena:
            celdas.append(ft.Container(texto("λ", 16, T.lambda_, mono=True, peso=ft.FontWeight.W_700), width=44,
                                       height=44, alignment=ft.Alignment.CENTER, border_radius=8,
                                       bgcolor=alfa(T.lambda_, 0.12), border=ft.Border.all(1, alfa(T.lambda_, 0.4))))
        self.cinta.content = ft.Column([
            ft.Row([ft.Icon(ft.Icons.STRAIGHTEN, size=16, color=T.texto_3),
                    texto("Cinta de entrada", 13, T.texto_2, peso=ft.FontWeight.W_600)], spacing=8),
            ft.Row(celdas, spacing=6, scroll=ft.ScrollMode.AUTO),
            ft.Row([texto("Leído:", 12.5, T.texto_3), texto(mostrar(c.leido), 13, T.primario, mono=True,
                                                            peso=ft.FontWeight.W_700),
                    texto("Entrada pendiente:", 12.5, T.texto_3),
                    texto(mostrar(c.pendiente), 13, T.texto, mono=True, peso=ft.FontWeight.W_700)], spacing=8),
        ], spacing=10)

    def _construir_pila(self) -> None:
        c = self.cuadro
        celdas = []
        for i, s in enumerate(c.pila):            # el tope primero, arriba
            tope = i == 0
            celdas.append(ft.Container(
                ft.Row([texto(s, 15, T.primario if tope else T.texto, mono=True, peso=ft.FontWeight.W_700),
                        *([texto("← tope", 11.5, T.primario)] if tope else [])],
                       spacing=10, alignment=ft.MainAxisAlignment.CENTER),
                width=150, height=34, border_radius=6, alignment=ft.Alignment.CENTER,
                bgcolor=alfa(T.primario, 0.14) if tope else T.superficie_2,
                border=ft.Border.all(2 if tope else 1, T.primario if tope else T.borde)))
        if not c.pila:
            celdas.append(texto("La pila está vacía.", 13, T.texto_3))
        filas = [
            self._fila("Estado", c.estado, T.acento),
            self._fila("Transición", c.transicion.texto() if c.transicion else "—"),
            self._fila("Operación", c.operacion()),
            self._fila("Tope", mostrar(c.tope), T.primario),
            self._fila("Pila (fondo → tope)", mostrar(c.pila_visible)),
        ]
        self.panel_pila.content = ft.Column([
            *filas,
            ft.Row([texto("Contenido de la pila", 12.5, T.texto_3, width=140),
                    ft.Column(celdas, spacing=3)], spacing=8, vertical_alignment=ft.CrossAxisAlignment.START),
        ], spacing=8)

    def _fila(self, etiqueta: str, valor: str, color: Optional[str] = None) -> ft.Control:
        return ft.Row([texto(etiqueta, 12.5, T.texto_3, width=140),
                       ft.Text(valor, size=13, color=color or T.texto, font_family=FUENTE_MONO, selectable=True,
                               expand=True)], spacing=8, vertical_alignment=ft.CrossAxisAlignment.START)

    def _construir_banner(self) -> None:
        r = self.resultado
        if self.cuadro.veredicto is None:
            self.banner.content = aviso("Recorrido en curso: avance con ▶ o vaya al final con ⏭.", "info",
                                        ft.Icons.HOURGLASS_TOP)
            return
        ok = r.aceptada
        self.banner.content = ft.Container(
            ft.Row([ft.Icon(ft.Icons.CHECK_CIRCLE if ok else ft.Icons.CANCEL, color=T.exito if ok else T.error,
                            size=30),
                    ft.Column([texto("CADENA ACEPTADA" if ok else "CADENA RECHAZADA", 16,
                                     T.exito if ok else T.error, peso=ft.FontWeight.W_800),
                               texto(r.explicacion(self.a), 12.5, T.texto_2)], spacing=2, expand=True),
                    ft.TextButton("¿Por qué?", icon=ft.Icons.AUTO_AWESOME,
                                  tooltip="Pedir al asistente de IA que explique el resultado",
                                  on_click=lambda e: self.estado.preguntar_ia(
                                      "¿Por qué esta cadena se " + ("aceptó" if ok else "rechazó")
                                      + " en el autómata de pila? Explícalo con la pila en cada paso."))],
                   spacing=12),
            padding=16, border_radius=12, bgcolor=alfa(T.exito if ok else T.error, 0.1),
            border=ft.Border.all(1, alfa(T.exito if ok else T.error, 0.4)))

    # ------------------------------------------------------------------
    # Pestañas inferiores
    # ------------------------------------------------------------------
    def _cambiar_pestana(self, clave: str) -> None:
        self.pestana = clave
        self.estado.recordar("pila.pestana", clave)
        self._construir_inferior()
        refrescar(self.inferior)

    def _construir_inferior(self) -> None:
        contenido = {"recorrido": self._recorrido, "configuraciones": self._configuraciones,
                     "lote": self._lote}[self.pestana]()
        self.inferior.controls = [pestanas(PESTANAS, self.pestana, self._cambiar_pestana), contenido]

    def _tabla(self, filas: list[list[str]], anchos: list[int], resaltada: int = -1,
               al_pulsar=None, colores: Optional[dict[int, str]] = None) -> ft.Control:
        controles = []
        for i, fila in enumerate(filas):
            cabecera = i == 0
            color = (colores or {}).get(i)
            controles.append(ft.Container(
                ft.Row([ft.Text(str(v), width=w, size=12, font_family=FUENTE_MONO, selectable=not al_pulsar,
                                color=T.texto_3 if cabecera else (color or T.texto),
                                weight=ft.FontWeight.W_700 if cabecera else None)
                        for v, w in zip(fila, anchos)], spacing=6),
                padding=ft.Padding.symmetric(horizontal=8, vertical=5), border_radius=6,
                bgcolor=T.superficie_2 if cabecera else (T.primario_suave if i == resaltada else None),
                on_click=(lambda e, k=i - 1: al_pulsar(k)) if al_pulsar and not cabecera else None))
        return ft.Row([ft.Column(controles, spacing=1)], scroll=ft.ScrollMode.AUTO)

    def _recorrido(self) -> ft.Control:
        filas = [["#", "Estado", "Entrada pendiente", "Pila (fondo → tope)", "Transición", "Operación"]]
        for c in self.cuadros:
            filas.append([str(c.indice), c.estado, mostrar(c.pendiente), mostrar(c.pila_visible),
                          c.transicion.etiqueta if c.transicion else "—", c.operacion()])
        titulo = ("Recorrido que acepta la cadena" if self.resultado.aceptada else
                  "Recorrido que más entrada consumió (ninguno acepta)")
        return ft.Column([
            texto(f"{titulo}. Haga clic en una fila para ir a ese paso.", 12.5, T.texto_3),
            self._tabla(filas, [34, 70, 140, 170, 130, 260], self.k + 1, self.ir),
        ], spacing=8)

    def _configuraciones(self) -> ft.Control:
        r = self.resultado
        en_recorrido = {c.id for c in r.recorrido}
        filas = [["Nivel", "#", "Estado", "Entrada pendiente", "Pila (fondo → tope)", "Viene de", "Transición"]]
        colores = {}
        limite = 400
        for c in r.configuraciones[:limite]:
            if c.id in en_recorrido:
                colores[len(filas)] = T.primario
            filas.append([str(c.nivel), str(c.id), c.estado, mostrar(r.pendiente(c)), mostrar(c.pila[::-1]),
                          "—" if c.padre is None else f"#{c.padre}", c.transicion.etiqueta if c.transicion else "—"])
        extra = ([texto(f"… y {len(r.configuraciones) - limite} configuraciones más.", 12, T.texto_3)]
                 if len(r.configuraciones) > limite else [])
        return ft.Column([
            texto("Cada configuración es un estado, la entrada pendiente y la pila. Se exploran todos los recorridos "
                  f"a la vez, por niveles (número de transiciones). En total: {len(r.configuraciones)} "
                  "configuraciones distintas; en color, las del recorrido mostrado.", 12.5, T.texto_3),
            self._tabla(filas, [44, 40, 70, 140, 170, 70, 130], colores=colores),
            *extra,
        ], spacing=8)

    def _lote(self) -> ft.Control:
        return ft.Column([
            ft.ResponsiveRow([
                ft.Container(ft.Column([self.lote,
                                        boton("Validar todas", lambda e: self.validar_lote(), ft.Icons.CHECKLIST)],
                                       spacing=10), col={"xs": 12, "md": 5}),
                ft.Container(self.tabla_lote, col={"xs": 12, "md": 7}),
            ], spacing=16, run_spacing=12),
        ])

    def validar_lote(self) -> None:
        self.estado.recordar("pila.lote", self.lote.value or "")
        lineas = [x.strip() for x in (self.lote.value or "").splitlines() if x.strip()]
        filas = [["Cadena", "Resultado", "Configuraciones"]]
        colores = {}
        for w in lineas:
            r = simular(self.a, w)
            colores[len(filas)] = T.exito if r.aceptada else T.error
            filas.append([w, "acepta" if r.aceptada else ("rechaza (límite)" if r.limite else "rechaza"),
                          str(len(r.configuraciones))])
        self.tabla_lote.controls = [self._tabla(filas, [160, 140, 120], colores=colores)]
        refrescar(self.tabla_lote)

    # ------------------------------------------------------------------
    def _refrescar_todo(self) -> None:
        refrescar(self.selector, self.campo_estados, self.campo_inicial, self.campo_finales, self.campo_simbolo,
                  self.criterio, self.campo_transiciones, self.resumen, self.error_definicion)

    def _contexto_ia(self) -> str:
        a = self.a
        partes = [f"Autómata de pila «{a.nombre}» ({a.tipo}).", a.definicion(),
                  "Transiciones (origen, lee, saca / mete -> destino; el primer símbolo de mete queda en el tope):",
                  transiciones_texto(a)]
        if self.resultado is not None:
            c = self.cuadro
            partes.append(f"Cadena simulada: «{mostrar(self.resultado.cadena)}». "
                          f"{self.resultado.explicacion(a)}")
            partes.append(f"Paso mostrado {c.indice}: estado {c.estado}, entrada pendiente {mostrar(c.pendiente)}, "
                          f"pila (fondo → tope) {mostrar(c.pila_visible)}, {c.operacion()}.")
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
        entrada = tarjeta(ft.Column([self.entrada, self.controles], spacing=12), "Simulación",
                          ft.Icons.KEYBOARD_OUTLINED)
        izquierda = ft.Column([self.lienzo.control, tarjeta(self.cinta)], spacing=14)
        derecha = ft.Column([self.banner, tarjeta(self.panel_pila, "Paso actual", ft.Icons.LAYERS)], spacing=14)
        return ft.Column([
            titulo_pagina("Autómatas de pila",
                          "Defina el autómata, simule una cadena y siga el estado y la pila transición por transición.",
                          ft.Icons.LAYERS_ROUNDED, "Práctica 6"),
            definicion,
            entrada,
            ft.ResponsiveRow([ft.Container(izquierda, col={"xs": 12, "lg": 7}),
                              ft.Container(derecha, col={"xs": 12, "lg": 5})], spacing=16, run_spacing=16),
            tarjeta(self.inferior),
        ], spacing=20, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)


def construir(estado: Estado) -> ft.Control:
    return PaginaPila(estado).vista()
