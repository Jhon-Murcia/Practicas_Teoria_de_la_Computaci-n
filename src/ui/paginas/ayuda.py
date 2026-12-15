"""Ayuda contextual: guía de uso y convenciones de cada módulo."""

from __future__ import annotations

import flet as ft

from ui.componentes.comunes import tarjeta, texto, titulo_pagina
from ui.estado import Estado
from ui.tema import T

SECCIONES: list[tuple[str, object, str]] = [
    (
        "Convenciones generales", ft.Icons.RULE,
        """
* **λ** representa la cadena vacía. En los campos de texto puede escribir `λ`, `lambda` o dejar el campo vacío.
* Los alfabetos se escriben separando los símbolos con comas o espacios: `a, b, c` o `0 1`.
* Los conjuntos de cadenas se presentan en **orden canónico**: primero por longitud y, dentro de cada
  longitud, en el orden en que se escribió el alfabeto.
* Todas las pantallas permiten **exportar** los resultados a un archivo de texto. En el navegador
  (aplicación servida desde el contenedor) el archivo se descarga directamente.
""",
    ),
    (
        "Cadenas: prefijos, sufijos y subcadenas", ft.Icons.TEXT_FIELDS,
        """
* Un **prefijo** de *w* es cualquier *u* tal que *w = uv*; un **sufijo**, cualquier *v* tal que *w = uv*.
* El programa **incluye λ y la propia w** entre los prefijos y los sufijos, porque *w = λw = wλ*.
  Por eso una cadena de longitud *n* tiene exactamente **n + 1** prefijos y **n + 1** sufijos.
* Una **subcadena** es cualquier *v* tal que *w = uvx*. Hay *n − k + 1* posiciones para cada
  longitud *k*, de modo que el máximo de subcadenas distintas es **n(n+1)/2 + 1** (contando λ);
  se alcanza cuando todos los símbolos de *w* son distintos.
""",
    ),
    (
        "Lenguajes: Σ*, Σ⁺ y el límite de 200 000 cadenas", ft.Icons.ALL_INCLUSIVE,
        """
* **Σⁿ** contiene las |Σ|ⁿ cadenas de longitud exactamente *n*. En particular **Σ⁰ = {λ}**.
* **Σ\\*** = Σ⁰ ∪ Σ¹ ∪ Σ² ∪ … contiene a λ; **Σ⁺** = Σ¹ ∪ Σ² ∪ … no la contiene: Σ⁺ = Σ\\* − {λ}.
* Ambos conjuntos son infinitos, así que el programa los **trunca** a la longitud máxima elegida.
  El número de cadenas es Σ |Σ|ⁱ, que crece exponencialmente. Antes de generar, el programa
  calcula ese número con la fórmula y **rechaza** la operación si supera 200 000 cadenas.
""",
    ),
    (
        "Editor de autómatas", ft.Icons.ACCOUNT_TREE,
        """
* **Herramientas**: *Seleccionar y mover* (arrastre estados o el fondo), *Estado* (clic en un espacio vacío),
  *Transición* (clic en el origen y luego en el destino; se piden los símbolos) y *Eliminar*.
* La **rueda del ratón** acerca o aleja; los botones de la barra ajustan la vista y ordenan el diagrama.
* El panel derecho tiene tres pestañas: **Propiedades** del elemento seleccionado, **Definición** formal
  (Q, Σ, q0, F y la quíntupla) y **Tabla δ**, donde cada celda se edita escribiendo los destinos.
* El tipo se deduce de δ: **AFD** si no hay λ y cada par (q, a) tiene a lo sumo un destino; **AFND** si
  algún par tiene varios; **AFND-λ** si hay transiciones λ. El diagnóstico indica qué estado y qué símbolo
  impiden el determinismo, si δ es parcial y si hay estados inaccesibles.
* Las transiciones λ se dibujan con línea discontinua de color ámbar. **Ctrl+Z** deshace y **Ctrl+Y** rehace.
""",
    ),
    (
        "Simulación", ft.Icons.PLAY_CIRCLE,
        """
* El no determinismo se simula **directamente, siguiendo todos los caminos a la vez**: en cada paso se
  mantiene el conjunto de estados activos y se le aplica la λ-clausura. Un AFD es el caso en que ese
  conjunto tiene un solo estado.
* Cada paso muestra los activos antes, las transiciones tomadas, el resultado de leer el símbolo, las
  transiciones λ y los activos después. Use los botones ⏮ ◀ ▶ ⏭ o la reproducción automática.
* El diagrama resalta en cada paso los estados activos y las transiciones usadas; la cinta separa lo
  **leído** de lo que falta **por leer**.
* La pestaña **Árbol de caminos** muestra cada computación posible con sus bifurcaciones.
* Una cadena se acepta si, al terminar, algún estado activo pertenece a F.
* En Conversiones, Minimización y Expresiones regulares se ven **lado a lado** el autómata original y el
  obtenido. Los estados de cualquier diagrama se pueden arrastrar.
""",
    ),
    (
        "Formatos de archivo y la convención para λ", ft.Icons.DESCRIPTION,
        """
* **.jff** (JFLAP): λ es el elemento `<read/>` vacío. JFLAP no guarda Σ: se deduce de los símbolos usados.
* **.json** y **.xml**: esquema propio con las cinco componentes; λ se escribe como `"lee": ""` y `lee=""`.
  Al leer se acepta también `λ`, `lambda` o `ε`.
* Exportar e importar son operaciones inversas: el mismo autómata produce exactamente el mismo archivo.
* *Guardar proyecto* conserva todos los autómatas de la sesión en un solo archivo `.alab.json`.
""",
    ),
    (
        "Conversiones (Práctica 3)", ft.Icons.TRANSFORM,
        """
* Todos los algoritmos muestran sus **pasos reales**: avance con ▶, retroceda con ◀ o reprodúzcalos.
  Cada paso resalta en el diagrama los estados y las aristas que intervienen y muestra su tabla.
* **λ-clausura**: elija un estado para ver cómo se calcula; abajo está la tabla de todas las clausuras.
* **Eliminar λ**: δ'(q, a) = λ-clausura(δ(λ-clausura(q), a)); pasan a ser de aceptación los estados cuya
  clausura contiene un estado de F.
* **Subconjuntos**: sólo se generan los subconjuntos alcanzables desde λ-clausura(q0); ∅ es el estado de error.
* **Autómata → ER**: eliminación de estados sobre un autómata generalizado con inicio I y final F.
* **Cadena completa**: AFN-λ → AFN → AFD → AFD mínimo, con el número de estados de cada etapa.
* El botón *Agregar a la sesión* lleva el resultado a la biblioteca para editarlo, simularlo o exportarlo.
""",
    ),
    (
        "Minimización y equivalencia", ft.Icons.COMPRESS,
        """
* Se eliminan los estados inaccesibles, se completa δ con un sumidero si hace falta y se refina la partición
  {F, Q − F} hasta que no cambia. Cada bloque final es un estado del AFD mínimo.
* La **tabla de pares distinguibles** muestra en qué ronda se marca cada par.
* Dos autómatas son **equivalentes** si sus AFD mínimos coinciden salvo el nombre de los estados. Si no lo son,
  se muestra la cadena más corta que los distingue.
""",
    ),
    (
        "Autómatas de pila (Práctica 6)", ft.Icons.LAYERS,
        """
* Cada transición se escribe `origen, lee, saca / mete -> destino`, por ejemplo `q0, a, X / YX -> q0`.
  `λ` en **lee** es una transición que no consume entrada; en **saca**, que no se retira nada del tope; en
  **mete**, que no se coloca nada.
* El primer símbolo de **mete** queda en el tope (la misma convención de JFLAP). En pantalla la pila se
  escribe con el fondo a la izquierda y el tope a la derecha.
* Se elige el símbolo inicial de la pila y el criterio: **estado final** o **pila vacía**. En ambos casos
  hay que consumir toda la cadena.
* Se siguen todos los recorridos a la vez. La pestaña **Configuraciones** muestra cada una (estado,
  entrada pendiente y pila); el diagrama y la tabla **Recorrido** muestran el que acepta, o si ninguno
  acepta, el que más entrada consumió. ◀ y ▶ avanzan o retroceden una transición.
* Se importan y exportan `.jff` de JFLAP y `.json`. JFLAP empieza siempre con Z en la pila; si el
  símbolo inicial es otro, al exportar se agrega un estado que cambia Z por ese símbolo.
""",
    ),
    (
        "Gramáticas y autómatas de pila (Práctica 7)", ft.Icons.ACCOUNT_TREE,
        """
* Una producción por línea, con **una sola variable** a la izquierda: `S -> aSb | λ`. Las variables son
  letras mayúsculas o nombres entre corchetes (`[q0,Z,q1]`); todo lo demás es terminal. El símbolo
  inicial es la variable de la primera línea.
* **Gramática → autómata de pila**: transición inicial `λ, Z / SZ`, una transición `λ, A / α` por cada
  producción, una `a, a / λ` por cada terminal y la salida `λ, Z / Z` al estado final. Cada transición
  lleva un número y un color, los mismos en la tabla, el diagrama y el recorrido.
* La misma cadena se procesa con el **analizador de la gramática** (Earley, siempre decide y da la
  derivación por la izquierda) y con el **simulador de pila** de la Práctica 6.
* El **reporte por cadena** marca *coinciden*, *inconcluso* (algún modelo llegó a su límite de
  exploración) o *discrepancia*. Una discrepancia refuta la equivalencia.
* **Autómata de pila → gramática**: construcción de las triplas `[p,X,q]`. Si el autómata acepta por
  estado final, antes se convierte a pila vacía con un fondo nuevo y un estado que vacía la pila.
* JFLAP toma **S** como símbolo inicial: al exportar a `.jff` se renombra si hace falta.
""",
    ),
    (
        "Máquinas de Turing (Práctica 8)", ft.Icons.MEMORY,
        """
* M = (Q, Σ, Γ, δ, q0, B, F). El blanco B está en Γ y no en Σ; la cabeza empieza sobre el primer
  símbolo de la entrada.
* Cada transición se escribe `estado, símbolo > siguiente, escribe, dirección`, por ejemplo
  `q0, a > q1, X, R`, con dirección L o R. No puede haber dos transiciones para el mismo estado y símbolo.
* La máquina se detiene cuando no hay transición: **acepta** si está en un estado de aceptación y
  **rechaza** si no. Si llega al **límite de pasos** sin detenerse, el resultado es **inconcluso**.
* La cinta crece hacia los dos lados; el número bajo cada celda es su posición (la entrada empieza en 0).
* **Máquina universal**: recibe la máquina y la entrada codificadas en ceros y unos (código de Hopcroft,
  Motwani y Ullman) y simula la máquina sobre tres cintas.
* Se importan los `.jff` de una cinta de JFLAP; el movimiento S se cambia por R y L.
""",
    ),
    (
        "Máquina de Turing universal (Práctica 9)", ft.Icons.DEVELOPER_BOARD,
        """
* ⟨M, w⟩ es una sola cadena: transiciones de M `0^i 1 0^j 1 0^k 1 0^l 1 0^m` separadas por `11`, luego
  `111`, los estados de aceptación (`0^i` separados por `1`), otra vez `111` y la entrada (`0^j`
  separados por `1`). q1 es el estado inicial, X1 el blanco, D1 = L y D2 = R.
* Si la cadena está mal formada se indica la **posición** del error y se marca con ^.
* La **MTU** es una máquina de Turing de cuatro cintas: el código, la cinta de M en bloques de ancho fijo,
  una regla con ese ancho y el estado de M. Se puede exportar a `.jff` e importar otra MTU de estados.
* ◀ ▶ avanzan un paso de la MTU; « » saltan al paso anterior o siguiente de M.
* Al final se compara con la simulación directa de M sobre w (Práctica 8).
""",
    ),
    (
        "Validación de varias cadenas", ft.Icons.PLAYLIST_ADD_CHECK,
        """
* En *Simulación → Varias cadenas* escriba una cadena por línea o cargue un archivo `.txt`
  (una por línea; `λ` es la vacía; las líneas en blanco se ignoran).
* *Guardar informe* descarga un `.txt` con el resultado de cada cadena.
""",
    ),
    (
        "Expresiones regulares (Práctica 4)", ft.Icons.FUNCTIONS,
        """
* Notación del curso: `+` unión, yuxtaposición para concatenar, `*` cerradura, `λ` palabra vacía, `∅`
  lenguaje vacío y paréntesis. Precedencia: `*` antes que la concatenación y ésta antes que `+`.
* `\\c` usa el carácter c como símbolo aunque sea un operador: `\\+`, `\\*`, `\\(`, `\\)` y `\\ ` (espacio).
  Los espacios sin escapar se ignoran.
* **Clases**: declare una por línea, `D = [0-9]` o `V = a+e+i+o+u`, y úsela como `{D}`.
* Si la expresión está mal formada se indica la **posición** del error con una flecha.
* **ER → Autómata** muestra el árbol sintáctico y la construcción de Thompson paso a paso; después se
  aplican los algoritmos de la Práctica 3 hasta el AFD mínimo. Cada etapa se exporta a `.jff`.
* **Autómata → ER** verifica que el autómata sea determinista (si no, indica el estado y el símbolo) y lo
  convierte por eliminación de estados. Puede comparar el resultado con la expresión de JFLAP.
* **No confunda** esta notación con la de `re`: en Python `+` significa «una o más veces» y la unión es `|`.
""",
    ),
    (
        "Validadores", ft.Icons.VERIFIED,
        """
* Correo, teléfono nacional, fecha y URL, cada uno definido con una expresión en la notación del curso y
  validado con su AFD mínimo. Se muestra también la traducción a `re` y el número de estados antes y
  después de minimizar.
* Toda expresión para correos o URL es una **aproximación** de la norma; la sección *Alcance y límites*
  indica qué casos quedan fuera.
""",
    ),
    (
        "Asistente de IA y Práctica", ft.Icons.AUTO_AWESOME,
        """
* El botón **Asistente IA** (arriba a la derecha) abre un chat que conoce lo que hay en la pantalla: el
  autómata abierto, el paso del algoritmo, la cadena simulada… Los botones *Explicar este paso* y
  *¿Por qué?* le envían la pregunta directamente.
* El asistente **explica, no resuelve ejercicios**: da pistas, no el autómata ni la expresión final.
  Puede equivocarse; los resultados del programa siempre los calculan los algoritmos.
* En **Práctica** el sistema califica tus respuestas comparándolas con una respuesta oculta (prueba de
  equivalencia) y, si fallan, muestra una cadena concreta. La IA puede darte una pista o proponer
  ejercicios nuevos, que el sistema valida antes de usarlos.
* Para activar la IA el servidor necesita la variable `IA_API_KEY` (una clave gratuita de Groq).
""",
    ),
    (
        "Atajos", ft.Icons.KEYBOARD,
        """
* **Enter** en un campo de texto ejecuta la operación principal de la pantalla.
* El botón de la parte inferior del menú alterna entre el **tema oscuro** y el **claro**.
* Los valores que escriba en cada pantalla se conservan al navegar entre módulos.
""",
    ),
]


def construir(estado: Estado) -> ft.Control:
    tarjetas = [
        tarjeta(ft.Markdown(md.strip(), selectable=True, extension_set=ft.MarkdownExtensionSet.GITHUB_WEB),
                titulo, icono)
        for titulo, icono, md in SECCIONES
    ]
    return ft.Column(
        [
            titulo_pagina("Ayuda y documentación",
                          "Guía rápida de uso y convenciones matemáticas adoptadas por el software.",
                          ft.Icons.HELP_ROUNDED),
            *tarjetas,
            texto("La documentación completa del proyecto está en el README del repositorio.",
                  12.5, T.texto_3),
        ],
        spacing=18,
    )
