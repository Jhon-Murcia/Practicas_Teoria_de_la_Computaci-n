"""Máquinas de Turing: definición, dibujo, simulación paso a paso y máquina universal (Práctica 8).

La lógica está en :mod:`core.turing` y :mod:`core.universal`; esta pantalla sólo
muestra lo que calculan. El diagrama usa el lienzo de la Práctica 5.
"""

from __future__ import annotations

import asyncio
from typing import Optional

import flet as ft

from core import ejemplos_turing
from core.turing import (ACEPTA, INCONCLUSO, LIMITE_PASOS, ErrorTuring, MaquinaTuring, PasoMT, ResultadoMT,
                         desde_texto, grafo, reporte, reporte_markdown, simular, transiciones_texto)
from core.universal import (ErrorCodigo, Numeracion, cinta_decodificada, codificar, codificar_maquina,
                            codigo_transicion, ejecutar)
from formatos.jff import ErrorFormato
from formatos.turing_fmt import escribir_jff_turing, leer_jff_turing
from ui.componentes.comunes import (aviso, boton, boton_icono, campo, chip, pestanas, refrescar, tarjeta, texto,
                                    titulo_pagina)
from ui.componentes.lienzo import Lienzo
from ui.componentes.simulador_pila import tabla
from ui.estado import Estado
from ui.geometria import una_por_linea
from ui.tema import FUENTE_MONO, RADIO_CHICO, T, alfa

VISTAS = [("maquina", "Máquina de Turing"), ("universal", "Máquina universal")]
INFERIOR = [("descripciones", "Descripciones instantáneas"), ("lote", "Varias cadenas")]


def color_resultado(r: str) -> str:
    return {ACEPTA: T.exito, INCONCLUSO: T.aviso}.get(r, T.error)


def titulo_resultado(r: str) -> str:
    return {ACEPTA: "ACEPTA", INCONCLUSO: "INCONCLUSO"}.get(r, "RECHAZA")


