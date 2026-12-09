"""Simulación gráfica de un autómata de pila (Prácticas 6 y 7).

Lo usan la pantalla de autómatas de pila y la de gramáticas: dibuja el autómata
en el lienzo de la Práctica 5 y permite avanzar o retroceder por transición,
mostrando el estado, la entrada pendiente, el tope y el contenido de la pila.
Sólo pinta lo que calcula :mod:`core.pila`.
"""

from __future__ import annotations

from typing import Callable, Optional

import flet as ft

from core.pila import AutomataPila, CuadroPila, ResultadoPila, TransicionPila, cuadros, grafo, mostrar, simular
from ui.componentes.comunes import aviso, boton, boton_icono, campo, chip, pestanas, refrescar, tarjeta, texto
from ui.componentes.lienzo import Lienzo
from ui.estado import Estado
from ui.geometria import una_por_linea
from ui.tema import FUENTE_MONO, T, alfa

PESTANAS = [("recorrido", "Recorrido"), ("configuraciones", "Configuraciones"), ("lote", "Varias cadenas")]


def tabla(filas: list[list[str]], anchos: list[int], resaltada: int = -1, al_pulsar: Optional[Callable] = None,
          colores: Optional[dict[int, str]] = None) -> ft.Control:
    """Tabla compacta; la fila 0 es el encabezado y ``al_pulsar`` recibe el índice de la fila sin contarlo."""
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


