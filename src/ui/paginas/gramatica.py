"""Gramáticas y autómatas de pila: conversión en los dos sentidos (Práctica 7).

* **GIC → AP**: se escribe la gramática, se convierte y se ve qué transición sale
  de cada producción. La misma cadena se procesa con el analizador de la
  gramática (Earley) y con el simulador de la Práctica 6, y un reporte compara
  los dos modelos cadena por cadena.
* **AP → GIC**: se elige un autómata de pila de la sesión y se obtiene la
  gramática por la construcción de las triplas.

La lógica está en :mod:`core.gramatica`, :mod:`algoritmos.gic_ap` y
:mod:`algoritmos.ap_gic`; esta pantalla sólo la muestra.
"""

from __future__ import annotations

from typing import Optional

import flet as ft

from algoritmos.ap_gic import ConversionInversa, ap_a_gic
from algoritmos.gic_ap import (ACEPTA, INCONCLUSO, LECTURA, PRODUCCION, SALIDA, TIPOS, Comparacion, Conversion,
                               comparar, gic_a_ap, variables_en_pila)
from core import ejemplos_gramatica, ejemplos_pila
from core.gramatica import ErrorGramatica, Gramatica, analizar, leer_gramatica
from formatos.gramatica_fmt import escribir_jff_gramatica, leer_jff_gramatica, para_jflap
from formatos.jff import ErrorFormato
from formatos.pila_fmt import escribir_jff_pila
from ui.componentes.comunes import aviso, boton, campo, chip, pestanas, refrescar, tarjeta, texto, titulo_pagina
from ui.componentes.simulador_pila import SimuladorPila, tabla
from ui.estado import Estado
from ui.tema import FUENTE_MONO, RADIO_CHICO, T, alfa

VISTAS = [("gic_ap", "Gramática → autómata de pila"), ("ap_gic", "Autómata de pila → gramática")]
CADENAS = "λ\nab\naabb\nabab\naabbab"


def color_tipo(tipo: str) -> str:
    return {PRODUCCION: T.primario, LECTURA: T.exito, SALIDA: T.aviso}.get(tipo, T.acento)


def color_resultado(r: str) -> str:
    return {ACEPTA: T.exito, INCONCLUSO: T.aviso}.get(r, T.error)


