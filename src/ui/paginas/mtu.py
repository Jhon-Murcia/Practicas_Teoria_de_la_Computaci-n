"""Máquina de Turing universal en el simulador (Práctica 9).

Se escribe ⟨M, w⟩ como una sola cadena. La pantalla la decodifica (tabla y
diagrama de M), ejecuta la MTU de cuatro cintas sobre ella paso a paso y la
compara con la simulación directa de M sobre w (Práctica 8). La lógica está en
:mod:`core.universal`, :mod:`core.mtu` y :mod:`core.multicinta`.
"""

from __future__ import annotations

from typing import Optional

import flet as ft

from core import ejemplos_turing
from core.ejemplos_mtu import CASOS, MAQUINAS
from core.multicinta import MaquinaMulticinta, ResultadoK, simular_k
from core.mtu import NOMBRES_CINTAS, bloques_a_simbolos, construir_mtu, fase
from core.turing import ACEPTA, INCONCLUSO, MaquinaTuring, ResultadoMT, grafo, simular
from core.universal import ErrorCodigo, codificar, decodificar, normalizar_codigo
from formatos.jff import ErrorFormato
from formatos.multicinta_fmt import escribir_jff_multicinta, leer_jff_multicinta
from ui.componentes.comunes import aviso, boton, boton_icono, campo, chip, refrescar, tarjeta, texto, titulo_pagina
from ui.componentes.lienzo import Lienzo
from ui.componentes.simulador_pila import tabla
from ui.estado import Estado
from ui.geometria import una_por_linea
from ui.tema import FUENTE_MONO, RADIO_CHICO, T, alfa

LIMITE_MTU = 2_000_000


def color_resultado(r: str) -> str:
    return {ACEPTA: T.exito, INCONCLUSO: T.aviso}.get(r, T.error)


