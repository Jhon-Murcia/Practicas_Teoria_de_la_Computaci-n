

# AutómataLab

Escuela: Escuela Superior de Cómputo IPN

Estudiante: Jhon Sebastian Murcia Romero

Docente: Gabriel Hurtado áviles

Asignatura: Teoría de la Computación

10/11/2026


![pruebas](https://github.com/Jhon-Murcia/Practicas_Teoria_de_la_Computaci-n/actions/workflows/pruebas.yml/badge.svg)

AutómataLab es una aplicación para estudiar los temas de Teoría de la Computación: cadenas,
lenguajes, autómatas finitos y expresiones regulares. Está hecha en **Python con Flet** y se fue
construyendo práctica por práctica sobre el mismo programa. Se puede usar como aplicación de
escritorio, en el navegador desde un contenedor de Docker o desplegada en Render.

Este README es la documentación del proyecto.

## Contenido

1. [Cómo ejecutarlo](#cómo-ejecutarlo)
2. [Qué hace el programa](#qué-hace-el-programa)
3. [Práctica 1: cadenas y lenguajes](#práctica-1-cadenas-y-lenguajes)
4. [Práctica 2: autómatas, simulación y archivos](#práctica-2-autómatas-simulación-y-archivos)
5. [Práctica 3: conversiones y minimización](#práctica-3-conversiones-y-minimización)
6. [Práctica 4: expresiones regulares y validadores](#práctica-4-expresiones-regulares-y-validadores)
7. [Práctica 5: visualización de autómatas](#práctica-5-visualización-de-autómatas)
8. [Práctica 6: autómatas de pila](#práctica-6-autómatas-de-pila)
9. [Práctica 7: gramáticas y autómatas de pila](#práctica-7-gramáticas-y-autómatas-de-pila)
10. [Práctica 8: máquinas de Turing](#práctica-8-máquinas-de-turing)
11. [Práctica 9: máquina de Turing universal](#práctica-9-máquina-de-turing-universal)
12. [Práctica 10: detención de máquinas de Turing, modelado de problemas y compiladores](#práctica-10-detención-de-máquinas-de-turing-modelado-de-problemas-y-compiladores)
13. [Asistente de IA y sección de práctica](#asistente-de-ia-y-sección-de-práctica)
14. [Despliegue en Render](#despliegue-en-render)
15. [Entorno: Docker y tres versiones de Python](#entorno-docker-y-tres-versiones-de-python)
16. [Pruebas](#pruebas)
17. [Estructura del proyecto](#estructura-del-proyecto)
18. [Referencias](#referencias)

---

## Cómo ejecutarlo

### En la computadora

Desde la carpeta del proyecto (la que tiene `src/`):

```powershell
py -3.12 -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python src/app.py
```

En macOS o Linux se usa `python3 -m venv venv` y `source venv/bin/activate`.

Si se quiere abrir en el navegador en vez de una ventana:

```powershell
$env:FLET_FORCE_WEB_SERVER = "true"
$env:FLET_SERVER_PORT = "8550"
python src/app.py
```

y luego se abre http://localhost:8550.

### En otro equipo con Docker Desktop

Con Docker no hace falta instalar Python ni ninguna librería: la imagen ya trae Python, el entorno
virtual y todas las dependencias de `requirements.txt` con sus versiones fijas. Sólo se necesita
**Docker Desktop** (y Git para clonar el repositorio; también sirve descargarlo desde GitHub con
*Code → Download ZIP*).

1. Abrir Docker Desktop y esperar a que diga que el motor está corriendo (*Engine running*).
2. Clonar el repositorio y entrar a la carpeta `entorno/`:

   ```powershell
   git clone https://github.com/Jhon-Murcia/Practicas_Teoria_de_la_Computaci-n.git
   cd Practicas_Teoria_de_la_Computaci-n/entorno
   ```

3. Construir las imágenes. Sólo se hace la primera vez (o si cambia `requirements.txt`) y tarda unos
   minutos porque descarga Python e instala las dependencias dentro de la imagen:

   ```powershell
   docker compose build
   ```

4. Arrancar la aplicación con Python 3.12:

   ```powershell
   docker compose up py312
   ```

5. Abrir http://localhost:8550 en el navegador.
6. Para apagarla: `Ctrl+C` en la terminal y después `docker compose down`.

Las siguientes veces basta con abrir Docker Desktop y hacer los pasos 4 y 5. La carpeta del proyecto
se monta dentro del contenedor, así que los cambios en el código se ven sin volver a construir la
imagen.

Para correr las pruebas dentro de los contenedores, con cada versión de Python:

```powershell
docker compose run --rm py311 pytest -q
docker compose run --rm py312 pytest -q
docker compose run --rm py313 pytest -q
```

Para que el asistente de IA funcione dentro del contenedor, la clave se define en la misma terminal antes
de arrancarlo (Compose se la pasa al contenedor):

```powershell
$env:IA_API_KEY = "gsk_..."
docker compose up py312
```

Si sale el error *port is already allocated*, es porque otro programa ya usa el puerto 8550 (por ejemplo
la aplicación abierta fuera de Docker); hay que cerrarlo y volver a intentar.

### Para usar el asistente de IA

El asistente usa **Groq**, que es gratis. Hay que crear una cuenta en https://console.groq.com (no pide
tarjeta), ir a *API Keys*, crear una clave y ponerla en una variable de entorno antes de arrancar el
programa:

```powershell
$env:IA_API_KEY = "gsk_..."
```

Sin la clave todo el programa funciona igual, sólo que el asistente aparece desactivado.

---

## Qué hace el programa

El menú de la izquierda tiene estas secciones:

| Sección | Para qué sirve |
|---|---|
| Inicio | Resumen de la sesión y accesos rápidos |
| Cadenas | Prefijos, sufijos y subcadenas de una cadena |
| Lenguajes | Σ*, Σ⁺ y Σⁿ, y operaciones entre lenguajes finitos |
| Editor | Dibujar y editar autómatas (AFD, AFND y AFND-λ) |
| Simulación | Probar cadenas paso a paso |
| Archivos | Abrir y guardar autómatas en `.jff`, `.json` y `.xml` |
| Autómatas de pila | Definir, dibujar y simular autómatas de pila |
| Gramáticas | Convertir gramáticas en autómatas de pila y al revés, y comparar los dos modelos |
| Máquinas de Turing | Definir, dibujar y simular máquinas de Turing paso a paso; máquina universal |
| Máquina universal | Decodificar ⟨M, w⟩ y ejecutar la MTU de cuatro cintas paso a paso |
| Conversiones | λ-clausura, quitar transiciones λ, construcción de subconjuntos y autómata → expresión regular |
| Minimización | AFD mínimo y comparar si dos autómatas son equivalentes |
| Expresiones regulares | De expresión regular a autómata y al revés |
| Validadores | Correo, teléfono, fecha y URL validados con autómatas |
| Práctica | Ejercicios que el sistema califica, con pistas de la IA |
| Ayuda | Guía rápida y convenciones |

En todas las secciones está el botón **Asistente IA** arriba a la derecha. Hay tema oscuro y claro.

---

## Práctica 1: cadenas y lenguajes

**Cadenas.** Para una cadena *w* se calculan todos sus prefijos, sufijos y subcadenas, y se pueden
guardar en un archivo de texto. La cadena vacía se escribe λ.

Se tomó la convención de que λ y la propia *w* sí cuentan como prefijo y como sufijo, porque
*w* = λ*w* = *w*λ. Por eso una cadena de longitud *n* tiene **n + 1 prefijos** y **n + 1 sufijos**.
Las subcadenas distintas son como máximo **n(n + 1)/2 + 1** (contando λ): hay *n − k + 1* posiciones
para cada longitud *k*. Ese máximo sólo se alcanza cuando todos los símbolos son diferentes; por
ejemplo `abcd` tiene 11 y `abba` sólo 9.

**Lenguajes.** Se generan Σ*, Σ⁺ y Σⁿ hasta una longitud que elige el usuario. Σ⁰ = {λ}, porque la
única cadena de longitud 0 es la vacía, y por eso Σ* − Σ⁺ = {λ}. Como Σ* es infinito, el programa sólo
muestra las cadenas hasta la longitud máxima. El número de cadenas es 1 + |Σ| + |Σ|² + … + |Σ|ⁿ y crece
muy rápido; antes de generarlas el programa hace la cuenta con esa fórmula y **rechaza** cualquier caso
de más de 200 000 cadenas. Por ejemplo, con Σ = {0, 1} y longitud 16 salen 131 071 (se acepta), pero
con longitud 17 saldrían 262 143 (se rechaza).

También hay concatenación, unión, intersección, diferencia, potencia y reflexión de lenguajes finitos.

---

## Práctica 2: autómatas, simulación y archivos

**Editor.** Los estados y transiciones se dibujan con el mouse: herramienta *Estado* para crear,
*Transición* para unir dos estados (se escriben los símbolos y hay un botón para insertar λ),
*Eliminar* y *Mover*. La rueda del mouse hace zoom. A la derecha hay tres pestañas: propiedades del
elemento seleccionado, la definición formal (Q, Σ, q0, F) y la tabla δ, que también se puede editar.

El programa decide solo el tipo: es **AFD** si cada pareja (estado, símbolo) tiene a lo mucho un
destino y no hay λ; **AFND** si alguna tiene varios destinos; **AFND-λ** si hay transiciones λ. Si no es
determinista, dice qué estado y qué símbolo lo impiden.

**Simulación.** Para los no deterministas se simulan **todos los caminos a la vez**: en cada paso se
guarda el conjunto de estados activos y se le aplica la λ-clausura. Se eligió así en lugar de convertir
primero a AFD porque la conversión puede producir hasta 2ⁿ estados, mientras que simular directo cuesta
del orden de |w|·|Q|² y deja ver en cada paso qué pasa con la λ-clausura. Un AFD es el caso en el que
ese conjunto tiene un solo estado. La pantalla muestra la cinta, el paso actual, la traza completa y un
**árbol de caminos** con todas las ramas de un AFND.

**Archivos.** Se leen y escriben `.jff` (JFLAP), `.json` y `.xml`. En los tres formatos la transición λ
se escribe con el símbolo vacío: `<read/>` en JFLAP, `"lee": ""` en JSON y `lee=""` en XML. JFLAP no
guarda el alfabeto, así que al abrir un `.jff` se deduce de las transiciones. Exportar e importar dan
exactamente el mismo archivo. También se puede guardar un proyecto con todos los autómatas de la sesión.

**Autómata de aplicación: una conexión TCP.** Se modeló el ciclo de vida de una conexión TCP según el
diagrama de estados del RFC 793. Cada símbolo es un evento y una cadena se acepta si la conexión vuelve
a quedar cerrada.

| Símbolo | Evento | Símbolo | Evento |
|---|---|---|---|
| P | abrir en modo pasivo | K | llega ACK |
| A | abrir en modo activo (se manda SYN) | F | llega FIN |
| E | enviar datos desde LISTEN | X | llega FIN+ACK |
| S | llega SYN | R | llega RST |
| Y | llega SYN+ACK | C | la aplicación cierra |
| T | se vence el temporizador 2·MSL | | |

Q = {CLOSED, LISTEN, SYN_SENT, SYN_RCVD, ESTABLISHED, FIN_WAIT_1, FIN_WAIT_2, CLOSING, TIME_WAIT,
CLOSE_WAIT, LAST_ACK}, q0 = CLOSED y F = {CLOSED}. Es un AFD con δ parcial: un evento sin transición hace
que la secuencia se rechace. Algunas pruebas:

| Cadena | Resultado | Recorrido |
|---|---|---|
| `PSKFCK` | acepta | CLOSED → LISTEN → SYN_RCVD → ESTABLISHED → CLOSE_WAIT → LAST_ACK → CLOSED |
| `AYCKFT` | acepta | CLOSED → SYN_SENT → ESTABLISHED → FIN_WAIT_1 → FIN_WAIT_2 → TIME_WAIT → CLOSED |
| `AYCXT` | acepta | … → FIN_WAIT_1 → TIME_WAIT → CLOSED |
| `PSK` | rechaza | se queda en ESTABLISHED |
| `K` | rechaza | no hay transición desde CLOSED |

El autómata está en `automatas/aplicacion/` y en *Editor → Ejemplos*.

---

## Práctica 3: conversiones y minimización

Todos los algoritmos están programados en Python sin bibliotecas de autómatas, y se ven **paso a paso**
sobre el diagrama: se puede avanzar, regresar o reproducir los pasos.

| Algoritmo | Idea | Costo aproximado |
|---|---|---|
| λ-clausura | Estados a los que se llega desde q usando sólo λ (recorrido con una pila) | O(\|Q\| + transiciones λ) por estado |
| Quitar λ | δ'(q, a) = λ-clausura(δ(λ-clausura(q), a)); pasan a ser finales los estados cuya clausura toca F | O(\|Q\|³·\|Σ\|) |
| Subconjuntos | Cada estado del AFD es un conjunto de estados del AFN; **sólo se generan los alcanzables** desde λ-clausura(q0). ∅ es el estado de error | hasta 2^\|Q\| subconjuntos |
| Minimización | Se quitan los inaccesibles, se completa δ con un estado sumidero si falta y se refina la partición {F, Q − F} hasta que ya no cambia. También está la tabla de pares distinguibles | O(\|Q\|²·\|Σ\|) |
| Equivalencia | Dos AFD son equivalentes si sus AFD mínimos son iguales salvo el nombre de los estados; si no, se muestra la cadena más corta en la que difieren | |
| Autómata → ER | Eliminación de estados: se agregan un inicio I y un final F, y al quitar q se hace R(p,r) = R(p,r) + R(p,q)R(q,q)*R(q,r) | O(\|Q\|³) operaciones |

Ejemplo: con el AFND que acepta las cadenas que terminan en `ab`, la construcción de subconjuntos genera
sólo 3 de los 8 posibles ({q0}, {q0,q1} y {q0,q2}) y la eliminación de estados da `(a+b)*ab`. En cambio,
con «el tercer símbolo desde el final es 1» se generan los 8: esa familia sí llega a la cota 2ⁿ.

En *Simulación → Varias cadenas* se puede cargar un `.txt` con una cadena por línea, validarlas todas y
guardar un informe.

---

## Práctica 4: expresiones regulares y validadores

**Notación que acepta el analizador.**

| Qué | Cómo se escribe |
|---|---|
| Unión | `+` |
| Concatenación | poner una cosa junto a la otra: `ab` |
| Cerradura de Kleene | `*` |
| Palabra vacía / lenguaje vacío | `λ` / `∅` |
| Agrupar | `( )` |
| Usar un operador como símbolo | `\+`, `\*`, `\(`, `\)`, `\ ` (espacio) |
| Clase de símbolos | se declara `D = [0-9]` y se usa como `{D}` |

La precedencia es `*`, luego la concatenación y al final `+`. Si la expresión está mal escrita, el
programa dice en qué posición está el error y la marca con una flecha. Ojo: en el módulo `re` de Python
el `+` significa «una o más veces» y la unión es `|`; no hay que confundir las dos notaciones.

**De expresión a autómata.** Se muestra el árbol sintáctico y luego la construcción de Thompson paso a
paso (casos básicos, unión, concatenación y cerradura). Después se reutilizan los algoritmos de la
Práctica 3 hasta llegar al AFD mínimo, y cada etapa se puede exportar a `.jff`. Por ejemplo, `(a+b)*abb`
da un AFN-λ de 14 estados, un AFD de 5 y un AFD mínimo de 4.

**De autómata a expresión.** Se abre un `.jff`, el programa revisa si es determinista (si no, dice el
estado y el símbolo que fallan) y aplica la eliminación de estados. La expresión que dio JFLAP se puede
escribir para compararla: las dos se convierten en AFD mínimos y se revisa si son equivalentes.

**Validadores.** Cada uno está escrito en la notación del curso y se valida con su AFD mínimo:

| Validador | AFD antes de minimizar | AFD mínimo | Norma consultada |
|---|---|---|---|
| Correo electrónico | 19 | 9 | RFC 5322 (dot-atom) |
| Teléfono de México (10 dígitos) | 54 | 26 | marcación nacional del IFT |
| Fecha (DD/MM/AAAA y AAAA-MM-DD) | 74 | 26 | ISO 8601 |
| URL (http y https) | 22 | 15 | RFC 3986 |

Ninguna expresión cubre toda la norma. Por ejemplo, el correo no acepta partes locales entre comillas,
la fecha acepta 31/02/2026 porque no revisa los días de cada mes y la URL no acepta la consulta `?…`.
La pantalla muestra todos los límites de cada uno, la expresión en la notación del curso y su versión
en `re` de Python.

Para comprobar que el autómata y `re.fullmatch` coinciden, las pruebas generan **600 cadenas por
validador**: 40 % sacadas al azar del lenguaje, 40 % que son esas mismas cadenas con un cambio pequeño
(insertar, borrar, cambiar o duplicar un carácter) y 20 % aleatorias. En todas coinciden.

---

## Práctica 5: visualización de autómatas

En esta práctica se amplió el dibujo y la simulación gráfica del programa. Todo el dibujo está hecho
directamente sobre el lienzo de Flet (`flet.canvas`), sin bibliotecas de diagramas.

### Dibujo del autómata

Se dibuja cualquier autómata de la sesión, sea AFD, AFND o AFND-λ, ya sea creado en el Editor o
importado desde `.jff`, `.json` o `.xml`.

- **Estados:** círculos con su nombre. El inicial tiene una flecha de entrada y los de aceptación,
  doble círculo.
- **Transiciones:** flechas con sus símbolos. Si varias van al mismo destino, se juntan en una sola
  etiqueta (`a, b`, o un rango como `a-c`). Las λ van con línea punteada de otro color.
- **Ciclos sobre un mismo estado:** se dibujan como un lazo encima del estado.
- **Transiciones en los dos sentidos** entre dos estados: se dibujan como dos arcos curvados hacia lados
  distintos, para que no se encimen las flechas ni las etiquetas.

Las curvas son de Bézier y la punta de flecha se calcula con la dirección de la curva en el borde del
círculo (`src/ui/geometria.py`). El dibujo en sí está en `src/ui/componentes/lienzo.py`.

**Posición inicial de los estados.** Se calcula con un procedimiento propio por capas
(`src/core/disposicion.py`):

1. Se hace un recorrido en anchura desde el estado inicial.
2. La capa de cada estado es su distancia al inicial (cuántas transiciones hay que seguir). Cada capa
   es una columna, de modo que el diagrama se lee de izquierda a derecha.
3. Dentro de cada columna, los estados se reparten de arriba abajo y se centran verticalmente.
4. Los estados a los que no se llega desde el inicial van en una última columna.

Si el autómata ya trae posiciones (por ejemplo, un `.jff` de JFLAP) se respetan. Si sólo faltan las de
algunos estados, éstos se agregan en filas debajo del dibujo para no caer encima de otro.

**Reubicar estados.** Cualquier estado se puede arrastrar con el ratón. Arrastrar el fondo mueve la
vista y la rueda del ratón acerca o aleja. En el Editor están además los botones *Ajustar a la vista* y
*Ordenar automáticamente*.

**Resultados de las Prácticas 3 y 4.** En cada conversión se ven lado a lado el autómata original y el
obtenido:

| Pantalla | Izquierda | Derecha |
|---|---|---|
| Conversiones → Eliminar λ | Autómata original | AFN sin λ |
| Conversiones → Subconjuntos | Autómata original | AFD por subconjuntos |
| Conversiones → Cadena completa | Autómata original | AFD mínimo |
| Minimización → Minimizar AFD | AFD de entrada | AFD mínimo |
| Expresiones regulares → ER → Autómata | AFN-λ de Thompson | AFD mínimo |

Además, cada algoritmo se puede recorrer paso a paso y el diagrama resalta en cada paso los estados y
las transiciones que intervienen.

### Simulación gráfica

En **Simulación**:

1. Se elige el autómata y se escribe la cadena (`λ` o vacío para la cadena vacía).
2. **Validar** calcula la simulación completa.
3. Con los botones ⏮ ◀ ▶ ⏭ se avanza o se retrocede símbolo por símbolo; el botón del centro la
   reproduce sola.

En cada paso:

- El diagrama resalta el **estado actual** y la **transición usada**. En un AFND o AFND-λ se resalta
  el **conjunto de estados activos** y todas las transiciones que se tomaron, incluidas las λ de la
  clausura.
- La **cinta** muestra los símbolos ya leídos, el que se acaba de leer y los que faltan, y debajo dice
  *Leído* y *Por leer*.
- Al terminar, el diagrama se pinta de verde o de rojo y aparece **CADENA ACEPTADA** o **CADENA
  RECHAZADA**, con la explicación.

### Cálculo separado del dibujo

El lienzo no calcula nada, sólo pinta lo que le dan dos módulos que no dependen de Flet:

- `src/core/disposicion.py`: dónde va cada estado.
- `src/core/animacion.py`: qué se resalta en cada paso. A partir del recorrido del simulador
  (`src/core/simulacion.py`) arma un *cuadro* por posición de la cinta, con los estados activos, las
  transiciones usadas, la parte leída, la parte pendiente y, en el último cuadro, si la cadena se acepta.

### Pruebas automatizadas

Están en `tests/test_visualizacion.py` y corren en la integración continua con Python 3.11, 3.12 y 3.13:

- **Posición única de cada estado.** Para los ejemplos, todos los archivos de `automatas/`, los
  resultados de cada conversión de la Práctica 3, las etapas de Thompson de varias expresiones y
  autómatas aleatorios, se comprueba que ningún par de estados comparte posición ni queda a menos de
  un diámetro de distancia. También se prueba completar posiciones sin mover las que ya existían.
- **Lo que se resalta coincide con el recorrido.** En más de 1000 casos (autómatas de ejemplo y
  aleatorios, con todas las cadenas cortas), la secuencia de estados resaltados es igual a la que
  calcula un simulador de referencia escrito aparte en la prueba. Además, cada transición resaltada
  existe en δ y sale de un estado que estaba activo; en un AFD se resalta un solo estado y una sola
  transición por paso.
- **El resultado final coincide con el de las prácticas anteriores.** El veredicto del último cuadro es
  igual al de la simulación de la Práctica 2, es el mismo en el autómata original y en cada conversión
  de la Práctica 3, y coincide con la expresión regular de la que salió el autómata (Práctica 4).

```powershell
pytest -q tests/test_visualizacion.py
```

---

## Práctica 6: autómatas de pila

Se agregó al programa la sección **Autómatas de pila**, en el grupo *Autómatas* del menú. Reutiliza el
lienzo y la simulación gráfica de la Práctica 5, y toda la lógica está en Python puro, separada de la
interfaz.

### Índice de evidencias

| Archivo | Qué contiene |
|---|---|
| `src/core/pila.py` | Modelo del autómata de pila, operaciones de pila, simulación y cuadros de la animación |
| `src/core/ejemplos_pila.py` | Los cinco autómatas de ejemplo |
| `src/formatos/pila_fmt.py` | Lectura y escritura de `.jff` (JFLAP) y `.json` |
| `src/ui/paginas/pila.py` | La pantalla: definición, dibujo y simulación |
| `automatas/practica6/*.jff`, `*.json` | Los ejemplos, listos para abrir en JFLAP o en el programa |
| `automatas/practica6/*.cadenas.txt` | Las cadenas de prueba de cada ejemplo |
| `automatas/practica6/*.jflap.txt` | El resultado de JFLAP 7.1 para cada cadena |
| `herramientas/casos_practica6.py` | Exporta los ejemplos y genera las listas de cadenas |
| `herramientas/jflap/ResultadosJFLAP.java` | Corre el simulador de JFLAP sobre las cadenas |
| `tests/test_pila.py` | Las pruebas de esta práctica |

### Cómo se escribe un autómata de pila

Un autómata de pila es M = (Q, Σ, Γ, δ, q0, Z0, F). En la pantalla se llenan:

- **Estados (Q)**, **estado inicial (q0)** y **estados finales (F)**.
- **Símbolo inicial de pila (Z0)**: lo que hay en la pila al empezar.
- **Criterio de aceptación**: *estado final* o *pila vacía*.
- **Transiciones**, una por línea, con la forma

  ```
  origen, lee, saca / mete -> destino
  ```

  Por ejemplo `q0, a, X / YX -> q0` quiere decir: en q0, si se lee `a` y el tope es `X`, se saca `X`, se
  mete `YX` y se queda en q0. Es decir, se apila una `Y`.

Reglas:

- `λ` en **lee** es una transición que no consume entrada. En **saca** quiere decir que no se retira
  nada (la transición sirve con cualquier tope). En **mete** quiere decir que no se coloca nada (desapilar).
- El **primer** símbolo de *mete* queda en el tope. Es la misma convención de JFLAP.
- Σ y Γ no se escriben: se deducen de las transiciones y se muestran arriba, junto con si el autómata
  es determinista.

El botón **Aplicar definición** revisa todo y, si una línea está mal escrita, dice cuál.

### Dibujo

El diagrama usa el mismo lienzo de la Práctica 5: el inicial tiene flecha de entrada y los finales,
doble círculo. Cada transición se etiqueta con `lee, saca / mete`. Si hay varias entre los mismos dos
estados, van una por línea. La posición inicial sale de la disposición por capas y los estados se pueden
arrastrar.

### Simulación gráfica

1. Escribir la cadena (`λ` o vacío para la cadena vacía) y pulsar **Simular**.
2. Con ◀ y ▶ se retrocede o avanza **una transición** a la vez; ⏮ y ⏭ van al inicio y al final.

En cada paso:

- el diagrama resalta el **estado** y la **transición** usada;
- la cinta separa lo **leído** de la **entrada pendiente**;
- el panel *Paso actual* muestra la transición, la operación sobre la pila, el **tope** y el **contenido
  completo de la pila**, dibujada como una columna con el tope arriba. En texto se escribe con el fondo a
  la izquierda y el tope a la derecha, como en el Anexo 1 de la práctica;
- al terminar aparece **CADENA ACEPTADA** o **CADENA RECHAZADA**, con la explicación.

Abajo hay tres pestañas:

- **Recorrido**: la tabla paso a paso (estado, entrada pendiente, pila, transición y operación). Al
  hacer clic en una fila se va a ese paso.
- **Configuraciones**: todas las configuraciones que se exploraron.
- **Varias cadenas**: valida una lista de cadenas de una vez.

**No determinismo y transiciones λ.** La simulación sigue todos los recorridos a la vez, con una búsqueda
en anchura sobre configuraciones. Cada configuración es un **estado, la entrada pendiente y la pila**, y
dos recorridos que llegan a la misma se juntan. Las transiciones λ se aplican sin consumir entrada.

Una cadena se acepta si **al menos un recorrido** consume toda la cadena y cumple el criterio: estar en
un estado final, o tener la pila vacía. Si alguno acepta, se muestra ese recorrido. Si ninguno acepta,
se muestra el que más entrada consumió.

Un ciclo de transiciones λ que apila sin fin daría infinitas configuraciones. Por eso la búsqueda tiene
un tope de configuraciones y de altura de la pila; si se alcanza, el resultado lo avisa.

Con la cadena `aabb` y el primer ejemplo, la tabla *Recorrido* es la misma del Anexo 1:

| # | Estado | Entrada pendiente | Pila | Operación |
|---|---|---|---|---|
| 0 | q0 | aabb | X | configuración inicial |
| 1 | q0 | abb | XY | apila Y al leer a |
| 2 | q0 | bb | XYY | apila Y al leer a |
| 3 | q1 | b | XY | desapila Y al leer b |
| 4 | q1 | λ | X | desapila Y al leer b |
| 5 | q2 | λ | X | no cambia la pila sin leer (transición λ) |

### Ejemplos incluidos

| Ejemplo | Lenguaje | Qué muestra |
|---|---|---|
| aⁿbⁿ (Anexo 1) | { aⁿbⁿ \| n ≥ 1 } | El ejemplo de la práctica, con X como fondo; acepta por estado final |
| w c wᴿ | palíndromos con una c en el centro | Un autómata determinista |
| w wᴿ | palíndromos de longitud par | No determinismo: una transición λ «adivina» la mitad |
| Paréntesis balanceados | ( ) bien anidados | Acepta por pila vacía |
| Igual número de a y b | #a = #b | Apilar y desapilar dos símbolos distintos |

### Archivos y JFLAP

Se importan y exportan autómatas de pila en `.jff` (el formato de JFLAP) y en `.json`.

JFLAP siempre empieza con `Z` en la pila y no guarda el criterio de aceptación. Por eso:

- al importar un `.jff`, el símbolo inicial es `Z` y el criterio es estado final (se puede cambiar
  después);
- al exportar un autómata cuyo símbolo inicial no es `Z` (como el del Anexo, que usa `X`), se agrega un
  estado inicial `ini` con la transición `λ, Z / X`. Así JFLAP simula exactamente el mismo autómata.

El `.json` guarda las siete componentes completas.

### Pruebas y comparación con JFLAP

Las pruebas están en `tests/test_pila.py` y corren en la integración continua con Python 3.11, 3.12 y 3.13:

- **Operaciones de pila**: apilar, desapilar, reemplazar, sacar dos símbolos, no tocar la pila y vaciarla;
  y que no se pueda sacar un símbolo que no está en el tope.
- **Transiciones λ**: no consumen entrada, y un ciclo λ que apila sin fin termina sin colgarse.
- **Aceptación y rechazo**: cada ejemplo acepta exactamente su lenguaje, comparado con una definición
  independiente en Python, con todas las cadenas hasta longitud 8 (5 si el alfabeto tiene 3 símbolos).
  También se prueban los dos criterios, y que no se acepte si sobra entrada aunque la pila esté vacía.
- **Recorrido**: la tabla del Anexo 1 sale igual, y cada paso del recorrido es una transición aplicable
  desde el paso anterior.
- **Archivos**: guardar y abrir el `.json` da el mismo autómata, y el `.jff` (con el ajuste de `Z`)
  acepta el mismo lenguaje.
- **Comparación con JFLAP**: para cada ejemplo, el programa da el mismo resultado que JFLAP 7.1 en todas
  las cadenas de su archivo `.jflap.txt`, unas 2 400 en total.

**Cómo se obtuvieron los resultados de JFLAP.** `herramientas/jflap/ResultadosJFLAP.java` carga cada
`.jff` con las clases de JFLAP 7.1 y simula cada cadena con `PDAStepByStateSimulator`, la misma clase que
usa *Input → Multiple Run*, con el criterio de aceptación de cada ejemplo. Los resultados quedan guardados
en el repositorio, así que la integración continua no necesita JFLAP. Para volver a generarlos:

```powershell
python herramientas/casos_practica6.py C:\ruta\a\JFLAP7.1.jar
```

Para correr sólo las pruebas de esta práctica:

```powershell
pytest -q tests/test_pila.py
```

---

## Práctica 7: gramáticas y autómatas de pila

Se agregó la sección **Gramáticas**, en el grupo *Autómatas* del menú. Tiene dos pestañas: **Gramática →
autómata de pila** y **Autómata de pila → gramática**. Reutiliza el lienzo de la Práctica 5 y el
simulador de la Práctica 6, que ahora es un componente compartido por las dos pantallas. Toda la lógica
está en Python puro, separada de la interfaz.

### Índice de evidencias

| Archivo | Qué contiene |
|---|---|
| `src/core/gramatica.py` | Gramáticas, lectura del texto, analizador de Earley y derivación por la izquierda |
| `src/core/ejemplos_gramatica.py` | Las cinco gramáticas de ejemplo y el autómata de pila del ejemplo de clase |
| `src/algoritmos/gic_ap.py` | Conversión gramática → autómata de pila y reporte de comparación por cadena |
| `src/algoritmos/ap_gic.py` | Conversión autómata de pila → gramática (construcción de las triplas) |
| `src/formatos/gramatica_fmt.py` | Gramáticas en `.jff` de JFLAP |
| `src/ui/paginas/gramatica.py` | La pantalla |
| `src/ui/componentes/simulador_pila.py` | La simulación gráfica compartida con la Práctica 6 |
| `automatas/practica7/*.gramatica.jff` | Las gramáticas de ejemplo |
| `automatas/practica7/*.ap.jff` | El autómata de pila que construye este programa para cada gramática |
| `automatas/practica7/*.ap-jflap.jff` | El autómata de pila que construye JFLAP con su conversión LL |
| `automatas/practica7/ejemplo-de-clase.ap-original.jff` | El autómata de partida del ejemplo de clase |
| `automatas/practica7/*.cadenas.txt`, `*.jflap.txt` | Las cadenas de prueba y los resultados de JFLAP |
| `automatas/practica7/inversa/` | Las gramáticas que salen de los autómatas de la Práctica 6, con sus resultados en JFLAP |
| `herramientas/casos_practica7.py` | Exporta todo lo anterior |
| `herramientas/jflap/ResultadosGramaticaJFLAP.java` | Corre el analizador y la conversión de JFLAP |
| `tests/test_gramatica.py` | Las pruebas de esta práctica |

### Cómo se escribe una gramática

Una producción por línea, con **una sola variable** a la izquierda y las alternativas separadas por `|`:

```
S -> aSb | λ
```

- Las variables son letras mayúsculas (`S`, `A`…) o nombres entre corchetes (`[q0,Z,q1]`); cualquier
  otro carácter es un terminal. Los espacios no cuentan.
- `λ` (o `ε`, o un lado derecho vacío) es la cadena vacía. Se acepta `->` o `→`.
- El símbolo inicial es la variable de la primera línea.

Si a la izquierda hay más de un símbolo, o algo que no es una variable, el programa dice en qué línea
está el problema. En **Cargar ejemplo** están las cinco gramáticas:

| Ejemplo | Gramática | Qué muestra |
|---|---|---|
| Ejemplo de clase | `S -> aSb \| λ` | Acepta λ, ab y aabb; rechaza abab y aabbab |
| Paréntesis balanceados | `S -> (S)S \| λ` | Producciones λ |
| Palíndromos | `S -> aSa \| bSb \| a \| b \| λ` | Varias producciones para una variable |
| Igual número de a y b | `S -> aSbS \| bSaS \| λ` | Una gramática ambigua |
| Expresiones aritméticas | `S -> S+T \| T`, `T -> T*F \| F`, `F -> (S) \| i` | Recursión por la izquierda: hay cadenas inconclusas |

### Gramática → autómata de pila

Se usa la construcción de Hopcroft, Motwani y Ullman (2007, sec. 6.3.1), con los tres estados de la
conversión LL de JFLAP. El autómata simula una **derivación por la izquierda**: la pila guarda lo que falta
derivar.

| # | Tipo | Transición | Qué hace |
|---|---|---|---|
| 1 | Inicial | `q0, λ, Z / SZ -> q1` | Pone el símbolo inicial S sobre el fondo Z |
| una por producción A → α | Producción | `q1, λ, A / α -> q1` | Si A está en el tope, lo cambia por α sin leer entrada |
| una por terminal a | Lectura | `q1, a, a / λ -> q1` | Si el tope es a y la entrada sigue con a, lo lee y lo desapila |
| la última | Salida | `q1, λ, Z / Z -> q2` | Si sólo queda el fondo, pasa al estado final q2 |

**Criterio de aceptación**: estado final (q2), con toda la cadena leída. Z se conserva al salir, igual
que en JFLAP. Si la gramática ya usa la variable Z, el fondo pasa a ser otro símbolo (`$`).

En la pantalla, la tabla **Conversión** muestra cada transición con su **número y su color** (inicial,
producción, lectura o salida) y la producción de la que sale. El mismo número aparece en la etiqueta del
diagrama y en la tabla del recorrido.

Con el ejemplo de clase sale:

| # | Tipo | Producción | Transición |
|---|---|---|---|
| 1 | Inicial | — | `q0, λ, Z / SZ -> q1` |
| 2 | Producción | S → aSb | `q1, λ, S / aSb -> q1` |
| 3 | Producción | S → λ | `q1, λ, S / λ -> q1` |
| 4 | Lectura | — | `q1, a, a / λ -> q1` |
| 5 | Lectura | — | `q1, b, b / λ -> q1` |
| 6 | Salida | — | `q1, λ, Z / Z -> q2` |

### Simulación y comparación

En **Misma cadena en el autómata de pila** se escribe una cadena y se pulsa **Simular**. La cadena se
procesa con los dos modelos:

- **Analizador de la gramática.** Usa el algoritmo de Earley (1970), con el ajuste de Aycock y Horspool
  (2002) para las producciones λ. Funciona con cualquier gramática independiente del contexto, también
  las recursivas por la izquierda y las ambiguas, y **siempre decide**. Si la cadena se acepta, muestra la
  **derivación por la izquierda** y qué producción se usó en cada paso.
- **Simulador de pila de la Práctica 6.** Sigue todos los recorridos a la vez (transiciones λ incluidas).
  En el lienzo se avanza o retrocede **por transición** y se ven el estado, la entrada pendiente, el tope
  y el contenido de la pila. La pestaña *Configuraciones* muestra las alternativas exploradas.

El **Reporte por cadena** procesa una lista de cadenas con los dos modelos y da un veredicto por cadena:

| Veredicto | Cuándo |
|---|---|
| coinciden | los dos modelos dan el mismo resultado |
| inconcluso | algún modelo llegó a su límite de exploración sin aceptar |
| discrepancia | dos resultados concluyentes distintos: refuta la equivalencia |

Las coincidencias respaldan los casos probados; la equivalencia en general la justifica la construcción.
El reporte se descarga en Markdown con **Descargar reporte**.

Ejemplo con la gramática recursiva por la izquierda. El autómata puede expandir `S → S+T` sin fin con
transiciones λ, así que en algunas cadenas rechazadas la búsqueda llega al límite y el resultado es
*inconcluso*. JFLAP se comporta igual: su simulador también se detiene en esas cadenas. El analizador de
Earley, en cambio, las decide todas.

### Autómata de pila → gramática (puntaje adicional)

En la segunda pestaña se elige un autómata de pila de la sesión, como los de la Práctica 6 o los que se
definan allí. La gramática se obtiene con la **construcción de las triplas** (Hopcroft et al., 2007, sec.
6.3.2): la variable `[p,X,q]` genera exactamente las cadenas que llevan del estado p al q y, en el camino,
retiran X de la pila.

Antes se **normaliza** el autómata, sin cambiar su lenguaje, y la pantalla explica qué se hizo:

1. **Criterio de aceptación.** La construcción describe la aceptación por **pila vacía**. Si el autómata
   acepta por estado final:
   - se agrega un fondo nuevo `#` y un estado inicial `i0`, que pone Z encima (`λ, # / Z#`). Así la pila
     nunca se vacía por accidente;
   - desde cada estado final se pasa con λ a un estado `v`, que desapila todo.

   La pila queda vacía exactamente cuando el autómata original llegaba a un estado final después de leer
   toda la cadena. Si el autómata ya acepta por pila vacía, se deja igual.
2. **Cada transición retira un símbolo.** Las que no retiraban nada (`saca = λ`) se cambian por una por cada
   símbolo de la pila. Las que retiraban varios se dividen en pasos λ.

Luego cada transición `p, a, X / Y1…Yk -> q` aporta `[p,X,rk] → a[q,Y1,r1]…[r(k-1),Yk,rk]` para toda
elección de estados r1…rk. Con k = 0 aporta `[p,X,q] → a`. El símbolo inicial es S, con `S → [q0,Z0,r]`
para cada estado r. La tabla **Qué producciones aporta cada transición** lo muestra transición por
transición. Al final se quitan los símbolos inútiles: con el autómata del ejemplo de clase salen 98
producciones y quedan 10.

La gramática obtenida se puede llevar a la primera pestaña, para convertirla otra vez y comparar, y
también exportar a `.jff`. Como JFLAP sólo admite variables de una letra y toma **S** como símbolo
inicial, al exportar se renombran las triplas y se indica la correspondencia.

### Archivos y JFLAP

Las gramáticas se importan y exportan en `.jff` de JFLAP, y el autómata obtenido también se exporta en
`.jff`. JFLAP toma **S** como símbolo inicial, así que si la gramática empieza con otra variable, al
exportar se intercambian los nombres.

### Pruebas y comparación con JFLAP

Las pruebas están en `tests/test_gramatica.py` y corren en la integración continua con Python 3.11, 3.12 y
3.13:

- **Lectura**: gramáticas válidas e inválidas (más de una variable a la izquierda, sin flecha, corchete sin
  cerrar) y quitar símbolos inútiles.
- **Analizador**: cada gramática genera exactamente su lenguaje, comparado con una definición escrita
  aparte, en todas las cadenas hasta longitud 8 (4 si hay más de dos terminales). Esto cubre aceptación,
  rechazo y λ. Cada derivación sustituye siempre la variable de más a la izquierda y termina en la
  cadena. También se prueban recursión por la izquierda y ciclos de producciones unitarias.
- **Conversión**: la tabla del ejemplo de clase sale exactamente como arriba, y los tres modelos del
  ejemplo de clase aceptan λ, ab y aabb y rechazan abab y aabbab. La gramática y su autómata nunca dan
  resultados concluyentes distintos.
- **Reporte**: se prueban los tres veredictos. Por ejemplo, la gramática del ejemplo de clase y el
  autómata aⁿbⁿ de la Práctica 6 (que exige n ≥ 1) discrepan en λ.
- **Conversión inversa**: con los seis autómatas (los cinco de la Práctica 6 y el del ejemplo de clase),
  el autómata normalizado y la gramática obtenida aceptan exactamente las mismas cadenas que el original.
- **Comparación con JFLAP**, en todas las cadenas de los `.jflap.txt` (unas 1 400):
  - el analizador de Earley da lo mismo que el analizador de fuerza bruta de JFLAP;
  - el autómata de este programa y el que construye JFLAP dan lo mismo que el simulador de JFLAP cuando
    los dos resultados son concluyentes;
  - las gramáticas de la conversión inversa dan lo mismo en JFLAP que los autómatas de la Práctica 6.

**Cómo se obtuvieron los resultados de JFLAP.** `herramientas/jflap/ResultadosGramaticaJFLAP.java` carga
cada gramática con las clases de JFLAP 7.1 y, para cada cadena:

- la analiza con `BruteParser`, el mismo de *Input → Multiple Brute Force Parse*;
- la convierte con `CFGToPDALLConverter`, el mismo de *Convert → Convert CFG to PDA (LL)*, guarda el
  autómata en `*.ap-jflap.jff` y lo simula con `PDAStepByStateSimulator`.

Si JFLAP no termina en 10 segundos, o pide confirmación para seguir buscando, se anota `limite`. Para
volver a generar los resultados:

```powershell
python herramientas/casos_practica7.py C:\ruta\a\JFLAP7.1.jar
```

Para correr sólo las pruebas de esta práctica:

```powershell
pytest -q tests/test_gramatica.py
```

---

## Práctica 8: máquinas de Turing

Se agregó la sección **Máquinas de Turing**, en el grupo *Autómatas* del menú. Tiene dos pestañas:
**Máquina de Turing** (definir, dibujar y simular) y **Máquina universal**. Toda la lógica está en Python
puro, separada de la interfaz. El diagrama se dibuja en el lienzo de la Práctica 5, sin bibliotecas que
simulen o dibujen autómatas.

### Índice de evidencias

| Archivo | Qué contiene |
|---|---|
| `src/core/turing.py` | La máquina, la validación, la cinta infinita, la simulación y el reporte |
| `src/core/ejemplos_turing.py` | Las cinco máquinas de ejemplo |
| `src/core/universal.py` | La codificación binaria y la máquina universal |
| `src/formatos/turing_fmt.py` | Máquinas de una cinta en `.jff` de JFLAP |
| `src/ui/paginas/turing.py` | La pantalla |
| `automatas/practica8/*.jff` | Las máquinas de ejemplo, listas para abrir en JFLAP |
| `automatas/practica8/*.cadenas.txt` | Las cadenas de prueba de cada máquina |
| `automatas/practica8/*.jflap.txt` | El resultado, los pasos y la cinta final de cada cadena según JFLAP 7.1 |
| `herramientas/casos_practica8.py` | Exporta las máquinas y genera las cadenas |
| `herramientas/jflap/ResultadosTuringJFLAP.java` | Simula las máquinas con JFLAP |
| `tests/test_turing.py` | Las pruebas de esta práctica |

### Definición de la máquina

Se sigue la notación de Hopcroft, Motwani y Ullman (2007, cap. 8): M = (Q, Σ, Γ, δ, q0, B, F). En la
pantalla se llenan los estados, el alfabeto de entrada Σ, el alfabeto de cinta Γ, el blanco B, el estado
inicial y los estados de aceptación. Las transiciones van una por línea:

```
estado_actual, símbolo_cinta > estado_siguiente, símbolo_escribir, dirección
q0, a > q1, X, R
```

La dirección es **L** o **R**. Al pulsar **Aplicar definición** se revisa que:

- todos los símbolos de las transiciones estén en Γ;
- el blanco esté en Γ y **no** esté en Σ;
- Σ esté contenido en Γ (si falta algo, Σ y el blanco se agregan a Γ solos);
- **no haya dos transiciones para el mismo estado y el mismo símbolo**;
- el estado inicial y los de aceptación existan.

Si algo falla, dice en qué línea. Debajo aparece **δ como tabla**: una fila por estado y una columna por
símbolo de cinta, con celdas (siguiente, escribe, movimiento). → marca el estado inicial, * los de
aceptación, y — las celdas donde la máquina se detiene.

**Importar desde JFLAP.** Con **Importar .jff** se abren máquinas de una cinta de JFLAP:

- el blanco □ de JFLAP pasa a ser B;
- JFLAP no guarda Σ, así que se toman como Σ los símbolos que no son el blanco ni letras mayúsculas
  (la convención usual para los símbolos de trabajo, como X o Y). Se puede corregir y volver a aplicar;
- JFLAP admite el movimiento **S** (la cabeza no se mueve), pero aquí sólo hay L y R. Cada
  `q, a > p, b, S` se cambia por `q, a > t, b, R` y, desde un estado intermedio t, `t, x > p, x, L`
  para todo símbolo x: la cabeza vuelve a la misma celda sin cambiar nada. La pantalla avisa cuando lo
  hace.

**Exportar .jff** genera un archivo de una cinta que JFLAP abre directamente.

### Simulación gráfica

1. Escribir la cadena (`λ` o vacío para la cadena vacía) y el **límite de pasos**, y pulsar **Simular**.
2. Con ◀ y ▶ se retrocede o avanza **un paso**; el botón del centro la **ejecuta de corrido**, y ⏮ ⏭
   van al inicio y al final.

En cada paso se ve:

- el **diagrama**, con «leído → escrito, movimiento» en cada transición y resaltados el estado y la
  transición de ese paso;
- el **estado actual**, la **transición** y la **operación**: qué símbolo leyó, cuál escribió y hacia
  dónde movió la cabeza;
- la **cinta**, con ▼ sobre la cabeza y la posición de cada celda (la entrada empieza en 0). La cinta
  **crece hacia los dos lados**: cuando la cabeza llega a una celda que no existía, se agrega un blanco a
  la izquierda (posiciones negativas) o a la derecha, y el texto dice cuántas celdas creció;
- la **descripción instantánea** X₁⋯Xᵢ₋₁ q Xᵢ⋯Xₙ.

La pestaña **Descripciones instantáneas** muestra la sucesión completa del recorrido; al hacer clic en
una fila se va a ese paso. Cuando hay muchos blancos seguidos, en pantalla se resumen como `[n×B]`.

**Resultado.** La máquina se detiene cuando no hay transición para su estado y el símbolo leído.

| Resultado | Cuándo |
|---|---|
| acepta | se detiene en un estado de aceptación |
| rechaza | se detiene en un estado que no es de aceptación |
| inconcluso | llegó al límite de pasos sin detenerse; puede no detenerse nunca, así que **no** se cuenta como rechazo |

Por ejemplo, con `aabbcc` en la máquina aⁿbⁿcⁿ se acepta en 23 pasos; con `ab` en *Nunca se detiene* el
resultado es inconcluso al llegar al límite.

### Varias cadenas y reporte

En la pestaña **Varias cadenas** se escribe una cadena por línea y se pulsa **Procesar todas**. La tabla
muestra, para cada cadena, el resultado (acepta, rechaza o inconcluso), el número de pasos y el contenido
final de la cinta. **Descargar reporte** lo guarda en Markdown.

### Máquinas de ejemplo

| Máquina | Qué hace | Se detiene con toda entrada |
|---|---|---|
| aⁿbⁿcⁿ, n ≥ 0 | Reconoce el lenguaje: marca una a, una b y una c por vuelta | Sí: el lenguaje es recursivo |
| Palíndromos sobre {a, b} | Reconoce el lenguaje: compara y borra los extremos | Sí: el lenguaje es recursivo |
| Suma unaria 1ᵐ+1ⁿ → 1ᵐ⁺ⁿ | Calcula una función; al volver al inicio la cinta crece por la izquierda | Sí |
| Incremento binario n → n + 1 | Calcula una función; con 111 el acarreo crea una celda a la izquierda (1000) | Sí |
| Nunca se detiene | Avanza a la derecha para siempre; la cinta crece por la derecha | No: siempre es inconcluso |

### Máquina universal (puntaje adicional)

La pestaña **Máquina universal** simula cualquier máquina a partir de su **código**, una cadena de ceros
y unos. La codificación es la de Hopcroft et al. (2007, sec. 9.1.2), extendida para alfabetos y estados de
aceptación cualesquiera:

- los estados se numeran q1, q2, …, y q1 es el inicial;
- los símbolos de cinta se numeran X1, X2, …, y X1 es el blanco;
- las direcciones son D1 = L y D2 = R;
- la transición δ(qᵢ, Xⱼ) = (qₖ, Xₗ, Dₘ) se codifica `0ⁱ 1 0ʲ 1 0ᵏ 1 0ˡ 1 0ᵐ`, y las transiciones se
  separan con `11`;
- la cadena completa es `código de M 111 estados de aceptación 111 entrada`. Los estados de aceptación son
  `0ⁱ` separados por `1`, y la entrada son sus símbolos `0ʲ` separados por `1`.

Por ejemplo, la máquina con la única transición `q0, a > q1, B, R` y el estado de aceptación q1, con la
entrada `aa`, se codifica (q0 = q1, a = X2, q1 = q2, B = X1, R = D2):

```
010010010100 111 00 111 00100
```

La universal recibe **sólo esa cadena** y trabaja como la máquina de tres cintas del libro:

1. **Cinta 1**: el código de M, que no cambia.
2. **Cinta 2**: la cinta de M codificada, un bloque `0ʲ` por celda.
3. **Cinta 3**: el estado actual de M, como `0ⁱ`.

En cada paso busca en la cinta 1 la transición que empieza con `0ⁱ 1 0ʲ 1` (el estado de la cinta 3 y
el símbolo bajo la cabeza de la cinta 2). Después escribe `0ˡ` en la cinta 2, mueve la cabeza según
`0ᵐ` y cambia la cinta 3 por `0ᵏ`. Si no encuentra la transición, M se detiene, y la universal acepta si
`0ⁱ` está en la lista de aceptación. Usa el mismo límite de pasos, así que también puede dar
*inconcluso*.

La universal está programada como un procedimiento que hace exactamente esos pasos sobre las tres cintas
de ceros y unos; no es la tabla de transiciones de una máquina de Turing concreta.

**Cómo se usa:**

1. Elegir la máquina en la primera pestaña.
2. En **Máquina universal**, escribir la cadena y pulsar **Codificar**. Aparecen la numeración de estados
   y símbolos, el código de cada transición y la cadena completa.
3. **Ejecutar la universal**. La tabla muestra, paso a paso, la cinta 3, la cinta 2 con ▼ en la cabeza, y
   la transición encontrada en la cinta 1 con su posición.
4. Al final se compara con la simulación directa de la máquina: mismo resultado, mismo número de pasos y
   la cinta 2 decodificada igual a la cinta final.

El código se puede editar o pegar a mano. Si no tiene las tres partes, tiene símbolos distintos de 0 y 1,
o hay dos transiciones para el mismo estado y símbolo, se indica el error. Por ejemplo, la máquina aⁿbⁿcⁿ
con `abc` se acepta en 8 pasos tanto en la universal como en la simulación directa.

### Pruebas y comparación con JFLAP

Las pruebas están en `tests/test_turing.py` y corren en la integración continua con Python 3.11, 3.12 y 3.13:

- **Validación**: formato de las transiciones, blanco en Σ, símbolos fuera de Γ, dos transiciones para
  el mismo estado y símbolo, estado inicial o de aceptación inexistentes, y la tabla δ.
- **Cinta**: crece por la izquierda (incremento binario de 111) y por la derecha (la máquina que no se
  detiene); la cadena vacía empieza sobre un blanco.
- **Descripciones instantáneas**: la sucesión completa de `abc` en aⁿbⁿcⁿ.
- **Resultados**:
  - aⁿbⁿcⁿ y palíndromos aceptan exactamente su lenguaje (todas las cadenas hasta longitud 7 y 9) y nunca
    quedan inconclusas;
  - la suma y el incremento calculan bien su función;
  - la máquina que no se detiene es **inconclusa** con distintos límites, nunca rechazo.
- **Reporte** de varias cadenas.
- **Archivos**: exportar e importar `.jff` da la misma máquina, y el movimiento S se convierte bien.
- **Máquina universal**: con sólo el código da el mismo resultado, el mismo número de pasos y la misma
  cinta final que la simulación directa, en las cinco máquinas. También se prueban códigos inválidos y el
  resultado inconcluso.
- **Comparación con JFLAP**: en las 1 609 cadenas de los `.jflap.txt`, el programa da **el mismo
  resultado, el mismo número de pasos y la misma cinta final** que JFLAP.

**Cómo se obtuvieron los resultados de JFLAP.** `herramientas/jflap/ResultadosTuringJFLAP.java` carga cada
`.jff` con las clases de JFLAP 7.1 y avanza la máquina con `TMSimulator`, la de *Input → Step*, una
configuración a la vez. Se detiene cuando no hay transición o al llegar a 1000 pasos, y guarda el
resultado, los pasos y la cinta. Para volver a generarlos:

```powershell
python herramientas/casos_practica8.py C:\ruta\a\JFLAP7.1.jar
```

Para correr sólo las pruebas de esta práctica:

```powershell
pytest -q tests/test_turing.py
```

---

## Práctica 9: máquina de Turing universal

Se agregó la sección **Máquina universal**, en el grupo *Autómatas* del menú. Amplía el simulador de la
Práctica 8 a **varias cintas** y ejecuta en él una **máquina de Turing universal (MTU)** de cuatro cintas: una
máquina de Turing con una tabla de transiciones fija, que recibe la descripción de otra máquina M y su entrada
w, y se comporta como M sobre w. La lógica está separada de la interfaz y el diagrama de M se dibuja en el
lienzo de la Práctica 5.

### Índice de evidencias

| Archivo | Qué contiene |
|---|---|
| `src/core/multicinta.py` | Máquinas de Turing de varias cintas y su simulador |
| `src/core/mtu.py` | La MTU de cuatro cintas, construida estado por estado |
| `src/core/universal.py` | La codificación ⟨M, w⟩ y la decodificación con la posición de los errores |
| `src/core/ejemplos_mtu.py` | Las tres máquinas y sus 18 casos |
| `src/formatos/multicinta_fmt.py` | Máquinas de varias cintas en `.jff` de JFLAP |
| `src/ui/paginas/mtu.py` | La pantalla |
| `automatas/practica9/mtu.jff` | La MTU, lista para abrir en JFLAP |
| `automatas/practica9/palindromos.jff`, `0-1.jff`, `suma-binaria.jff` | Las tres máquinas |
| `automatas/practica9/codificaciones.txt` | Las 18 codificaciones ⟨M, w⟩ con su resultado esperado |
| `automatas/practica9/*.jflap.txt` | Los resultados en JFLAP 7.1: de la MTU y de cada máquina sola |
| `herramientas/casos_practica9.py` | Exporta todo lo anterior |
| `herramientas/jflap/ResultadosMTUJFLAP.java` | Ejecuta la MTU en JFLAP sobre las 18 codificaciones |
| `tests/test_mtu.py` | Las pruebas de esta práctica |

### Esquema de codificación

Es la codificación binaria de Hopcroft, Motwani y Ullman (2007, sec. 9.1.2), con dos agregados: los estados
de aceptación y alfabetos de cualquier tamaño. Es la misma de la máquina universal de la Práctica 8.

| Elemento | Cómo se representa |
|---|---|
| Estado qᵢ | `0ⁱ`; q1 es el estado inicial y los demás se numeran en el orden de la máquina |
| Símbolo de cinta Xⱼ | `0ʲ`; X1 es el blanco y los demás siguen el orden de Γ |
| Movimiento | `0` es L (D1) y `00` es R (D2) |
| Transición δ(qᵢ, Xⱼ) = (qₖ, Xₗ, Dₘ) | `0ⁱ 1 0ʲ 1 0ᵏ 1 0ˡ 1 0ᵐ` |
| Separación entre transiciones | `11` |
| Separación de las partes | `111` |
| Estados de aceptación | `0ⁱ` separados por `1` |
| Entrada w | cada símbolo `0ʲ`, separados por `1`; vacía si w = λ |

La cadena completa es `transiciones 111 estados de aceptación 111 entrada`. Como cada bloque tiene al
menos un cero, `11` sólo aparece entre transiciones y `111` sólo entre las partes, así que la cadena se lee
sin ambigüedad. Por ejemplo, la máquina con la transición `q0, a > q1, B, R`, el estado de aceptación q1 y la
entrada `aa` es:

```
010010010100 111 00 111 00100
```

### Decodificación

En **Entrada ⟨M, w⟩** se escribe la cadena completa, sin importar los espacios, o se elige uno de los 18
casos. También se puede codificar cualquier máquina de la sección *Máquinas de Turing* con una entrada. Al
pulsar **Decodificar y ejecutar**, el programa reconstruye M y muestra:

- su tabla δ (una fila por estado y una columna por símbolo);
- la correspondencia de los códigos con los nombres (q1, q2, … y X1 = B, X2 = a, X3 = b, …);
- la entrada w;
- el diagrama de M en el lienzo.

Si la codificación está mal formada, se rechaza con un mensaje que dice **en qué posición está el error**, y
el trozo del código se muestra con `^` debajo de esa posición. Se detectan:

- símbolos que no son 0 ni 1;
- más o menos de tres partes separadas por `111`;
- transiciones que no tienen cinco bloques;
- movimientos distintos de `0` y `00`;
- dos transiciones para el mismo estado y símbolo (la máquina no sería determinista);
- unos de más en la lista de aceptación o en la entrada.

### La MTU

Es una máquina de Turing de **cuatro cintas** con **92 estados y 3 428 transiciones**. Cada transición
lee un símbolo en cada cinta, escribe uno en cada cinta y mueve cada cabeza a la izquierda (L), a la derecha
(R) o la deja en su lugar (S). Su tabla es fija: no cambia con la máquina que simula.

| Cinta | Contenido |
|---|---|
| 1. Código | ⟨M, w⟩; sólo se lee |
| 2. Cinta de M | Cada celda de M es un bloque `\|` seguido de exactamente K celdas: j marcas `x` y K − j puntos `.` representan Xⱼ |
| 3. Regla | K ceros: el ancho de los bloques |
| 4. Estado de M | `0ⁱ` para qᵢ |

Todos los bloques de la cinta 2 miden lo mismo, así que escribir un símbolo más largo o más corto nunca
obliga a desplazar el resto de la cinta. K es la racha de ceros más larga del código, así que alcanza para
cualquier símbolo de M.

**Cómo trabaja:**

1. **Preparación**:
   - mide K recorriendo la cinta 1 y lo deja en la cinta 3;
   - copia la entrada w a la cinta 2 en bloques (si w = λ, un bloque de blanco);
   - escribe q1 en la cinta 4.
2. **Localizar la transición.** Recorre las transiciones de la cinta 1 desde el principio. En cada una
   compara `0ⁱ` con la cinta 4 y `0ʲ` con las marcas `x` del bloque bajo la cabeza de la cinta 2. Si alguna
   no coincide, salta hasta el siguiente `11`.
3. **Aplicarla.** Si coinciden:
   - copia `0ᵏ` a la cinta 4;
   - escribe `0ˡ` en el bloque (marcas y puntos);
   - mueve la cabeza de la cinta 2 un bloque según `0ᵐ`, creando un bloque de blanco si llega a una celda
     nueva por cualquiera de los dos lados;
   - regresa al principio de la cinta 1 para el siguiente paso de M.
4. **Detenerse.** Si llega a `111` sin encontrar transición, M se detuvo. La MTU busca el estado de la
   cinta 4 en la lista de aceptación y termina en `acepta` (estado final) o en `rechaza`.

Así, la MTU acepta si M acepta, rechaza si M rechaza y no se detiene si M no se detiene; con el límite de
pasos, eso último aparece como *inconcluso*. Cada estado de la MTU tiene una explicación de lo que hace, y la
pantalla la muestra en cada paso.

**Exportar e importar.** **Exportar MTU .jff** guarda la MTU para abrirla en JFLAP (es `automatas/practica9/mtu.jff`).
**Importar MTU .jff** carga otra MTU de varias cintas hecha con estados y transiciones; la entrada ⟨M, w⟩
se pone en la cinta 1. Las máquinas armadas con bloques de JFLAP (sub-máquinas dentro de un estado) o con el
comodín `~` no se admiten, y el programa lo dice.

### Simulación

En **La MTU sobre ⟨M, w⟩** se ve el resultado y el recorrido paso a paso:

- ◀ ▶ avanzan o retroceden **un paso de la MTU**, y « » saltan al paso anterior o siguiente **de M** (cada
  vez que la MTU termina de aplicar una transición de M). También se puede ir a un paso cualquiera;
- en cada paso se ve el **estado de la MTU**, qué está haciendo, la transición, y el **contenido de las
  cuatro cintas con la posición de cada cabeza**;
- debajo, la lectura de las cintas 2 y 4: en qué estado está M y cómo va su cinta.

El límite de pasos es configurable (2 000 000 por omisión) y conserva el resultado inconcluso.

Al final, **Comparación con la simulación directa** ejecuta M sobre w con el simulador de la Práctica 8 y
compara: el resultado y la cinta final de M (traducida desde la cinta 2 de la MTU) deben coincidir.

Como la MTU da miles de pasos, el simulador de varias cintas no guarda una foto de las cintas en cada paso:
guarda las transiciones aplicadas y una foto cada 512 pasos, y reconstruye cualquier paso desde la foto
anterior.

### Las tres máquinas y los 18 casos

Las tres máquinas se detienen con toda entrada, así que cada caso tiene un resultado concluyente.

| Máquina | Tipo | Estados | Qué hace |
|---|---|---|---|
| Palíndromos sobre {a, b} | Reconoce un formato | 7 | Borra el primer símbolo, comprueba que el último sea igual y lo borra |
| 0*1* | Reconoce un lenguaje regular | 3 | Ceros en q0, unos en q1; un 0 después de un 1 la detiene sin aceptar |
| Suma binaria x+y | Operación aritmética | 12 | Revisa el formato; mientras y ≠ 0 le resta 1 a y y le suma 1 a x; deja x + y en la cinta |

En la suma, las entradas que no se aceptan son las mal formadas. Los resultados de la MTU son los mismos en
el programa y en JFLAP (pasos incluidos):

| Máquina | Entrada | Esperado | MTU | Pasos de la MTU | M directa |
|---|---|---|---|---|---|
| Palíndromos | abba | acepta | acepta | 8 684 | acepta |
| Palíndromos | aba | acepta | acepta | 6 292 | acepta |
| Palíndromos | b | acepta | acepta | 3 588 | acepta |
| Palíndromos | ab | rechaza | rechaza | 2 951 | rechaza |
| Palíndromos | abb | rechaza | rechaza | 3 232 | rechaza |
| Palíndromos | baa | rechaza | rechaza | 3 884 | rechaza |
| 0*1* | 0011 | acepta | acepta | 1 361 | acepta |
| 0*1* | 000 | acepta | acepta | 1 030 | acepta |
| 0*1* | λ | acepta | acepta | 784 | acepta |
| 0*1* | 10 | rechaza | rechaza | 794 | rechaza |
| 0*1* | 0101 | rechaza | rechaza | 911 | rechaza |
| 0*1* | 110 | rechaza | rechaza | 999 | rechaza |
| Suma binaria | 1+1 | acepta (10) | acepta | 28 971 | acepta, cinta 10 |
| Suma binaria | 10+11 | acepta (101) | acepta | 55 561 | acepta, cinta 101 |
| Suma binaria | 0+0 | acepta (0) | acepta | 18 494 | acepta, cinta 0 |
| Suma binaria | 11+ | rechaza | rechaza | 6 510 | rechaza |
| Suma binaria | +10 | rechaza | rechaza | 5 805 | rechaza |
| Suma binaria | 1+0+1 | rechaza | rechaza | 6 716 | rechaza |

Las 18 cadenas ⟨M, w⟩ completas están en `automatas/practica9/codificaciones.txt`, y en la pantalla se
cargan desde **Cargar uno de los 18 casos**.

### Documentación de cada máquina

Para cada máquina: (a) su descripción y tabla de transiciones, (b) su codificación ⟨M⟩ y (c) sus seis
entradas con ⟨M, w⟩ y el resultado esperado. Los códigos se pueden copiar y pegar en la pantalla
*Máquina universal*; los espacios no cuentan.

#### 1. Palíndromos sobre {a, b} (`automatas/practica9/palindromos.jff`)

**(a) Descripción.** Borra el primer símbolo, va al final y comprueba que el último sea igual; lo borra y regresa. Se detiene con toda entrada.

- Q = {q0, q1, q2, q3, q4, q5, qf}, estado inicial q0, F = {qf}
- Σ = {a, b}, Γ = {a, b, B}, blanco B

| δ | a | b | B |
|---|---|---|---|
| →q0 | (q1, B, R) | (q3, B, R) | (qf, B, R) |
| q1 | (q1, a, R) | (q1, b, R) | (q2, B, L) |
| q2 | (q5, B, L) | — | (qf, B, R) |
| q3 | (q3, a, R) | (q3, b, R) | (q4, B, L) |
| q4 | — | (q5, B, L) | (qf, B, R) |
| q5 | (q5, a, L) | (q5, b, L) | (q0, B, R) |
| \*qf | — | — | — |

Numeración del código (código = nombre en la máquina): q1 = q0, q2 = q1, q3 = q2, q4 = q3, q5 = q4, q6 = q5, q7 = qf, X1 = B, X2 = a, X3 = b, D1 = L, D2 = R.

**(b) Codificación ⟨M⟩** (transiciones, `111` y estados de aceptación):

```
0100100101001101000100001010011010100000001010011001001001001001100100010010001001100101000101011000100100000010101100010100000001010011000010010000100100110000100010000100010011000010100000101011000001000100000010101100000101000000010100110000001001000000100101100000010001000000100010110000001010101001110000000
```

**(c) Las seis entradas:**

| w | ⟨M, w⟩ | Esperado | Cinta final |
|---|---|---|---|
| abba | ⟨M⟩`1110010001000100` | acepta | λ |
| aba | ⟨M⟩`111001000100` | acepta | λ |
| b | ⟨M⟩`111000` | acepta | λ |
| ab | ⟨M⟩`111001000` | rechaza | b |
| abb | ⟨M⟩`1110010001000` | rechaza | bb |
| baa | ⟨M⟩`111000100100` | rechaza | aa |

#### 2. 0\*1\* (`automatas/practica9/0-1.jff`)

**(a) Descripción.** Lee ceros en q0 y unos en q1; si después de un 1 aparece un 0 se detiene en q1 sin aceptar. Acepta al llegar al blanco.

- Q = {q0, q1, q2}, estado inicial q0, F = {q2}
- Σ = {0, 1}, Γ = {0, 1, B}, blanco B

| δ | 0 | 1 | B |
|---|---|---|---|
| →q0 | (q0, 0, R) | (q1, 1, R) | (q2, B, R) |
| q1 | — | (q1, 1, R) | (q2, B, R) |
| \*q2 | — | — | — |

Numeración del código (código = nombre en la máquina): q1 = q0, q2 = q1, q3 = q2, X1 = B, X2 = 0, X3 = 1, D1 = L, D2 = R.

**(b) Codificación ⟨M⟩** (transiciones, `111` y estados de aceptación):

```
0100101001001101000100100010011010100010100110010001001000100110010100010100111000
```

**(c) Las seis entradas:**

| w | ⟨M, w⟩ | Esperado | Cinta final |
|---|---|---|---|
| 0011 | ⟨M⟩`1110010010001000` | acepta | 0011 |
| 000 | ⟨M⟩`11100100100` | acepta | 000 |
| λ | ⟨M⟩`111` | acepta | λ |
| 10 | ⟨M⟩`111000100` | rechaza | 10 |
| 0101 | ⟨M⟩`1110010001001000` | rechaza | 0101 |
| 110 | ⟨M⟩`1110001000100` | rechaza | 110 |

#### 3. Suma binaria x+y (`automatas/practica9/suma-binaria.jff`)

**(a) Descripción.** Primero revisa el formato x+y con x, y ∈ {0,1}⁺ (estados v). Después, mientras y no sea 0, le resta 1 (d0) y le suma 1 a x (i0, i1). Cuando y es 0 borra +y y deja x + y en la cinta.

- Q = {v0, v1, v2, v3, d0, i0, i1, g0, e0, e1, e2, f}, estado inicial v0, F = {f}
- Σ = {0, 1, +}, Γ = {0, 1, +, B}, blanco B

| δ | 0 | 1 | + | B |
|---|---|---|---|---|
| →v0 | (v1, 0, R) | (v1, 1, R) | — | — |
| v1 | (v1, 0, R) | (v1, 1, R) | (v2, +, R) | — |
| v2 | (v3, 0, R) | (v3, 1, R) | — | — |
| v3 | (v3, 0, R) | (v3, 1, R) | — | (d0, B, L) |
| d0 | (d0, 1, L) | (i0, 0, L) | (e0, B, R) | — |
| i0 | (i0, 0, L) | (i0, 1, L) | (i1, +, L) | — |
| i1 | (g0, 1, R) | (i1, 0, L) | — | (g0, 1, R) |
| g0 | (g0, 0, R) | (g0, 1, R) | (g0, +, R) | (d0, B, L) |
| e0 | (e0, B, R) | (e0, B, R) | — | (e1, B, L) |
| e1 | (e2, 0, L) | (e2, 1, L) | — | (e1, B, L) |
| e2 | (e2, 0, L) | (e2, 1, L) | — | (f, B, R) |
| \*f | — | — | — | — |

Numeración del código (código = nombre en la máquina): q1 = v0, q2 = v1, q3 = v2, q4 = v3, q5 = d0, q6 = i0, q7 = i1, q8 = g0, q9 = e0, q10 = e1, q11 = e2, q12 = f, X1 = B, X2 = 0, X3 = 1, X4 = +, D1 = L, D2 = R.

**(b) Codificación ⟨M⟩** (transiciones, `111` y estados de aceptación):

```
01001001001001101000100100010011001001001001001100100010010001001100100001000100001001100010010000100100110001000100001000100110000100100001001001100001000100001000100110000101000001010110000010010000010001011000001000100000010010110000010000100000000010100110000001001000000100101100000010001000000100010110000001000010000000100001011000000010001000000010010110000000100100000000100010011000000010100000000100010011000000001001000000001001001100000000100010000000010001001100000000100001000000001000010011000000001010000010101100000000010010000000001010011000000000100010000000001010011000000000101000000000010101100000000001010000000000101011000000000010010000000000010010110000000000100010000000000010001011000000000001001000000000001001011000000000001000100000000000100010110000000000010100000000000010100111000000000000
```

**(c) Las seis entradas:**

| w | ⟨M, w⟩ | Esperado | Cinta final |
|---|---|---|---|
| 1+1 | ⟨M⟩`111000100001000` | acepta | 10 |
| 10+11 | ⟨M⟩`1110001001000010001000` | acepta | 101 |
| 0+0 | ⟨M⟩`1110010000100` | acepta | 0 |
| 11+ | ⟨M⟩`111000100010000` | rechaza | 11+ |
| +10 | ⟨M⟩`11100001000100` | rechaza | +10 |
| 1+0+1 | ⟨M⟩`11100010000100100001000` | rechaza | 1+0+1 |

### Pruebas

Las pruebas están en `tests/test_mtu.py` y corren en la integración continua con Python 3.11, 3.12 y 3.13:

- **Simulador de varias cintas**: movimientos L, R y S; cintas que crecen; y que cualquier paso
  reconstruido desde las fotos es igual al de la simulación paso a paso.
- **Los 18 casos**, en cada uno:
  - la decodificación de ⟨M, w⟩ reconstruye la máquina original (las mismas transiciones, el mismo estado
    inicial y los mismos estados de aceptación) y la entrada;
  - el resultado de la MTU, el de la simulación directa y el esperado coinciden;
  - la cinta 2 de la MTU, traducida, es la cinta final de M (en la suma, el resultado esperado).
- **La MTU con otras máquinas**: con las máquinas de la Práctica 8 da lo mismo que la simulación directa, y
  con la que nunca se detiene el resultado es inconcluso.
- **Comparación con JFLAP**: la MTU da en el programa el mismo resultado y el mismo número de pasos que en
  JFLAP en los 18 casos, y las tres máquinas, corridas solas, dan lo mismo que en JFLAP.
- **Codificaciones mal formadas**: cada tipo de error se rechaza con la posición correcta.
- El `.jff` de la MTU guardado en el repositorio es exactamente la MTU del programa.

**Cómo se obtuvieron los resultados de JFLAP.** `herramientas/jflap/ResultadosMTUJFLAP.java` abre
`mtu.jff` con las clases de JFLAP 7.1. Pone cada ⟨M, w⟩ en la cinta 1, deja las otras tres vacías y avanza
con `TMSimulator` hasta que la máquina se detiene. Para volver a generarlos:

```powershell
python herramientas/casos_practica9.py C:\ruta\a\JFLAP7.1.jar
```

Para correr sólo las pruebas de esta práctica:

```powershell
pytest -q tests/test_mtu.py
```

---

## Práctica 10: detención de máquinas de Turing, modelado de problemas y compiladores

Herramienta: AUTECH (Android), simulador de máquinas de Turing. Los documentos de esta práctica están en [practica10/](practica10/), con su propia portada en [practica10/README.md](practica10/README.md).

### Índice

1. [Introducción](practica10/docs/01_introduccion.md)
2. [Ejercicio 1. Detención de máquinas de Turing en problemas decidibles](practica10/docs/02_ejercicio1.md)
   - [Problema A: {aⁿbⁿ | n ≥ 0}](practica10/docs/02_ejercicio1.md)
   - [Problema B: binarios múltiplos de 3](practica10/docs/02_ejercicio1.md)
   - [Reconocer frente a decidir](practica10/docs/02_ejercicio1.md)
3. [Ejercicio 2. Modelado de problemas computacionales](practica10/docs/03_ejercicio2.md)
   - [Problema de los jarrones](practica10/docs/03_ejercicio2.md)
   - [Problema de la mochila](practica10/docs/03_ejercicio2.md)
4. [Ejercicio 3. Teoría de la Computación y compiladores](practica10/docs/04_ejercicio3.md)
5. [Conclusiones](practica10/docs/05_conclusiones.md)
6. [Referencias](practica10/docs/06_referencias.md)

### Índice de evidencias

| Evidencia | Archivo |
|---|---|
| Diagrama de M1 (aⁿbⁿ) | [img/M1_anbn.png](practica10/img/M1_anbn.png) |
| Diagrama de M1v (reconocedor que cicla) | [img/M1v_reconocedor.png](practica10/img/M1v_reconocedor.png) |
| Diagrama de M2 (múltiplos de 3) | [img/M2_mult3.png](practica10/img/M2_mult3.png) |
| Diagrama de M2v (reconocedor que cicla) | [img/M2v_reconocedor.png](practica10/img/M2v_reconocedor.png) |
| AUTECH: M1 (Definición, Grafo, acepta aabb, rechaza abab) | [M1_definicion](practica10/capturas/M1_definicion.jpg), [M1_grafo](practica10/capturas/M1_grafo.jpg), [M1_acepta_simulacion](practica10/capturas/M1_acepta_simulacion.jpg), [M1_rechaza_simulacion](practica10/capturas/M1_rechaza_simulacion.jpg) |
| AUTECH: M2 (Definición, Grafo, acepta 1111, rechaza 1010) | [M2_definicion](practica10/capturas/M2_definicion.jpg), [M2_grafo](practica10/capturas/M2_grafo.jpg), [M2_acepta_simulacion](practica10/capturas/M2_acepta_simulacion.jpg), [M2_rechaza_simulacion](practica10/capturas/M2_rechaza_simulacion.jpg) |
| AUTECH: M1v (Definición, Grafo, no se detiene con b) | [M1v_definicion](practica10/capturas/M1v_definicion.jpg), [M1v_grafo](practica10/capturas/M1v_grafo.jpg), [M1v_cicla](practica10/capturas/M1v_cicla.jpg) |
| AUTECH: M2v (Definición, Grafo, acepta 110, no se detiene con residuo 1) | [M2v_definicion](practica10/capturas/M2v_definicion.jpg), [M2v_grafo](practica10/capturas/M2v_grafo.jpg), [M2v_acepta_simulacion](practica10/capturas/M2v_acepta_simulacion.jpg), [M2v_cicla](practica10/capturas/M2v_cicla.jpg) |
| Jarrones: árbol de búsqueda | [img/jarrones_grafica.png](practica10/img/jarrones_grafica.png) |
| Mochila: árbol de decisiones | [img/mochila_arbol.png](practica10/img/mochila_arbol.png) |
| Identificadores: diagrama y AUTECH | [img/ID_identificadores.png](practica10/img/ID_identificadores.png), [ID_grafo](practica10/capturas/ID_grafo.jpg), [ID_acepta_simulacion](practica10/capturas/ID_acepta_simulacion.jpg), [ID_rechaza_simulacion](practica10/capturas/ID_rechaza_simulacion.jpg) |
| Archivos de JFLAP del Ejercicio 3 (AFD y MT de identificadores, gramática de expresiones) | [jflap/](practica10/jflap/) |
| Árbol de derivación de id + id * id | [img/arbol_expresion.png](practica10/img/arbol_expresion.png) |

Las tablas de transiciones están en Markdown dentro de cada ejercicio, así que todas las máquinas se pueden reconstruir sin la aplicación. En las tablas, **B** es el blanco, **R** mueve a la derecha y **L** a la izquierda. En AUTECH el blanco se escribe `_`, por eso en las capturas aparece `_→_,R`.

---

## Asistente de IA y sección de práctica

### Asistente

Se abre con el botón **Asistente IA**. Cada sección le pasa al asistente lo que hay en la pantalla (el
autómata abierto, el paso del algoritmo, la cadena que se simuló, etc.), así que se le puede preguntar
cosas como «¿por qué se rechazó esta cadena?» o «explícame este paso». Además hay botones
**Explicar este paso** en los algoritmos y **¿Por qué?** en la simulación y en los validadores.

El asistente **explica, pero no resuelve ejercicios**: no da el autómata completo ni la expresión final
de un ejercicio; da pistas y preguntas que ayuden a pensarlo. Esa regla está en sus instrucciones. Como
todo modelo de lenguaje, se puede equivocar, por eso los resultados del programa (simulación,
equivalencia, evaluación) siempre los calculan los algoritmos y no la IA.

Para que no tenga ningún costo, usa el modelo abierto **gpt-oss-120b** (publicado por OpenAI) a través de
**Groq**, que tiene un plan gratuito sin tarjeta. Groq funciona igual que la API de OpenAI, así que el
programa se conecta con la librería `openai` cambiando la dirección. La clave se lee del servidor y nunca
llega al navegador. Se configura con variables de entorno:

| Variable | Para qué | Valor por omisión |
|---|---|---|
| `IA_API_KEY` | Clave de la API (de Groq) | (ninguno: sin ella la IA queda apagada) |
| `IA_URL` | Dirección de la API | `https://api.groq.com/openai/v1` |
| `IA_MODELO` | Modelo que se usa | `openai/gpt-oss-120b` |
| `IA_LIMITE_SESION` | Consultas por sesión del navegador | `40` |

El plan gratuito tiene límites por minuto y por día (se ven en la consola de Groq, en *Settings → Limits*).
Si se pasan, el asistente avisa que hay que esperar; no cobra nada. El límite por sesión existe para que,
si la página queda pública, una sola persona no se gaste toda la cuota del día.

Como la conexión es la estándar de OpenAI, se puede cambiar de servicio sin tocar el código. Por ejemplo,
Gemini de Google también tiene plan gratuito: se crea una clave en https://aistudio.google.com y se pone
`IA_URL=https://generativelanguage.googleapis.com/v1beta/openai/` y en `IA_MODELO` un modelo Flash de los
que la página de Google marque como gratuitos.

### Práctica

- **Ejercicios.** Hay 13 ejercicios propios (construir un AFD, un AFND o un AFND-λ, o escribir una
  expresión regular). La respuesta la califica **el sistema, no la IA**: se compara con una respuesta de
  referencia oculta usando la prueba de equivalencia de AFD mínimos. Si está mal, se muestra una cadena
  concreta en la que falla. Para los autómatas, se dibujan en el Editor y se eligen en Práctica.
- **Pistas.** Si la respuesta está mal se puede pedir una pista a la IA. A la IA se le manda el
  enunciado, el intento y la cadena que falla, pero nunca la respuesta de referencia.
- **Ejercicios nuevos con IA.** La IA propone un enunciado y una expresión de referencia. Antes de
  usarlo, el sistema revisa que la expresión esté bien escrita, use sólo el alfabeto y no describa el
  lenguaje vacío. Se avisa que el enunciado lo escribió la IA y podría no coincidir del todo.
- **Preguntas rápidas.** Se muestra un autómata y una cadena y hay que decir si la acepta.

---

## Despliegue en Render

El repositorio ya tiene todo lo necesario: `render.yaml` y el Dockerfile de `entorno/`. La aplicación
lee el puerto de la variable `PORT` que pone Render.

1. Entrar a https://render.com con la cuenta de GitHub.
2. **New → Blueprint** y elegir este repositorio. Render lee `render.yaml` y crea el servicio web.
3. Cuando lo pida, escribir el valor de `IA_API_KEY`, la clave gratuita de Groq (también se puede
   cambiar después en *Environment*).
4. Esperar a que termine el build y abrir la dirección `https://….onrender.com` que da Render.

Cosas a tener en cuenta:

- En el plan gratuito el servicio se apaga si nadie lo usa un rato y la primera visita tarda en cargar.
- Los autómatas de cada persona viven en su sesión del navegador; si se recarga la página se pierden,
  así que conviene usar *Archivos → Guardar proyecto*.
- La IA no cuesta nada, pero la cuota gratuita de Groq se comparte entre todos los que usen la página.
  Si mucha gente la usa a la vez, el asistente puede pedir que se espere un minuto.

---

## Entorno: Docker y tres versiones de Python

Hay un solo `entorno/Dockerfile` que recibe la versión de Python como argumento (`ARG PYTHON_VERSION`) y
crea un entorno virtual en `/opt/venv`, fuera de `/app`, porque el volumen de Compose reemplaza `/app`.
`entorno/compose.yml` define tres servicios:

| Servicio | Imagen | Por qué |
|---|---|---|
| py311 | python:3.11-slim | La versión más antigua que sigue con soporte y que acepta Flet 0.86.5 (pide Python ≥ 3.10) |
| py312 | python:3.12-slim | La versión del curso; es la que sirve la interfaz en el puerto 8550 |
| py313 | python:3.13-slim | Una versión reciente, para ver que nada dependa de algo que haya cambiado |

```bash
docker compose run --rm py311 pytest -q
docker compose run --rm py312 pytest -q
docker compose run --rm py313 pytest -q
```

Dos cosas que pasaron y vale la pena anotar:

- **FastAPI fijada en 0.144.0.** Con la última versión de FastAPI el servidor web de `flet-web 0.86.5` no
  arrancaba, porque FastAPI quitó el argumento `openapi_prefix` desde la 0.145.0. Por eso
  `requirements.txt` tiene todas las versiones fijas.
- **Una diferencia entre versiones de Python.** Una secuencia de escape inválida en el código pasaba sin
  aviso en 3.11, pero en 3.12 y 3.13 salía un `SyntaxWarning`. Se corrigió y ahora una prueba compila
  todo el código tratando esos avisos como error.

También hay integración continua con GitHub Actions (`.github/workflows/pruebas.yml`), que corre las
pruebas con las tres versiones en cada push y Pull Request.

Cada práctica se trabajó en su propia rama (`practica1` a `practica10`) y entró a `main` por Pull
Request. Desde la Práctica 3, cada entrega se marca con su etiqueta (`practica3` a `practica10`). Como
las ramas se llaman igual que las etiquetas, para subir una etiqueta hay que usar el nombre completo:
`git push origin refs/tags/practica10`.

---

## Pruebas

Se usan pruebas con pytest (más de 900). Algunas de las más importantes:

- Cadenas y lenguajes: cadena vacía, alfabeto de un símbolo, Σ* contra Σ⁺ en longitud 0 y el límite de
  200 000 cadenas.
- Archivos: guardar y volver a abrir cada ejemplo en los tres formatos da el mismo autómata y el mismo
  archivo.
- Conversiones: el autómata original, el AFN sin λ, el AFD y el AFD mínimo aceptan **exactamente las
  mismas cadenas** (todas las de longitud hasta 8, o menos si el alfabeto es grande), y además se revisa
  con la prueba de equivalencia exacta.
- Expresiones: cada expresión obtenida se revisa con derivadas de Brzozowski y con `re.fullmatch`.
- Práctica: cada respuesta de referencia se compara con una definición independiente del lenguaje.
- Visualización: posiciones únicas de los estados y animación igual al recorrido del simulador
  (ver la Práctica 5).
- Autómatas de pila: operaciones de pila, transiciones λ, aceptación con los dos criterios y los mismos
  resultados que JFLAP (ver la Práctica 6).
- Gramáticas: analizador, conversiones en los dos sentidos, reporte por cadena y los mismos resultados
  que JFLAP (ver la Práctica 7).
- Máquinas de Turing: validación, cinta que crece por los dos lados, resultado inconcluso, máquina
  universal y los mismos resultados que JFLAP (ver la Práctica 8).
- Máquina universal: decodificación, los 18 casos, codificaciones mal formadas y los mismos resultados y
  pasos que JFLAP (ver la Práctica 9).
- IA: se prueba con un cliente simulado, sin conectarse a internet.

```bash
pytest -q
```

---

## Estructura del proyecto

```
src/
  app.py            arranque de la aplicación
  core/             cadenas, lenguajes, autómata, simulación, expresiones regulares, ejemplos,
                    disposición de los estados, cuadros de la animación, autómatas de pila,
                    gramáticas con su analizador, máquinas de Turing de una y varias cintas,
                    y las máquinas universales de las Prácticas 8 y 9
  formatos/         .jff, .json y .xml (también autómatas de pila, gramáticas y máquinas de Turing
                    de una y varias cintas)
  algoritmos/       λ-clausura, quitar λ, subconjuntos, minimización, equivalencia,
                    eliminación de estados, Thompson, validadores y gramática ↔ autómata de pila
  practica/         ejercicios y su calificación automática
  ia/               conexión con el modelo (Groq), instrucciones del asistente y contexto de pantalla
  ui/               interfaz (menú, editor, simulación, etc.)
tests/              pruebas con pytest
automatas/          ejemplos en .jff, .json y .xml, el autómata TCP, autómatas de pila, gramáticas y
                    máquinas de Turing
herramientas/       exportar ejemplos y obtener los resultados de JFLAP
entorno/            Dockerfile y compose.yml
practica10/         documentación de la Práctica 10: docs, diagramas, capturas de AUTECH y .jff
render.yaml         despliegue en Render
```

La lógica (`core`, `formatos`, `algoritmos`, `practica`) no depende de Flet, así que todo se puede probar
sin abrir la interfaz.

---

## Referencias

- Aycock, J., y Horspool, R. N. (2002). Practical Earley parsing. *The Computer Journal, 45*(6), 620-630.
  https://doi.org/10.1093/comjnl/45.6.620
- Berners-Lee, T., Fielding, R., y Masinter, L. (2005). *Uniform Resource Identifier (URI): Generic Syntax*
  (RFC 3986). https://doi.org/10.17487/RFC3986
- Brzozowski, J. A., y McCluskey, E. J. (1963). Signal flow graph techniques for sequential circuit state
  diagrams. *IEEE Transactions on Electronic Computers, EC-12*(2), 67-76. https://doi.org/10.1109/PGEC.1963.263416
- Earley, J. (1970). An efficient context-free parsing algorithm. *Communications of the ACM, 13*(2),
  94-102. https://doi.org/10.1145/362007.362035
- Flet. (2026). *Flet 0.86.5*. https://pypi.org/project/flet/0.86.5/
- Groq. (2026). *GroqCloud documentation*. https://console.groq.com/docs
- Hopcroft, J. E., Motwani, R., y Ullman, J. D. (2007). *Introduction to automata theory, languages, and
  computation* (3.ª ed.). Pearson/Addison-Wesley.
- International Organization for Standardization. (2019). *ISO 8601-1:2019 Date and time —
  Representations for information interchange — Part 1: Basic rules*.
- Postel, J. (1981). *Transmission Control Protocol* (RFC 793). https://doi.org/10.17487/RFC0793
- Python Software Foundation. (s. f.). *Status of Python versions*. https://devguide.python.org/versions/
- Rabin, M. O., y Scott, D. (1959). Finite automata and their decision problems. *IBM Journal of Research
  and Development, 3*(2), 114-125. https://doi.org/10.1147/rd.32.0114
- Resnick, P. (Ed.). (2008). *Internet Message Format* (RFC 5322). https://doi.org/10.17487/RFC5322
- Rodger, S. H. (2018). *JFLAP* (versión 7.1) [Software]. Duke University. https://www.jflap.org
- Sipser, M. (2012). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.
- Thompson, K. (1968). Programming techniques: Regular expression search algorithm. *Communications of the
  ACM, 11*(6), 419-422. https://doi.org/10.1145/363347.363387