class PaginaGramatica:
    def __init__(self, estado: Estado):
        self.estado = estado
        estado.contexto_ia = self._contexto_ia
        if not estado.pilas:
            estado.pilas = ejemplos_pila.todos()
            estado.indice_pila = 0
        if not any(a.nombre == ejemplos_gramatica.ap_clase().nombre for a in estado.pilas):
            estado.pilas.append(ejemplos_gramatica.ap_clase())
        self.vista_actual = estado.recuperar("gram.vista", "gic_ap")
        self.selector_vista = ft.Container()
        self.cuerpo = ft.Column(spacing=20)

        # Gramática → autómata de pila
        self.g: Optional[Gramatica] = None
        self.conversion: Optional[Conversion] = None
        self.texto_gramatica = campo("Producciones (una variable a la izquierda en cada línea)",
                                     estado.recuperar("gram.texto", ejemplos_gramatica.clase().texto()),
                                     "S -> aSb | λ   ·   variables: mayúsculas o [nombre]   ·   λ para la cadena vacía",
                                     multiline=True, min_lines=4, max_lines=12)
        self.nombre = estado.recuperar("gram.nombre", ejemplos_gramatica.clase().nombre)
        self.error = ft.Container()
        self.resumen = ft.Container()
        self.tabla_conversion = ft.Column(spacing=10)
        self.analisis = ft.Container()
        self.simulador = SimuladorPila(estado, "gram", "aabb")
        self.simulador.al_simular = self._analizar_con_gramatica
        self.cadenas = campo("Cadenas (una por línea)", estado.recuperar("gram.cadenas", CADENAS), multiline=True,
                             min_lines=5, max_lines=12)
        self.salida_reporte = ft.Column(spacing=10)
        self.reporte: Optional[Comparacion] = None

        # Autómata de pila → gramática
        self.indice_ap = estado.recuperar("gram.ap", len(estado.pilas) - 1)
        self.inversa: Optional[ConversionInversa] = None
        self.salida_inversa = ft.Column(spacing=14)
        self.cadenas_inversa = campo("Cadenas (una por línea)", estado.recuperar("gram.cadenas_inv", CADENAS),
                                     multiline=True, min_lines=5, max_lines=12)
        self.reporte_inversa = ft.Column(spacing=10)

        self.convertir(registrar=False)
        self._construir()

    # ------------------------------------------------------------------
    def _construir(self) -> None:
        self.selector_vista.content = pestanas(VISTAS, self.vista_actual, self._cambiar_vista)
        self.cuerpo.controls = self._gic_ap() if self.vista_actual == "gic_ap" else self._ap_gic()

    def _cambiar_vista(self, clave: str) -> None:
        self.vista_actual = clave
        self.estado.recordar("gram.vista", clave)
        self._construir()
        refrescar(self.selector_vista, self.cuerpo)

    # ------------------------------------------------------------------
    # Gramática → autómata de pila
    # ------------------------------------------------------------------
    def _gic_ap(self) -> list[ft.Control]:
        ejemplos = ft.Dropdown(label="Cargar ejemplo", width=290, dense=True, border_radius=RADIO_CHICO,
                               border_color=T.borde,
                               options=[ft.DropdownOption(key=k, text=k) for k in ejemplos_gramatica.EJEMPLOS],
                               on_select=lambda e: self._cargar_ejemplo(e.control.value))
        gramatica = tarjeta(ft.Column([
            ft.Row([ejemplos,
                    boton("Importar .jff", self.importar, ft.Icons.UPLOAD_FILE, "secundario"),
                    boton("Exportar .jff", self._exportar_gramatica, ft.Icons.DOWNLOAD_ROUNDED, "fantasma")],
                   spacing=10, wrap=True, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            self.texto_gramatica,
            self.error,
            self.resumen,
            ft.Row([boton("Convertir a autómata de pila", lambda e: self.convertir(), ft.Icons.TRANSFORM)]),
        ], spacing=12), "Gramática independiente del contexto", ft.Icons.EDIT_NOTE)
        conversion = tarjeta(self.tabla_conversion, "Conversión: cada producción y su transición",
                             ft.Icons.FORMAT_LIST_NUMBERED)
        reporte = tarjeta(ft.Column([
            texto("Cada cadena se procesa con el analizador de la gramática y con el autómata obtenido. Una "
                  "discrepancia entre resultados concluyentes refuta la equivalencia; las coincidencias respaldan "
                  "los casos probados.", 12.5, T.texto_3),
            ft.ResponsiveRow([
                ft.Container(ft.Column([self.cadenas, ft.Row([
                    boton("Comparar", lambda e: self.comparar(), ft.Icons.COMPARE_ARROWS),
                    boton("Descargar reporte", self._descargar_reporte, ft.Icons.DOWNLOAD_ROUNDED, "fantasma")],
                    spacing=10, wrap=True)], spacing=10), col={"xs": 12, "md": 4}),
                ft.Container(self.salida_reporte, col={"xs": 12, "md": 8}),
            ], spacing=16, run_spacing=12),
        ], spacing=12), "Reporte por cadena", ft.Icons.FACT_CHECK)
        return [gramatica, conversion, tarjeta(self.analisis, "Analizador de la gramática", ft.Icons.ACCOUNT_TREE),
                *self.simulador.vista("Misma cadena en el autómata de pila"), reporte]

    def _cargar_ejemplo(self, clave: Optional[str]) -> None:
        if not clave:
            return
        g = ejemplos_gramatica.EJEMPLOS[clave]()
        self.texto_gramatica.value = g.texto()
        self.nombre = g.nombre
        self.convertir()

    def convertir(self, registrar: bool = True) -> None:
        texto_g = self.texto_gramatica.value or ""
        try:
            g = leer_gramatica(texto_g, self.nombre)
            conversion = gic_a_ap(g)
        except (ErrorGramatica, ValueError) as exc:
            self.error.content = aviso(str(exc), "error")
            refrescar(self.error)
            return
        self.error.content = None
        self.estado.recordar("gram.texto", texto_g)
        self.estado.recordar("gram.nombre", self.nombre)
        self.g, self.conversion = g, conversion
        if registrar:
            self.estado.registrar(f"Gramática «{g.nombre}» convertida a autómata de pila", ft.Icons.TRANSFORM)
        self.resumen.content = ft.Row([
            chip(f"V = {{{', '.join(g.variables)}}}", T.texto_2, mono=True),
            chip(f"T = {{{', '.join(g.terminales)}}}", T.texto_2, mono=True),
            chip(f"símbolo inicial: {g.inicial}", T.acento, mono=True),
            chip(f"{len(g.producciones)} producciones", T.texto_2),
        ], spacing=8, wrap=True)
        self._construir_tabla_conversion()
        self.simulador.usar(conversion.automata, conversion.numeros)
        refrescar(self.error, self.resumen, self.tabla_conversion, self.texto_gramatica)
        self.comparar()

    def _construir_tabla_conversion(self) -> None:
        c = self.conversion
        filas = []
        for p in c.pasos:
            color = color_tipo(p.tipo)
            filas.append(ft.Container(ft.Row([
                ft.Container(texto(str(p.numero), 13, "#FFFFFF", peso=ft.FontWeight.W_800), width=30, height=30,
                             border_radius=15, bgcolor=color, alignment=ft.Alignment.CENTER),
                ft.Container(texto(TIPOS[p.tipo], 12, color, peso=ft.FontWeight.W_700), width=150),
                ft.Container(texto(p.produccion.texto() if p.produccion else "—", 13, mono=True), width=140),
                ft.Container(texto(p.transicion.texto(), 13, color, mono=True, peso=ft.FontWeight.W_600), width=230),
                texto(p.explicacion, 12.5, T.texto_2, expand=True),
            ], spacing=12, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                padding=ft.Padding.symmetric(horizontal=10, vertical=6), border_radius=8,
                bgcolor=alfa(color, 0.06), border=ft.Border.only(left=ft.BorderSide(3, color))))
        a = c.automata
        notas = [aviso(f"Criterio de aceptación: estado final (q2), con toda la cadena leída. El fondo de la pila es "
                       f"{a.simbolo_inicial}; la transición de salida lo conserva, igual que la conversión LL de JFLAP.",
                       "info")]
        notas += [aviso(n, "info") for n in variables_en_pila(c)]
        self.tabla_conversion.controls = [
            texto("Las transiciones están numeradas en el mismo orden en la tabla, en el diagrama y en el recorrido; "
                  "el color indica de qué parte de la construcción sale cada una.", 12.5, T.texto_3),
            ft.Row([ft.Column(filas, spacing=4)], scroll=ft.ScrollMode.AUTO),
            *notas,
            ft.Row([boton("Abrir en Autómatas de pila", lambda e: self._abrir_en_pila(), ft.Icons.LAYERS,
                          "secundario"),
                    boton("Exportar autómata .jff", self._exportar_automata, ft.Icons.DOWNLOAD_ROUNDED, "fantasma")],
                   spacing=10, wrap=True),
        ]

    def _analizar_con_gramatica(self, cadena: str) -> None:
        if self.g is None:
            return
        r = analizar(self.g, cadena)
        if r.error:
            contenido = aviso(r.error, "error")
        elif not r.aceptada:
            contenido = aviso(f"La gramática NO genera «{r.cadena or 'λ'}» (analizador de Earley).", "error",
                              ft.Icons.CANCEL)
        else:
            pasos = r.derivacion()
            lineas = []
            for i, (forma, prod) in enumerate(pasos):
                flecha = "   " if i == 0 else "⇒  "
                regla = f"      usa {prod.texto()}" if prod else ""
                lineas.append(f"{flecha}{forma}{regla}")
            contenido = ft.Column([
                aviso(f"La gramática genera «{r.cadena or 'λ'}». Derivación por la izquierda en "
                      f"{len(pasos) - 1} pasos:", "exito", ft.Icons.CHECK_CIRCLE),
                ft.Container(ft.Text("\n".join(lineas), font_family=FUENTE_MONO, size=13, selectable=True,
                                     color=T.texto), padding=12, border_radius=RADIO_CHICO, bgcolor=T.superficie_2),
            ], spacing=10)
        self.analisis.content = contenido
        refrescar(self.analisis)

    def comparar(self) -> None:
        if self.g is None or self.conversion is None:
            return
        valor = self.cadenas.value or ""
        self.estado.recordar("gram.cadenas", valor)
        lineas = [x for x in valor.splitlines() if x.strip()]
        modelos = [("AP convertido", self.conversion.automata)]
        self.reporte = comparar(lineas, self.g, modelos)
        self.salida_reporte.controls = self._vista_comparacion(self.reporte)
        refrescar(self.salida_reporte)

    def _vista_comparacion(self, c: Comparacion) -> list[ft.Control]:
        filas = [["Cadena", *c.modelos, "Veredicto"]]
        colores = {}
        for f in c.filas:
            colores[len(filas)] = {"coinciden": T.exito, "inconcluso": T.aviso}.get(f.veredicto, T.error)
            filas.append([f.cadena or "λ", *f.resultados, f.veredicto])
        tipo = "error" if c.cuenta("discrepancia") else ("aviso" if c.cuenta("inconcluso") else "exito")
        return [
            ft.Row([chip(f"coinciden: {c.cuenta('coinciden')}", T.exito),
                    chip(f"inconclusas: {c.cuenta('inconcluso')}", T.aviso),
                    chip(f"discrepancias: {c.cuenta('discrepancia')}", T.error)], spacing=8, wrap=True),
            tabla(filas, [100] + [190] * len(c.modelos) + [120], colores=colores),
            aviso(c.conclusion, tipo),
        ]

    async def _descargar_reporte(self, e=None) -> None:
        if self.reporte is None:
            self.comparar()
        if self.reporte is not None:
            titulo = f"Reporte: gramática «{self.g.nombre}» y su autómata de pila"
            await self.estado.guardar("reporte_comparacion.md", self.reporte.reporte(titulo), ["md"])

    def _abrir_en_pila(self) -> None:
        a = self.conversion.automata.copia()
        self.estado.pilas.append(a)
        self.estado.indice_pila = len(self.estado.pilas) - 1
        self.estado.navegar("pila")

    async def importar(self, e=None) -> None:
        archivo = await self.estado.abrir(["jff"])
        if archivo is None:
            return
        nombre, datos = archivo
        try:
            g = leer_jff_gramatica(datos, nombre.rsplit(".", 1)[0])
        except ErrorFormato as exc:
            self.estado.notificar(str(exc), "error")
            return
        self.texto_gramatica.value = g.texto()
        self.nombre = g.nombre
        self.convertir()

    async def _exportar_gramatica(self, e=None) -> None:
        if self.g is not None:
            await self.estado.guardar("gramatica.jff", escribir_jff_gramatica(self.g), ["jff"])

    async def _exportar_automata(self, e=None) -> None:
        if self.conversion is not None:
            await self.estado.guardar("automata_de_pila.jff", escribir_jff_pila(self.conversion.automata), ["jff"])

    # ------------------------------------------------------------------
    # Autómata de pila → gramática
    # ------------------------------------------------------------------
    def _ap_gic(self) -> list[ft.Control]:
        self.indice_ap = min(self.indice_ap, len(self.estado.pilas) - 1)
        if self.inversa is None:
            self.comparar_inversa()
        selector = ft.Dropdown(value=str(self.indice_ap), label="Autómata de pila", width=380, dense=True,
                               border_radius=RADIO_CHICO, border_color=T.borde,
                               options=[ft.DropdownOption(key=str(i), text=f"{a.nombre}  ·  {a.tipo}")
                                        for i, a in enumerate(self.estado.pilas)],
                               on_select=lambda e: self._elegir_ap(int(e.control.value)))
        return [
            tarjeta(ft.Column([
                texto("Construcción de las triplas: la variable [p,X,q] genera las cadenas que llevan del estado p "
                      "al q retirando X de la pila. Los autómatas se definen en la sección Autómatas de pila.",
                      12.5, T.texto_3),
                ft.Row([selector], spacing=12, wrap=True, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            ], spacing=12), "Autómata de pila de partida", ft.Icons.LAYERS),
            self.salida_inversa,
            tarjeta(ft.ResponsiveRow([
                ft.Container(ft.Column([self.cadenas_inversa,
                                        boton("Comparar autómata y gramática", lambda e: self.comparar_inversa(),
                                              ft.Icons.COMPARE_ARROWS)], spacing=10), col={"xs": 12, "md": 4}),
                ft.Container(self.reporte_inversa, col={"xs": 12, "md": 8}),
            ], spacing=16, run_spacing=12), "Reporte por cadena", ft.Icons.FACT_CHECK),
        ]

    def _elegir_ap(self, i: int) -> None:
        self.indice_ap = i
        self.estado.recordar("gram.ap", i)
        self.inversa = None
        self.comparar_inversa()

    def convertir_inversa(self) -> None:
        a = self.estado.pilas[self.indice_ap]
        try:
            self.inversa = ap_a_gic(a)
        except ValueError as exc:
            self.salida_inversa.controls = [aviso(str(exc), "error")]
            refrescar(self.salida_inversa)
            return
        inv = self.inversa
        self.estado.registrar(f"«{a.nombre}» convertido a gramática", ft.Icons.TRANSFORM)
        filas = [["#", "Transición (autómata normalizado)", "Producciones que aporta"]]
        for n, t, prods in inv.aportes:
            muestra = "; ".join(p.texto() for p in prods[:4]) + (f"; … y {len(prods) - 4} más" if len(prods) > 4 else "")
            filas.append([str(n), t.texto(), muestra or "—"])
        g = inv.gramatica
        _, renombre = para_jflap(g) if len(g.variables) <= 26 else (g, {})
        self.salida_inversa.controls = [
            tarjeta(ft.Column([aviso(n, "info") for n in inv.notas], spacing=8),
                    "Normalización y criterio de aceptación", ft.Icons.RULE),
            tarjeta(ft.Column([
                texto(f"Cada transición p, a, X / Y1…Yk -> q aporta [p,X,rk] → a[q,Y1,r1]…[r(k-1),Yk,rk] para toda "
                      f"elección de estados r1…rk; S → [q0,Z0,r] para cada estado r. En total "
                      f"{inv.total_producciones} producciones.", 12.5, T.texto_3),
                tabla(filas, [34, 260, 620]),
            ], spacing=10), "Qué producciones aporta cada transición", ft.Icons.FORMAT_LIST_NUMBERED),
            tarjeta(ft.Column([
                ft.Row([chip(f"{inv.total_producciones} producciones generadas", T.texto_2),
                        chip(f"{len(g.producciones)} tras quitar símbolos inútiles", T.exito),
                        chip(f"{len(g.variables)} variables", T.texto_2)], spacing=8, wrap=True),
                ft.Container(ft.Text(g.texto(), font_family=FUENTE_MONO, size=12.5, selectable=True, color=T.texto),
                             padding=12, border_radius=RADIO_CHICO, bgcolor=T.superficie_2),
                *([texto("Al exportar a JFLAP las variables se renombran: "
                         + ", ".join(f"{v} → {c}" for v, c in renombre.items()), 12, T.texto_3)] if renombre else []),
                ft.Row([boton("Usar en «Gramática → autómata de pila»", lambda e: self._usar_inversa(),
                              ft.Icons.ARROW_FORWARD, "secundario"),
                        boton("Exportar gramática .jff", self._exportar_inversa, ft.Icons.DOWNLOAD_ROUNDED,
                              "fantasma")], spacing=10, wrap=True),
            ], spacing=12), "Gramática obtenida (simplificada)", ft.Icons.ACCOUNT_TREE),
        ]
        refrescar(self.salida_inversa)

    def comparar_inversa(self) -> None:
        if self.inversa is None:
            self.convertir_inversa()
        if self.inversa is None:
            return
        valor = self.cadenas_inversa.value or ""
        self.estado.recordar("gram.cadenas_inv", valor)
        lineas = [x for x in valor.splitlines() if x.strip()]
        a = self.estado.pilas[self.indice_ap]
        c = comparar(lineas, self.inversa.gramatica, [(f"AP «{a.nombre}»", a)])
        self.reporte_inversa.controls = self._vista_comparacion(c)
        refrescar(self.reporte_inversa)

    def _usar_inversa(self) -> None:
        g = self.inversa.gramatica
        self.texto_gramatica.value = g.texto()
        self.nombre = g.nombre
        self.convertir()
        self._cambiar_vista("gic_ap")

    async def _exportar_inversa(self, e=None) -> None:
        try:
            contenido = escribir_jff_gramatica(self.inversa.gramatica)
        except ErrorFormato as exc:
            self.estado.notificar(str(exc), "error")
            return
        await self.estado.guardar("gramatica_del_automata.jff", contenido, ["jff"])

    # ------------------------------------------------------------------
    def _contexto_ia(self) -> str:
        partes = []
        if self.g is not None:
            partes.append(f"Gramática «{self.g.nombre}»:\n{self.g.texto()}")
        if self.conversion is not None:
            partes.append("Autómata de pila obtenido (número, tipo y transición):\n" + "\n".join(
                f"{p.numero}. {TIPOS[p.tipo]}: {p.transicion.texto()}" for p in self.conversion.pasos))
        partes.append(self.simulador.contexto())
        if self.inversa is not None:
            partes.append("Conversión de autómata de pila a gramática:\n" + "\n".join(self.inversa.notas))
        return "\n\n".join(x for x in partes if x)

    def vista(self) -> ft.Control:
        return ft.Column([
            titulo_pagina("Gramáticas y autómatas de pila",
                          "Convierta una gramática en autómata de pila y al revés, y compare los dos modelos.",
                          ft.Icons.ACCOUNT_TREE_ROUNDED, "Práctica 7"),
            self.selector_vista,
            self.cuerpo,
        ], spacing=20, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)


def construir(estado: Estado) -> ft.Control:
    return PaginaGramatica(estado).vista()