class PaginaMTU:
    def __init__(self, estado: Estado):
        self.estado = estado
        estado.contexto_ia = self._contexto_ia
        if not estado.maquinas:
            estado.maquinas = ejemplos_turing.todos()
            estado.indice_maquina = 0
        self.mtu: MaquinaMulticinta = estado.recuperar("mtu.maquina") or construir_mtu()
        self.codigo = campo("⟨M, w⟩ (una sola cadena de ceros y unos)", estado.recuperar("mtu.codigo", ""),
                            multiline=True, min_lines=3, max_lines=8, expand=True)
        self.cadena = campo("Entrada w", estado.recuperar("mtu.w", ""), expand=True)
        self.indice_maquina = 0
        self.limite = campo("Límite de pasos de la MTU", str(estado.recuperar("mtu.limite", LIMITE_MTU)), width=230)
        self.ir_a = campo("Ir al paso", "", width=150, al_enviar=lambda e: self._ir_a_campo())
        self.error = ft.Container()
        self.panel_m = ft.Column(spacing=14)
        self.lienzo = Lienzo(None, editable=False, alto=380)
        self.lienzo.resumir = una_por_linea
        self.info_mtu = ft.Container()
        self.banner = ft.Container()
        self.controles = ft.Container()
        self.panel_paso = ft.Container()
        self.cintas = ft.Column(spacing=10)
        self.directa = ft.Container()
        self.m: Optional[MaquinaTuring] = None
        self.w = ""
        self.resultado: Optional[ResultadoK] = None
        self.resultado_directo: Optional[ResultadoMT] = None
        self.k = 0
        self._construir_info_mtu()
        if not self.codigo.value:
            self._cargar_caso(0, ejecutar=False)
        self.ejecutar(registrar=False)

    # ------------------------------------------------------------------
    # Entrada
    # ------------------------------------------------------------------
    def _cargar_caso(self, i: int, ejecutar: bool = True) -> None:
        caso = CASOS[i]
        self.codigo.value = codificar(MAQUINAS[caso.maquina](), caso.entrada)
        if ejecutar:
            refrescar(self.codigo)
            self.ejecutar()

    def _codificar_sesion(self, e=None) -> None:
        m = self.estado.maquinas[self.indice_maquina]
        w = (self.cadena.value or "").strip()
        w = "" if w in ("λ", "lambda") else w
        try:
            self.codigo.value = codificar(m, w)
        except ErrorCodigo as exc:
            self.error.content = aviso(str(exc), "error")
            refrescar(self.error)
            return
        refrescar(self.codigo)
        self.ejecutar()

    def _leer_limite(self) -> int:
        try:
            limite = max(1, min(int(self.limite.value or LIMITE_MTU), 20_000_000))
        except ValueError:
            limite = LIMITE_MTU
        self.limite.value = str(limite)
        self.estado.recordar("mtu.limite", limite)
        return limite

    def ejecutar(self, registrar: bool = True) -> None:
        codigo = normalizar_codigo(self.codigo.value or "")
        self.estado.recordar("mtu.codigo", codigo)
        try:
            self.m, self.w = decodificar(codigo)
        except ErrorCodigo as exc:
            self.m = self.resultado = self.resultado_directo = None
            self.error.content = self._vista_error(codigo, exc)
            self.panel_m.controls = []
            self.cintas.controls = []
            for c in (self.banner, self.controles, self.panel_paso, self.directa):
                c.content = None
            self.lienzo.usar(None)
            refrescar(self.error, self.panel_m, self.cintas, self.banner, self.controles, self.panel_paso,
                      self.directa)
            return
        self.error.content = None
        limite = self._leer_limite()
        self.resultado = simular_k(self.mtu, codigo, limite)
        self.resultado_directo = simular(self.m, self.w, limite)
        self.k = self.resultado.numero_pasos
        if registrar:
            self.estado.registrar(f"MTU: {self.resultado.resultado} en {self.resultado.numero_pasos} pasos",
                                  ft.Icons.MEMORY, color_resultado(self.resultado.resultado))
        self._construir_m()
        self._construir_directa()
        self._actualizar()
        refrescar(self.error, self.panel_m, self.directa, self.limite)

    def _vista_error(self, codigo: str, exc: ErrorCodigo) -> ft.Control:
        partes = [aviso(f"Codificación mal formada. {exc}", "error")]
        if exc.posicion is not None and codigo:
            p = min(exc.posicion, len(codigo))
            ini = max(0, p - 30)
            trozo = codigo[ini:p + 30]
            marca = " " * (p - ini) + "^"
            partes.append(ft.Container(
                ft.Text(("…" if ini else "") + trozo + "\n" + (" " if ini else "") + marca, font_family=FUENTE_MONO,
                        size=13, color=T.texto, selectable=True),
                padding=12, border_radius=RADIO_CHICO, bgcolor=alfa(T.error, 0.08)))
        return ft.Column(partes, spacing=8)

    # ------------------------------------------------------------------
    # M reconstruida
    # ------------------------------------------------------------------
    def _construir_m(self) -> None:
        m = self.m
        filas = m.tabla()
        numeracion = [["Código", "Nombre"]] + \
            [[f"q{i}", q] for i, q in enumerate(m.estados, start=1)] + \
            [[f"X{j}", s] for j, s in enumerate(m.alfabeto_cinta, start=1)] + [["D1", "L"], ["D2", "R"]]
        self.lienzo.usar(grafo(m))
        self.panel_m.controls = [
            ft.Row([chip(f"{len(m.estados)} estados", T.texto_2), chip(f"{len(m.transiciones)} transiciones", T.texto_2),
                    chip("F = {" + ", ".join(q for q in m.estados if q in m.aceptacion) + "}", T.exito, mono=True),
                    chip(f"w = {self.w or 'λ'}", T.primario, mono=True)], spacing=8, wrap=True),
            texto("Los estados se llaman q1, q2, … (q1 es el inicial) y los símbolos se nombran por su número: X1 es "
                  "el blanco B, X2 es a, X3 es b, …", 12.5, T.texto_3),
            ft.ResponsiveRow([
                ft.Container(tabla(numeracion, [70, 170]), col={"xs": 12, "md": 3}),
                ft.Container(tabla(filas, [70] + [120] * (len(filas[0]) - 1)), col={"xs": 12, "md": 9}),
            ], spacing=16, run_spacing=12),
        ]

    def _construir_directa(self) -> None:
        d, r, m = self.resultado_directo, self.resultado, self.m
        cinta2 = "".join(r.final.cintas[1].celdas)
        simbolos = bloques_a_simbolos(cinta2)
        traducida = "".join(m.alfabeto_cinta[j - 1] if j <= len(m.alfabeto_cinta) else "?" for j in simbolos)
        traducida = traducida.strip(m.blanco)
        iguales = d.resultado == r.resultado and traducida == d.final.cinta.contenido(m.blanco)
        self.directa.content = ft.Column([
            ft.Row([chip(f"M directa: {d.resultado}", color_resultado(d.resultado)),
                    chip(f"{d.numero_pasos} pasos", T.texto_2),
                    chip(f"cinta final: {d.final.cinta.contenido(m.blanco) or 'λ'}", T.texto_2, mono=True)],
                   spacing=8, wrap=True),
            ft.Row([chip(f"MTU: {r.resultado}", color_resultado(r.resultado)),
                    chip(f"{r.numero_pasos} pasos", T.texto_2),
                    chip(f"cinta 2 traducida: {traducida or 'λ'}", T.texto_2, mono=True)], spacing=8, wrap=True),
            aviso("Coinciden: la MTU se comportó como M sobre w." if iguales else
                  "No coinciden" + (" (algún resultado es inconcluso: suba el límite de pasos)."
                                    if INCONCLUSO in (d.resultado, r.resultado) else "."),
                  "exito" if iguales else ("aviso" if INCONCLUSO in (d.resultado, r.resultado) else "error")),
        ], spacing=10)

    # ------------------------------------------------------------------
    # La MTU paso a paso
    # ------------------------------------------------------------------
    def _construir_info_mtu(self) -> None:
        m = self.mtu
        self.info_mtu.content = ft.Column([
            ft.Row([chip(f"{m.cintas} cintas", T.acento), chip(f"{len(m.estados)} estados", T.texto_2),
                    chip(f"{len(m.transiciones)} transiciones", T.texto_2),
                    chip("Σ = {0, 1}", T.texto_2, mono=True)], spacing=8, wrap=True),
            texto(m.descripcion or m.nombre, 12.5, T.texto_3),
            ft.Row([boton("Importar MTU .jff", self.importar, ft.Icons.UPLOAD_FILE, "secundario"),
                    boton("Exportar MTU .jff", self.exportar, ft.Icons.DOWNLOAD_ROUNDED, "fantasma"),
                    boton("Usar la MTU propia", lambda e: self._usar_mtu(construir_mtu()), ft.Icons.RESTART_ALT,
                          "fantasma")], spacing=10, wrap=True),
        ], spacing=8)

    def _usar_mtu(self, m: MaquinaMulticinta) -> None:
        self.mtu = m
        self.estado.recordar("mtu.maquina", m)
        self._construir_info_mtu()
        refrescar(self.info_mtu)
        self.ejecutar()

    async def importar(self, e=None) -> None:
        archivo = await self.estado.abrir(["jff"])
        if archivo is None:
            return
        nombre, datos = archivo
        try:
            m = leer_jff_multicinta(datos, nombre.rsplit(".", 1)[0])
        except ErrorFormato as exc:
            self.estado.notificar(str(exc), "error")
            return
        m.descripcion = f"Importada de {nombre}: {m.cintas} cinta(s); la entrada ⟨M, w⟩ va en la cinta 1."
        self.estado.registrar(f"MTU importada de «{nombre}»", ft.Icons.UPLOAD_FILE)
        self._usar_mtu(m)

    async def exportar(self, e=None) -> None:
        await self.estado.guardar("mtu.jff", escribir_jff_multicinta(self.mtu), ["jff"])

    def ir(self, k: int) -> None:
        if self.resultado is None:
            return
        self.k = max(0, min(k, self.resultado.numero_pasos))
        self._actualizar()

    def _ir_a_campo(self) -> None:
        try:
            self.ir(int(self.ir_a.value or "0"))
        except ValueError:
            pass

    def _siguiente_paso_de_m(self, direccion: int) -> None:
        """Salta al siguiente (o anterior) momento en que la MTU termina de aplicar una transición de M."""
        r = self.resultado
        k = self.k + direccion
        while 0 < k < r.numero_pasos and not (r.aplicadas[k - 1].origen == "regresa"
                                               and r.aplicadas[k - 1].destino == "busca"):
            k += direccion
        self.ir(k)

    def _actualizar(self) -> None:
        if self.resultado is None:
            return
        r = self.resultado
        c = r.configuracion(self.k)
        n = r.numero_pasos
        final = self.k == n
        color = color_resultado(r.resultado)
        self.banner.content = aviso(
            f"La MTU {r.resultado} tras {n} pasos." if final else f"Paso {self.k} de {n}.",
            {ACEPTA: "exito", INCONCLUSO: "aviso"}.get(r.resultado, "error") if final else "info")
        self.controles.content = ft.Row([
            ft.Container(ft.Row([
                boton_icono(ft.Icons.FIRST_PAGE, lambda e: self.ir(0), "Configuración inicial"),
                boton_icono(ft.Icons.KEYBOARD_DOUBLE_ARROW_LEFT, lambda e: self._siguiente_paso_de_m(-1),
                            "Paso anterior de M"),
                boton_icono(ft.Icons.CHEVRON_LEFT, lambda e: self.ir(self.k - 1), "Paso anterior de la MTU"),
                boton_icono(ft.Icons.CHEVRON_RIGHT, lambda e: self.ir(self.k + 1), "Paso siguiente de la MTU"),
                boton_icono(ft.Icons.KEYBOARD_DOUBLE_ARROW_RIGHT, lambda e: self._siguiente_paso_de_m(1),
                            "Siguiente paso de M"),
                boton_icono(ft.Icons.LAST_PAGE, lambda e: self.ir(n), "Último paso"),
            ], spacing=0, tight=True), border_radius=11, bgcolor=T.superficie_2, border=ft.Border.all(1, T.borde)),
            chip(f"paso {self.k} / {n}", T.primario, mono=True),
            self.ir_a,
        ], spacing=10, wrap=True, vertical_alignment=ft.CrossAxisAlignment.CENTER)
        t = c.transicion
        self.panel_paso.content = ft.Column([
            ft.Row([texto("Estado de la MTU", 12.5, T.texto_3, width=170),
                    texto(c.estado, 13.5, color if final else T.acento, mono=True, peso=ft.FontWeight.W_700)]),
            ft.Row([texto("Qué hace", 12.5, T.texto_3, width=170),
                    texto(fase(self.mtu, c.estado) or "—", 13, expand=True)],
                   vertical_alignment=ft.CrossAxisAlignment.START),
            ft.Row([texto("Transición", 12.5, T.texto_3, width=170),
                    ft.Text(t.texto() if t else "—", size=12.5, font_family=FUENTE_MONO, color=T.texto,
                            selectable=True, expand=True)], vertical_alignment=ft.CrossAxisAlignment.START),
        ], spacing=8)
        filas = []
        for i, cinta in enumerate(c.cintas):
            trozo, cabeza = cinta.ventana(self.mtu.blanco, 30)
            celdas = [ft.Container(texto(s, 13, T.primario if j == cabeza else (T.texto_3 if s == "B" else T.texto),
                                         mono=True, peso=ft.FontWeight.W_700),
                                   width=22, height=28, alignment=ft.Alignment.CENTER, border_radius=4,
                                   bgcolor=alfa(T.primario, 0.18) if j == cabeza else T.superficie_2,
                                   border=ft.Border.all(2 if j == cabeza else 1, T.primario if j == cabeza else T.borde))
                      for j, s in enumerate(trozo)]
            nombre = NOMBRES_CINTAS[i] if self.mtu.cintas == 4 and i < len(NOMBRES_CINTAS) else f"Cinta {i + 1}"
            filas.append(ft.Column([
                ft.Row([texto(f"Cinta {i + 1}: {nombre}", 13, T.texto_2, peso=ft.FontWeight.W_600),
                        texto(f"cabeza en la posición {cinta.posicion}", 12, T.texto_3)], spacing=10, wrap=True),
                ft.Row(celdas, spacing=2, scroll=ft.ScrollMode.AUTO),
            ], spacing=6))
        if self.mtu.cintas == 4 and self.m is not None:
            simbolos = bloques_a_simbolos("".join(c.cintas[1].celdas))
            vista = " ".join(self.m.alfabeto_cinta[j - 1] if 0 < j <= len(self.m.alfabeto_cinta) else "?"
                             for j in simbolos)
            estado_m = c.cintas[3].contenido(self.mtu.blanco).count("0")
            filas.append(texto(f"Lectura de las cintas 2 y 4: M está en q{estado_m} y su cinta es [ {vista} ].",
                               12.5, T.acento))
        self.cintas.controls = filas
        refrescar(self.banner, self.controles, self.panel_paso, self.cintas)

    # ------------------------------------------------------------------
    def _contexto_ia(self) -> str:
        partes = ["Máquina de Turing universal de cuatro cintas (código ⟨M, w⟩, cinta de M en bloques, regla y "
                  "estado de M)."]
        if self.m is not None:
            partes.append(f"M decodificada:\n{self.m.definicion()}\nEntrada w = {self.w or 'λ'}.")
        if self.resultado is not None:
            c = self.resultado.configuracion(self.k)
            partes.append(f"Paso {self.k} de {self.resultado.numero_pasos}: estado {c.estado} "
                          f"({fase(self.mtu, c.estado)}). Resultado final: {self.resultado.resultado}.")
        return "\n".join(partes)

    def vista(self) -> ft.Control:
        casos = ft.Dropdown(label="Cargar uno de los 18 casos", width=340, dense=True, border_radius=RADIO_CHICO,
                            border_color=T.borde,
                            options=[ft.DropdownOption(key=str(i), text=f"{c.maquina} · {c.entrada or 'λ'} ({c.esperado})")
                                     for i, c in enumerate(CASOS)],
                            on_select=lambda e: self._cargar_caso(int(e.control.value)))
        maquinas = ft.Dropdown(label="O codificar una máquina de la sesión", width=300, dense=True,
                               border_radius=RADIO_CHICO, border_color=T.borde, value="0",
                               options=[ft.DropdownOption(key=str(i), text=m.nombre)
                                        for i, m in enumerate(self.estado.maquinas)],
                               on_select=lambda e: setattr(self, "indice_maquina", int(e.control.value)))
        entrada = tarjeta(ft.Column([
            texto("⟨M, w⟩ = transiciones de M (0^i 1 0^j 1 0^k 1 0^l 1 0^m, separadas por 11) 111 estados de "
                  "aceptación (0^i separados por 1) 111 entrada w (0^j separados por 1). Los espacios se ignoran.",
                  12.5, T.texto_3),
            ft.Row([casos], wrap=True),
            ft.Row([maquinas, self.cadena, boton("Codificar", self._codificar_sesion, ft.Icons.PIN, "secundario")],
                   spacing=12, vertical_alignment=ft.CrossAxisAlignment.START),
            ft.Row([self.codigo]),
            ft.Row([self.limite, boton("Decodificar y ejecutar", lambda e: self.ejecutar(), ft.Icons.PLAY_ARROW)],
                   spacing=12, vertical_alignment=ft.CrossAxisAlignment.START),
            self.error,
        ], spacing=12), "Entrada ⟨M, w⟩", ft.Icons.PIN)
        return ft.Column([
            titulo_pagina("Máquina de Turing universal",
                          "Decodifique ⟨M, w⟩, vea M y ejecute la MTU de cuatro cintas paso a paso.",
                          ft.Icons.MEMORY_ROUNDED, "Práctica 9"),
            entrada,
            ft.ResponsiveRow([
                ft.Container(tarjeta(self.panel_m, "M reconstruida desde ⟨M, w⟩", ft.Icons.GRID_ON),
                             col={"xs": 12, "lg": 7}),
                ft.Container(self.lienzo.control, col={"xs": 12, "lg": 5}),
            ], spacing=16, run_spacing=16),
            tarjeta(ft.Column([self.info_mtu, self.banner, self.controles, self.panel_paso, self.cintas], spacing=12),
                    "La MTU sobre ⟨M, w⟩", ft.Icons.MEMORY),
            tarjeta(self.directa, "Comparación con la simulación directa de M sobre w (Práctica 8)",
                    ft.Icons.COMPARE_ARROWS),
        ], spacing=20, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)


def construir(estado: Estado) -> ft.Control:
    return PaginaMTU(estado).vista()