class PaginaTuring:
    def __init__(self, estado: Estado):
        self.estado = estado
        estado.contexto_ia = self._contexto_ia
        if not estado.maquinas:
            estado.maquinas = ejemplos_turing.todos()
            estado.indice_maquina = 0
        self.vista_actual = estado.recuperar("mt.vista", "maquina")
        self.selector_vista = ft.Container()
        self.cuerpo = ft.Column(spacing=20)

        # Definición
        self.selector = ft.Container()
        self.campo_estados = campo("Estados (Q)")
        self.campo_entrada = campo("Alfabeto de entrada (Σ)")
        self.campo_cinta = campo("Alfabeto de cinta (Γ)", ayuda="Σ y el blanco se agregan solos")
        self.campo_blanco = campo("Blanco (B)", ayuda="Un carácter que no esté en Σ")
        self.campo_inicial = campo("Estado inicial (q0)")
        self.campo_aceptacion = campo("Estados de aceptación (F)")
        self.campo_transiciones = campo("Transiciones (una por línea)", multiline=True, min_lines=6, max_lines=16,
                                        ayuda="estado, símbolo > siguiente, escribe, L o R   ·   ejemplo: "
                                              "q0, a > q1, X, R", expand=True)
        self.resumen = ft.Container()
        self.error = ft.Container()
        self.panel_tabla = ft.Container()

        # Simulación
        self.lienzo = Lienzo(None, editable=False, alto=420)
        self.lienzo.resumir = una_por_linea
        self.entrada = campo("Cadena de entrada", estado.recuperar("mt.cadena", "aabbcc"),
                             "λ o vacío para la cadena vacía", al_enviar=lambda e: self.simular(), expand=True)
        self.limite = campo("Límite de pasos", str(estado.recuperar("mt.limite", LIMITE_PASOS)), width=170)
        self.resultado: Optional[ResultadoMT] = None
        self.k = 0
        self.corriendo = False
        self.controles = ft.Container()
        self.banner = ft.Container()
        self.panel_paso = ft.Container()
        self.cinta = ft.Container()
        self.pestana = estado.recuperar("mt.pestana", "descripciones")
        self.inferior = ft.Column(spacing=12)
        self.lote = campo("Una cadena por línea", estado.recuperar("mt.lote", "λ\nabc\naabbcc\naabc\nabcabc"),
                          multiline=True, min_lines=6, max_lines=12)
        self.salida_lote = ft.Column(spacing=10)
        self.filas_lote = []

        # Máquina universal
        self.cadena_universal = campo("Cadena para la máquina elegida", estado.recuperar("mt.cadena_u", "abc"),
                                      expand=True)
        self.codigo = campo("Código que recibe la universal (ceros y unos)", "", multiline=True, min_lines=3,
                            max_lines=8, expand=True)
        self.salida_universal = ft.Column(spacing=14)
        self._numeracion: Optional[Numeracion] = None   # la de la máquina codificada, para decodificar la cinta 2

        self._usar_maquina()
        self._construir()

    @property
    def m(self) -> MaquinaTuring:
        return self.estado.maquinas[self.estado.indice_maquina]

    # ------------------------------------------------------------------
    def _construir(self) -> None:
        self.selector_vista.content = pestanas(VISTAS, self.vista_actual, self._cambiar_vista)
        self.cuerpo.controls = self._vista_maquina() if self.vista_actual == "maquina" else self._vista_universal()

    def _cambiar_vista(self, clave: str) -> None:
        self.vista_actual = clave
        self.estado.recordar("mt.vista", clave)
        self.corriendo = False
        self._construir()
        refrescar(self.selector_vista, self.cuerpo)

    # ------------------------------------------------------------------
    # Definición
    # ------------------------------------------------------------------
    def _construir_selector(self) -> None:
        self.selector.content = ft.Row([
            ft.Dropdown(value=str(self.estado.indice_maquina), label="Máquina", width=330, dense=True,
                        border_radius=RADIO_CHICO, border_color=T.borde,
                        options=[ft.DropdownOption(key=str(i), text=x.nombre)
                                 for i, x in enumerate(self.estado.maquinas)],
                        on_select=lambda e: self._elegir(int(e.control.value))),
            boton("Nueva", lambda e: self.nueva(), ft.Icons.ADD, "secundario"),
            boton("Importar .jff", self.importar, ft.Icons.UPLOAD_FILE, "secundario"),
            boton("Exportar .jff", self.exportar, ft.Icons.DOWNLOAD_ROUNDED, "fantasma"),
        ], spacing=10, wrap=True, vertical_alignment=ft.CrossAxisAlignment.CENTER)

    def _elegir(self, i: int) -> None:
        self.estado.indice_maquina = i
        self.corriendo = False
        self._usar_maquina()
        self._refrescar_definicion()

    def _usar_maquina(self, notas: Optional[list[str]] = None) -> None:
        m = self.m
        self.campo_estados.value = ", ".join(m.estados)
        self.campo_entrada.value = ", ".join(m.alfabeto_entrada)
        self.campo_cinta.value = ", ".join(m.alfabeto_cinta)
        self.campo_blanco.value = m.blanco
        self.campo_inicial.value = m.inicial or ""
        self.campo_aceptacion.value = ", ".join(q for q in m.estados if q in m.aceptacion)
        self.campo_transiciones.value = transiciones_texto(m)
        self.error.content = ft.Column([aviso(n, "info") for n in notas], spacing=8) if notas else None
        self._construir_selector()
        self.resumen.content = ft.Column([
            ft.Row([chip(f"|Q| = {len(m.estados)}", T.texto_2, mono=True),
                    chip(f"Σ = {{{', '.join(m.alfabeto_entrada)}}}", T.texto_2, mono=True),
                    chip(f"Γ = {{{', '.join(m.alfabeto_cinta)}}}", T.texto_2, mono=True),
                    chip(f"B = {m.blanco}", T.texto_2, mono=True),
                    chip(f"{len(m.transiciones)} transiciones", T.texto_2),
                    chip("determinista", T.exito)], spacing=8, wrap=True),
            *([texto(m.descripcion, 12.5, T.texto_3)] if m.descripcion else []),
        ], spacing=8)
        filas = m.tabla()
        self.panel_tabla.content = ft.Column([
            texto("Una fila por estado y una columna por símbolo de cinta; cada celda es (siguiente, escribe, "
                  "movimiento). → marca el inicial y * los de aceptación; — es que la máquina se detiene.",
                  12.5, T.texto_3),
            tabla(filas, [90] + [130] * (len(filas[0]) - 1)),
        ], spacing=10)
        self.lienzo.usar(grafo(m))
        self.simular(registrar=False)

    def _refrescar_definicion(self) -> None:
        refrescar(self.selector, self.campo_estados, self.campo_entrada, self.campo_cinta, self.campo_blanco,
                  self.campo_inicial, self.campo_aceptacion, self.campo_transiciones, self.resumen, self.error,
                  self.panel_tabla)

    def aplicar(self, e=None) -> None:
        anterior = self.m
        try:
            nueva = desde_texto(self.campo_estados.value or "", self.campo_entrada.value or "",
                                self.campo_cinta.value or "", self.campo_blanco.value or "",
                                self.campo_inicial.value or "", self.campo_aceptacion.value or "",
                                self.campo_transiciones.value or "", anterior.nombre)
        except ErrorTuring as exc:
            self.error.content = aviso(str(exc), "error")
            refrescar(self.error)
            return
        nueva.descripcion = anterior.descripcion
        nueva.posiciones = {q: p for q, p in anterior.posiciones.items() if q in nueva.estados}
        self.estado.maquinas[self.estado.indice_maquina] = nueva
        self.estado.registrar(f"Máquina de Turing «{nueva.nombre}» actualizada", ft.Icons.MEMORY)
        self._usar_maquina()
        self._refrescar_definicion()
        self.estado.notificar("Definición aplicada.", "exito")

    def nueva(self) -> None:
        nombres = {x.nombre for x in self.estado.maquinas}
        nombre, k = "Máquina de Turing", 2
        while nombre in nombres:
            nombre, k = f"Máquina de Turing ({k})", k + 1
        m = desde_texto("q0 q1", "a", "a B", "B", "q0", "q1", "q0, a > q0, a, R\nq0, B > q1, B, L", nombre)
        self.estado.maquinas.append(m)
        self._elegir(len(self.estado.maquinas) - 1)

    async def importar(self, e=None) -> None:
        archivo = await self.estado.abrir(["jff"])
        if archivo is None:
            return
        nombre, datos = archivo
        notas: list[str] = []
        try:
            m = leer_jff_turing(datos, nombre.rsplit(".", 1)[0], notas)
        except ErrorFormato as exc:
            self.estado.notificar(str(exc), "error")
            return
        notas.append("JFLAP no guarda Σ: se tomaron como Σ los símbolos que no son el blanco ni mayúsculas. "
                     "Corríjalo arriba si hace falta y pulse Aplicar.")
        self.estado.maquinas.append(m)
        self.estado.indice_maquina = len(self.estado.maquinas) - 1
        self.estado.registrar(f"Importado «{nombre}»", ft.Icons.UPLOAD_FILE)
        self._usar_maquina(notas)
        self._refrescar_definicion()

    async def exportar(self, e=None) -> None:
        base = "".join(c if c.isalnum() or c in "-_" else "_" for c in self.m.nombre).strip("_") or "maquina"
        await self.estado.guardar(f"{base}.jff", escribir_jff_turing(self.m), ["jff"])

    # ------------------------------------------------------------------
    # Simulación
    # ------------------------------------------------------------------
    def _leer_limite(self) -> int:
        try:
            limite = max(1, min(int(self.limite.value or LIMITE_PASOS), 200000))
        except ValueError:
            limite = LIMITE_PASOS
        self.limite.value = str(limite)
        self.estado.recordar("mt.limite", limite)
        return limite

    def simular(self, registrar: bool = True) -> None:
        cadena = self.entrada.value or ""
        self.estado.recordar("mt.cadena", cadena)
        self.corriendo = False
        self.resultado = simular(self.m, cadena, self._leer_limite())
        self.k = 0 if registrar else len(self.resultado.pasos) - 1
        if registrar:
            r = self.resultado
            self.estado.registrar(f"«{r.cadena or 'λ'}»: {r.resultado} en «{self.m.nombre}» ({r.numero_pasos} pasos)",
                                  ft.Icons.MEMORY, color_resultado(r.resultado))
        self._actualizar()
        refrescar(self.limite)

    def ir(self, k: int) -> None:
        self.k = max(0, min(k, len(self.resultado.pasos) - 1))
        self._actualizar()

    async def _correr(self) -> None:
        if self.k >= len(self.resultado.pasos) - 1:
            self.k = 0
        self.corriendo = True
        self._actualizar()
        while self.corriendo and self.k < len(self.resultado.pasos) - 1:
            await asyncio.sleep(0.35)
            if not self.corriendo:
                break
            self.k += 1
            self._actualizar()
        self.corriendo = False
        self._actualizar()

    def alternar_corrida(self, e=None) -> None:
        if self.corriendo:
            self.corriendo = False
        else:
            self.estado.page.run_task(self._correr)

    @property
    def paso(self) -> PasoMT:
        return self.resultado.pasos[self.k]

    def _actualizar(self) -> None:
        p = self.paso
        final = self.k == len(self.resultado.pasos) - 1
        color = color_resultado(self.resultado.resultado) if final else T.acento
        arista = (p.transicion.origen, p.transicion.destino) if p.transicion else None
        self.lienzo.resaltar({p.estado}, {arista} if arista else set(), color)
        self._construir_controles()
        self._construir_banner(final)
        self._construir_paso()
        self._construir_cinta()
        self._construir_inferior()
        refrescar(self.controles, self.banner, self.panel_paso, self.cinta, self.inferior)

    def _construir_controles(self) -> None:
        n = len(self.resultado.pasos) - 1
        self.controles.content = ft.Row([
            boton("Simular", lambda e: self.simular(), ft.Icons.PLAY_ARROW_ROUNDED),
            ft.Container(ft.Row([
                boton_icono(ft.Icons.FIRST_PAGE, lambda e: self.ir(0), "Configuración inicial"),
                boton_icono(ft.Icons.CHEVRON_LEFT, lambda e: self.ir(self.k - 1), "Paso anterior"),
                boton_icono(ft.Icons.PAUSE if self.corriendo else ft.Icons.SLOW_MOTION_VIDEO,
                            self.alternar_corrida, "Ejecutar de corrido", T.primario),
                boton_icono(ft.Icons.CHEVRON_RIGHT, lambda e: self.ir(self.k + 1), "Paso siguiente"),
                boton_icono(ft.Icons.LAST_PAGE, lambda e: self.ir(n), "Último paso"),
            ], spacing=0, tight=True), border_radius=11, bgcolor=T.superficie_2, border=ft.Border.all(1, T.borde)),
            chip(f"paso {self.k} / {n}", T.primario, mono=True),
        ], spacing=10, wrap=True, vertical_alignment=ft.CrossAxisAlignment.CENTER)

    def _construir_banner(self, final: bool) -> None:
        r = self.resultado
        if not final:
            self.banner.content = aviso("Recorrido en curso: avance con ▶, ejecútelo de corrido o vaya al final.",
                                        "info", ft.Icons.HOURGLASS_TOP)
            return
        color = color_resultado(r.resultado)
        icono = {ACEPTA: ft.Icons.CHECK_CIRCLE, INCONCLUSO: ft.Icons.HELP}.get(r.resultado, ft.Icons.CANCEL)
        self.banner.content = ft.Container(
            ft.Row([ft.Icon(icono, color=color, size=30),
                    ft.Column([texto(titulo_resultado(r.resultado), 16, color, peso=ft.FontWeight.W_800),
                               texto(r.explicacion(self.m), 12.5, T.texto_2)], spacing=2, expand=True),
                    ft.TextButton("¿Por qué?", icon=ft.Icons.AUTO_AWESOME,
                                  tooltip="Pedir al asistente de IA que explique el resultado",
                                  on_click=lambda e: self.estado.preguntar_ia(
                                      "Explícame este resultado de la máquina de Turing recorriendo las "
                                      "descripciones instantáneas."))], spacing=12),
            padding=16, border_radius=12, bgcolor=alfa(color, 0.1), border=ft.Border.all(1, alfa(color, 0.4)))

    def _fila(self, etiqueta: str, valor: str, color: Optional[str] = None) -> ft.Control:
        return ft.Row([texto(etiqueta, 12.5, T.texto_3, width=150),
                       ft.Text(valor, size=13, color=color or T.texto, font_family=FUENTE_MONO, selectable=True,
                               expand=True)], spacing=8, vertical_alignment=ft.CrossAxisAlignment.START)

    def _construir_paso(self) -> None:
        p = self.paso
        self.panel_paso.content = ft.Column([
            self._fila("Estado actual", p.estado, T.acento),
            self._fila("Transición", p.transicion.texto() if p.transicion else "—"),
            self._fila("Operación", p.operacion()),
            self._fila("Descripción instantánea", p.cinta.descripcion(p.estado, self.m.blanco, 8), T.primario),
        ], spacing=8)

    def _construir_cinta(self) -> None:
        p = self.paso
        c = p.cinta
        celdas = []
        for i, s in enumerate(c.celdas):
            cabeza = i == c.cabeza
            escrita = p.transicion is not None and i == self._celda_escrita()
            color = T.primario if cabeza else (T.acento if escrita else (T.texto_3 if s == self.m.blanco else T.texto))
            celdas.append(ft.Column([
                texto("▼" if cabeza else " ", 12, T.primario),
                ft.Container(texto(s, 16, color, mono=True, peso=ft.FontWeight.W_700), width=40, height=40,
                             alignment=ft.Alignment.CENTER, border_radius=6,
                             bgcolor=alfa(T.primario, 0.16) if cabeza else T.superficie_2,
                             border=ft.Border.all(2 if cabeza or escrita else 1,
                                                  T.primario if cabeza else (T.acento if escrita else T.borde))),
                texto(str(c.origen + i), 10, T.texto_3),
            ], spacing=2, horizontal_alignment=ft.CrossAxisAlignment.CENTER))
        crecio = []
        if c.origen < 0:
            crecio.append(f"{-c.origen} celda(s) a la izquierda de la entrada")
        derecha = c.origen + len(c.celdas) - max(1, len(self.resultado.cadena))
        if derecha > 0:
            crecio.append(f"{derecha} a la derecha")
        self.cinta.content = ft.Column([
            ft.Row([ft.Icon(ft.Icons.STRAIGHTEN, size=16, color=T.texto_3),
                    texto("Cinta", 13, T.texto_2, peso=ft.FontWeight.W_600),
                    texto("▼ es la cabeza; el número es la posición (la entrada empieza en 0)."
                          + (" La cinta creció " + " y ".join(crecio) + "." if crecio else ""), 12, T.texto_3)],
                   spacing=8, wrap=True),
            ft.Row(celdas, spacing=4, scroll=ft.ScrollMode.AUTO),
        ], spacing=10)

    def _celda_escrita(self) -> int:
        """Índice (en la cinta actual) de la celda que escribió la última transición."""
        p = self.paso
        anterior = self.resultado.pasos[self.k - 1].cinta
        absoluta = anterior.origen + anterior.cabeza
        return absoluta - p.cinta.origen

    # Pestañas inferiores
    def _cambiar_pestana(self, clave: str) -> None:
        self.pestana = clave
        self.estado.recordar("mt.pestana", clave)
        self._construir_inferior()
        refrescar(self.inferior)

    def _construir_inferior(self) -> None:
        contenido = self._descripciones() if self.pestana == "descripciones" else self._lote()
        self.inferior.controls = [pestanas(INFERIOR, self.pestana, self._cambiar_pestana), contenido]

    def _descripciones(self) -> ft.Control:
        limite = 500
        filas = [["#", "Descripción instantánea", "Operación"]]
        for p in self.resultado.pasos[:limite]:
            filas.append([str(p.numero), p.cinta.descripcion(p.estado, self.m.blanco, 8), p.operacion()])
        extra = len(self.resultado.pasos) - limite
        return ft.Column([
            texto("Sucesión de descripciones instantáneas X₁⋯Xᵢ₋₁ q Xᵢ⋯Xₙ: lo que hay a la izquierda de la cabeza, "
                  "el estado y desde la celda de la cabeza. Haga clic en una fila para ir a ese paso.", 12.5,
                  T.texto_3),
            tabla(filas, [50, 380, 330], self.k + 1 if self.k < limite else -1, self.ir),
            *([texto(f"… y {extra} pasos más.", 12, T.texto_3)] if extra > 0 else []),
        ], spacing=8)

    def _lote(self) -> ft.Control:
        return ft.ResponsiveRow([
            ft.Container(ft.Column([self.lote, ft.Row([
                boton("Procesar todas", lambda e: self.procesar_lote(), ft.Icons.CHECKLIST),
                boton("Descargar reporte", self._descargar_reporte, ft.Icons.DOWNLOAD_ROUNDED, "fantasma")],
                spacing=10, wrap=True)], spacing=10), col={"xs": 12, "md": 4}),
            ft.Container(self.salida_lote, col={"xs": 12, "md": 8}),
        ], spacing=16, run_spacing=12)

    def procesar_lote(self) -> None:
        valor = self.lote.value or ""
        self.estado.recordar("mt.lote", valor)
        cadenas = [x.strip() for x in valor.splitlines() if x.strip()]
        self.filas_lote = reporte(self.m, cadenas, self._leer_limite())
        filas = [["Cadena", "Resultado", "Pasos", "Cinta final"]]
        colores = {}
        for f in self.filas_lote:
            colores[len(filas)] = color_resultado(f.resultado)
            filas.append([f.cadena or "λ", f.resultado, str(f.pasos), f.cinta_final or "λ"])
        cuenta = {r: sum(1 for f in self.filas_lote if f.resultado == r) for r in ("acepta", "rechaza", "inconcluso")}
        self.salida_lote.controls = [
            ft.Row([chip(f"aceptadas: {cuenta['acepta']}", T.exito), chip(f"rechazadas: {cuenta['rechaza']}", T.error),
                    chip(f"inconclusas: {cuenta['inconcluso']}", T.aviso)], spacing=8, wrap=True),
            tabla(filas, [120, 110, 70, 260], colores=colores),
        ]
        refrescar(self.salida_lote, self.limite)

    async def _descargar_reporte(self, e=None) -> None:
        if not self.filas_lote:
            self.procesar_lote()
        await self.estado.guardar("reporte_maquina_de_turing.md",
                                  reporte_markdown(self.m, self.filas_lote, self._leer_limite()), ["md"])

    def _vista_maquina(self) -> list[ft.Control]:
        definicion = tarjeta(ft.Column([
            self.selector,
            self.resumen,
            ft.ResponsiveRow([
                ft.Container(self.campo_estados, col={"xs": 12, "md": 4}),
                ft.Container(self.campo_entrada, col={"xs": 6, "md": 2}),
                ft.Container(self.campo_cinta, col={"xs": 6, "md": 2}),
                ft.Container(self.campo_blanco, col={"xs": 4, "md": 1}),
                ft.Container(self.campo_inicial, col={"xs": 4, "md": 1}),
                ft.Container(self.campo_aceptacion, col={"xs": 4, "md": 2}),
            ], spacing=12, run_spacing=12),
            ft.Row([self.campo_transiciones]),
            self.error,
            ft.Row([boton("Aplicar definición", self.aplicar, ft.Icons.CHECK)]),
        ], spacing=12), "Definición M = (Q, Σ, Γ, δ, q0, B, F)", ft.Icons.EDIT_NOTE)
        simulacion = tarjeta(ft.Column([
            ft.Row([self.entrada, self.limite], spacing=12, vertical_alignment=ft.CrossAxisAlignment.START),
            self.controles,
        ], spacing=12), "Simulación", ft.Icons.KEYBOARD_OUTLINED)
        return [
            definicion,
            tarjeta(self.panel_tabla, "Tabla de transiciones δ", ft.Icons.GRID_ON),
            simulacion,
            ft.ResponsiveRow([
                ft.Container(self.lienzo.control, col={"xs": 12, "lg": 7}),
                ft.Container(ft.Column([self.banner, tarjeta(self.panel_paso, "Paso actual", ft.Icons.MEMORY)],
                                       spacing=14), col={"xs": 12, "lg": 5}),
            ], spacing=16, run_spacing=16),
            tarjeta(self.cinta),
            tarjeta(self.inferior),
        ]

    # ------------------------------------------------------------------
    # Máquina universal
    # ------------------------------------------------------------------
    def _vista_universal(self) -> list[ft.Control]:
        if not self.codigo.value:
            self.codificar()
        return [
            tarjeta(ft.Column([
                texto("La universal recibe sólo una cadena de ceros y unos: el código de la máquina, sus estados de "
                      "aceptación y la entrada, separados por 111. Con eso simula a la máquina sobre tres cintas: "
                      "el código, la cinta de la máquina codificada y el estado.", 12.5, T.texto_3),
                ft.Row([texto(f"Máquina elegida: {self.m.nombre}", 13, T.texto_2, peso=ft.FontWeight.W_600),
                        texto("(se cambia en la pestaña Máquina de Turing)", 12, T.texto_3)], spacing=8, wrap=True),
                ft.Row([self.cadena_universal, boton("Codificar", lambda e: self.codificar(), ft.Icons.PIN)],
                       spacing=12, vertical_alignment=ft.CrossAxisAlignment.START),
                ft.Row([self.codigo]),
                ft.Row([boton("Ejecutar la universal", lambda e: self.ejecutar_universal(), ft.Icons.PLAY_ARROW)],
                       spacing=10),
            ], spacing=12), "Máquina de Turing universal", ft.Icons.MEMORY),
            self.salida_universal,
        ]

    def codificar(self) -> None:
        cadena = self.cadena_universal.value or ""
        self.estado.recordar("mt.cadena_u", cadena)
        w = "" if cadena.strip() in ("λ", "lambda") else cadena.strip()
        try:
            self.codigo.value = codificar(self.m, w)
        except ErrorCodigo as exc:
            self.salida_universal.controls = [aviso(str(exc), "error")]
            refrescar(self.salida_universal)
            return
        _, n = codificar_maquina(self.m)
        filas = [["Código", "Significa"]] + [[a, b] for a, b in n.tabla()]
        transiciones = [["Transición", "Código"]] + [[t.texto(), codigo_transicion(t, n)]
                                                    for t in self.m.transiciones.values()]
        self.salida_universal.controls = [
            tarjeta(ft.ResponsiveRow([
                ft.Container(tabla(filas, [80, 120]), col={"xs": 12, "md": 3}),
                ft.Container(tabla(transiciones, [220, 300]), col={"xs": 12, "md": 9}),
            ], spacing=16, run_spacing=12), "Numeración y código de cada transición", ft.Icons.TAG),
        ]
        self._numeracion = n
        refrescar(self.codigo, self.salida_universal)
        self.ejecutar_universal()

    def ejecutar_universal(self) -> None:
        try:
            r = ejecutar(self.codigo.value or "", self._leer_limite())
        except ErrorCodigo as exc:
            self.salida_universal.controls = self.salida_universal.controls[:1] + [aviso(str(exc), "error")]
            refrescar(self.salida_universal)
            return
        color = color_resultado(r.resultado)
        filas = [["#", "Cinta 3 (estado)", "Cinta 2 (cinta de M, ▼ = cabeza)", "Transición encontrada en la cinta 1"]]
        for p in r.pasos[:300]:
            bloques = ["0" * j for j in p.cinta2]
            bloques[p.cabeza] = "▼" + bloques[p.cabeza]
            filas.append([str(p.numero), p.cinta3_texto(), "1".join(bloques),
                          "—" if p.transicion is None else f"{p.transicion}  (posición {p.posicion})"])
        partes = [
            aviso(f"La universal {titulo_resultado(r.resultado).lower()} tras {r.numero_pasos} pasos.",
                  {ACEPTA: "exito", INCONCLUSO: "aviso"}.get(r.resultado, "error")),
        ]
        n = self._numeracion
        if n is not None:
            directa = simular(self.m, self._cadena_actual(), self._leer_limite())
            igual = directa.resultado == r.resultado and directa.numero_pasos == r.numero_pasos
            partes.append(aviso(
                f"Simulación directa de «{self.m.nombre}»: {directa.resultado} en {directa.numero_pasos} pasos; "
                f"cinta final {directa.final.cinta.contenido(self.m.blanco) or 'λ'}. La cinta 2 decodificada al "
                f"final es {cinta_decodificada(r.pasos[-1], n) or 'λ'}. "
                + ("Coinciden." if igual else "No coinciden."), "exito" if igual else "error"))
        self.salida_universal.controls = self.salida_universal.controls[:1] + [
            tarjeta(ft.Column([*partes, tabla(filas, [40, 110, 420, 420])], spacing=10),
                    "Ejecución de la universal", ft.Icons.TIMELINE),
        ]
        refrescar(self.salida_universal)

    def _cadena_actual(self) -> str:
        c = (self.cadena_universal.value or "").strip()
        return "" if c in ("λ", "lambda") else c

    # ------------------------------------------------------------------
    def _contexto_ia(self) -> str:
        m = self.m
        partes = [f"Máquina de Turing «{m.nombre}».", m.definicion(), "Transiciones:", transiciones_texto(m)]
        if self.resultado is not None:
            p = self.paso
            partes.append(f"Cadena «{self.resultado.cadena or 'λ'}»: {self.resultado.explicacion(m)}")
            partes.append(f"Paso mostrado {p.numero}: {p.cinta.descripcion(p.estado, m.blanco, 8)} ({p.operacion()}).")
        return "\n".join(partes)

    def vista(self) -> ft.Control:
        return ft.Column([
            titulo_pagina("Máquinas de Turing",
                          "Defina la máquina, simúlela paso a paso con su cinta y pruebe la máquina universal.",
                          ft.Icons.MEMORY_ROUNDED, "Práctica 8"),
            self.selector_vista,
            self.cuerpo,
        ], spacing=20, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)


def construir(estado: Estado) -> ft.Control:
    return PaginaTuring(estado).vista()