class SimuladorPila:
    def __init__(self, estado: Estado, clave: str, cadena: str = "aabb", lote: str = "ab\naabb\naab\nλ\nabab",
                 alto: int = 430):
        self.estado = estado
        self.clave = clave                     # prefijo para recordar los valores de la pantalla
        self.a: Optional[AutomataPila] = None
        self.numeros: dict[TransicionPila, int] = {}
        self.pestana = estado.recuperar(f"{clave}.pestana", "recorrido")
        self.resultado: Optional[ResultadoPila] = None
        self.cuadros: list[CuadroPila] = []
        self.k = 0
        self.lienzo = Lienzo(None, editable=False, alto=alto)
        self.lienzo.resumir = una_por_linea
        self.entrada = campo("Cadena de entrada", estado.recuperar(f"{clave}.cadena", cadena),
                             "λ o vacío para la cadena vacía", al_enviar=lambda e: self.simular(), expand=True)
        self.controles = ft.Container()
        self.cinta = ft.Container()
        self.panel_pila = ft.Container()
        self.banner = ft.Container()
        self.inferior = ft.Column(spacing=12)
        self.lote = campo("Una cadena por línea", estado.recuperar(f"{clave}.lote", lote),
                          multiline=True, min_lines=6, max_lines=12)
        self.tabla_lote = ft.Column(spacing=4)
        self.al_simular: Optional[Callable[[str], None]] = None

    # ------------------------------------------------------------------
    def usar(self, a: AutomataPila, numeros: Optional[dict[TransicionPila, int]] = None) -> None:
        """Cambia el autómata (``numeros`` numera las transiciones en el dibujo y en las tablas)."""
        self.a = a
        self.numeros = numeros or {}
        self.lienzo.usar(grafo(a, self.numeros))
        self.tabla_lote.controls = []
        self.simular(registrar=False)

    def etiqueta(self, t: Optional[TransicionPila]) -> str:
        if t is None:
            return "—"
        return f"{self.numeros[t]}) {t.etiqueta}" if t in self.numeros else t.etiqueta

    def simular(self, registrar: bool = True) -> None:
        if self.a is None:
            return
        cadena = self.entrada.value or ""
        self.estado.recordar(f"{self.clave}.cadena", cadena)
        self.resultado = simular(self.a, cadena)
        self.cuadros = cuadros(self.resultado)
        self.k = len(self.cuadros) - 1
        if registrar:
            r = self.resultado
            self.estado.registrar(f"«{mostrar(r.cadena)}» {'aceptada' if r.aceptada else 'rechazada'} por "
                                  f"«{self.a.nombre}»", ft.Icons.LAYERS, T.exito if r.aceptada else T.error)
        if self.al_simular is not None:
            self.al_simular(cadena)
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
        arista = None
        if c.transicion is not None:
            arista = (c.transicion.origen, c.transicion.destino)
        self.lienzo.resaltar({c.estado}, {arista} if arista else set(), color)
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
        transicion = "—"
        if c.transicion is not None:
            numero = f"{self.numeros[c.transicion]}) " if c.transicion in self.numeros else ""
            transicion = numero + c.transicion.texto()
        filas = [
            self._fila("Estado", c.estado, T.acento),
            self._fila("Transición", transicion),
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
        inconcluso = not ok and r.limite
        color = T.exito if ok else (T.aviso if inconcluso else T.error)
        titulo = "CADENA ACEPTADA" if ok else ("RESULTADO INCONCLUSO" if inconcluso else "CADENA RECHAZADA")
        self.banner.content = ft.Container(
            ft.Row([ft.Icon(ft.Icons.CHECK_CIRCLE if ok else (ft.Icons.HELP if inconcluso else ft.Icons.CANCEL),
                            color=color, size=30),
                    ft.Column([texto(titulo, 16, color, peso=ft.FontWeight.W_800),
                               texto(r.explicacion(self.a), 12.5, T.texto_2)], spacing=2, expand=True),
                    ft.TextButton("¿Por qué?", icon=ft.Icons.AUTO_AWESOME,
                                  tooltip="Pedir al asistente de IA que explique el resultado",
                                  on_click=lambda e: self.estado.preguntar_ia(
                                      "¿Por qué esta cadena se " + ("aceptó" if ok else "rechazó")
                                      + " en el autómata de pila? Explícalo con la pila en cada paso."))],
                   spacing=12),
            padding=16, border_radius=12, bgcolor=alfa(color, 0.1), border=ft.Border.all(1, alfa(color, 0.4)))

    # ------------------------------------------------------------------
    # Pestañas inferiores
    # ------------------------------------------------------------------
    def _cambiar_pestana(self, clave: str) -> None:
        self.pestana = clave
        self.estado.recordar(f"{self.clave}.pestana", clave)
        self._construir_inferior()
        refrescar(self.inferior)

    def _construir_inferior(self) -> None:
        contenido = {"recorrido": self._recorrido, "configuraciones": self._configuraciones,
                     "lote": self._lote}[self.pestana]()
        self.inferior.controls = [pestanas(PESTANAS, self.pestana, self._cambiar_pestana), contenido]

    def _recorrido(self) -> ft.Control:
        filas = [["#", "Estado", "Entrada pendiente", "Pila (fondo → tope)", "Transición", "Operación"]]
        for c in self.cuadros:
            filas.append([str(c.indice), c.estado, mostrar(c.pendiente), mostrar(c.pila_visible),
                          self.etiqueta(c.transicion), c.operacion()])
        titulo = ("Recorrido que acepta la cadena" if self.resultado.aceptada else
                  "Recorrido que más entrada consumió (ninguno acepta)")
        return ft.Column([
            texto(f"{titulo}. Haga clic en una fila para ir a ese paso.", 12.5, T.texto_3),
            tabla(filas, [34, 70, 140, 170, 150, 260], self.k + 1, self.ir),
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
                          "—" if c.padre is None else f"#{c.padre}", self.etiqueta(c.transicion)])
        extra = ([texto(f"… y {len(r.configuraciones) - limite} configuraciones más.", 12, T.texto_3)]
                 if len(r.configuraciones) > limite else [])
        return ft.Column([
            texto("Cada configuración es un estado, la entrada pendiente y la pila. Se exploran todos los recorridos "
                  f"a la vez, por niveles (número de transiciones). En total: {len(r.configuraciones)} "
                  "configuraciones distintas; en color, las del recorrido mostrado.", 12.5, T.texto_3),
            tabla(filas, [44, 40, 70, 140, 170, 70, 150], colores=colores),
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
        self.estado.recordar(f"{self.clave}.lote", self.lote.value or "")
        lineas = [x.strip() for x in (self.lote.value or "").splitlines() if x.strip()]
        filas = [["Cadena", "Resultado", "Configuraciones"]]
        colores = {}
        for w in lineas:
            r = simular(self.a, w)
            inconcluso = not r.aceptada and r.limite
            colores[len(filas)] = T.exito if r.aceptada else (T.aviso if inconcluso else T.error)
            filas.append([w, "acepta" if r.aceptada else ("inconcluso" if inconcluso else "rechaza"),
                          str(len(r.configuraciones))])
        self.tabla_lote.controls = [tabla(filas, [160, 140, 120], colores=colores)]
        refrescar(self.tabla_lote)

    # ------------------------------------------------------------------
    def contexto(self) -> str:
        if self.resultado is None or self.a is None:
            return ""
        c = self.cuadro
        return (f"Cadena simulada: «{mostrar(self.resultado.cadena)}». {self.resultado.explicacion(self.a)}\n"
                f"Paso mostrado {c.indice}: estado {c.estado}, entrada pendiente {mostrar(c.pendiente)}, "
                f"pila (fondo → tope) {mostrar(c.pila_visible)}, {c.operacion()}.")

    def vista(self, titulo: str = "Simulación") -> list[ft.Control]:
        """Las tarjetas de la simulación, para colocarlas en la columna de la pantalla."""
        entrada = tarjeta(ft.Column([self.entrada, self.controles], spacing=12), titulo, ft.Icons.KEYBOARD_OUTLINED)
        izquierda = ft.Column([self.lienzo.control, tarjeta(self.cinta)], spacing=14)
        derecha = ft.Column([self.banner, tarjeta(self.panel_pila, "Paso actual", ft.Icons.LAYERS)], spacing=14)
        return [
            entrada,
            ft.ResponsiveRow([ft.Container(izquierda, col={"xs": 12, "lg": 7}),
                              ft.Container(derecha, col={"xs": 12, "lg": 5})], spacing=16, run_spacing=16),
            tarjeta(self.inferior),
        ]
