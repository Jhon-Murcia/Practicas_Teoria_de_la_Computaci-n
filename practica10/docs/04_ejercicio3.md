# Ejercicio 3. Relación entre la Teoría de la Computación y los compiladores

Un compilador traduce un programa fuente a un programa objeto pasando por varias fases (Aho et al., 2007, §1.2). Las primeras fases están sustentadas directamente por modelos del curso; las últimas chocan con los límites de la indecidibilidad.

## Fases del compilador y modelo que las sustenta

| Fase | Qué hace | Modelo de la teoría |
|---|---|---|
| Análisis léxico | Agrupa los caracteres en *tokens* (identificadores, números, palabras reservadas, operadores). | **Expresiones regulares y autómatas finitos.** Cada token se describe con una expresión regular, que se convierte en un AFN (Thompson) y luego en un AFD (subconjuntos), el cual se minimiza (Hopcroft et al., 2007, §3.3). |
| Análisis sintáctico | Verifica que la secuencia de tokens tenga la estructura del lenguaje y construye el árbol sintáctico. | **Gramáticas libres de contexto y autómatas de pila.** Los analizadores LL y LR son autómatas de pila deterministas construidos a partir de la gramática (Hopcroft et al., 2007, §5.3). |
| Análisis semántico | Comprueba tipos, declaraciones y ámbitos. | **Gramáticas con atributos**: la gramática libre de contexto más reglas que calculan atributos en el árbol. Las propiedades dependientes del contexto (declarar antes de usar) no son libres de contexto. Las propiedades sobre el *comportamiento* del programa son indecidibles (teorema de Rice). |
| Generación de código intermedio | Traduce el árbol a una representación como código de tres direcciones. | **Traducción dirigida por la sintaxis** (esquemas de traducción sobre la gramática). |
| Optimización | Mejora el código intermedio: elimina código muerto, propaga constantes, etc. | **Análisis de flujo de datos sobre gráficas** (retículas, puntos fijos). Sus límites los fija la **indecidibilidad**: decidir si dos programas son equivalentes o si una instrucción se ejecuta alguna vez es indecidible (Hopcroft et al., 2007, §9.3). |
| Generación de código | Traduce a código máquina y asigna registros. | El programa generado lo ejecuta una máquina equivalente a una **máquina de Turing**. La asignación de registros se modela como coloración de gráficas (NP-completo). |

## Ejemplo 1: expresión regular para identificadores y su autómata

En C o Java un identificador empieza con letra o guion bajo y sigue con letras, dígitos o guiones bajos:

```text
[A-Za-z_][A-Za-z0-9_]*
```

Para capturarlo en AUTECH se agrupan las clases de caracteres en tres símbolos: **l** (cualquier letra), **d** (cualquier dígito) y **g** (guion bajo). Se usa g porque en AUTECH el símbolo `_` es el blanco de la cinta. La expresión queda (l + g)(l + d + g)*.

El AFD mínimo tiene dos estados: q0 (inicio, no acepta) y q1 (ya se leyó un identificador válido, acepta). Como el simulador de AUTECH es de máquinas de Turing, se implementa como una máquina que sólo avanza a la derecha y acepta al llegar al blanco desde q1:

| Estado | Lee | Escribe | Mueve | Siguiente estado |
|:---:|:---:|:---:|:---:|:---:|
| q0 | l | l | R | q1 |
| q0 | g | g | R | q1 |
| q1 | l | l | R | q1 |
| q1 | d | d | R | q1 |
| q1 | g | g | R | q1 |
| q1 | B | B | R | qa |

![Autómata de identificadores](../img/ID_identificadores.png)

| Cadena | Resultado | Pasos | Estado en que se detiene |
|:---:|:---:|:---:|:---:|
| l | Acepta | 2 | qa |
| g | Acepta | 2 | qa |
| ld | Acepta | 3 | qa |
| lgd | Acepta | 4 | qa |
| gdd | Acepta | 4 | qa |
| d | Rechaza | 0 | q0 |
| dl | Rechaza | 0 | q0 |
| λ (vacía) | Rechaza | 0 | q0 |

Equivalencias: `l` ≈ `x`, `g` ≈ `_`, `ld` ≈ `x1`, `lgd` ≈ `total_2`, `gdd` ≈ `_10`; se rechazan `d` ≈ `9`, `dl` ≈ `2x` y la cadena vacía.

| | |
|:---:|:---:|
| <img src="../capturas/ID_grafo.jpg" width="300" alt="Pestaña Grafo del autómata de identificadores"> | <img src="../capturas/ID_acepta_simulacion.jpg" width="300" alt="Simulación: se acepta gdd (por ejemplo _10)"> |
| *Pestaña Grafo del autómata de identificadores* | *Simulación: se acepta gdd (por ejemplo _10)* |
| <img src="../capturas/ID_rechaza_simulacion.jpg" width="300" alt="Simulación: se rechaza dl (un identificador no puede empezar con dígito)"> | |
| *Simulación: se rechaza dl (un identificador no puede empezar con dígito)* | |


## Ejemplo 2: gramática para expresiones aritméticas y una derivación

Gramática libre de contexto sin ambigüedad, con la precedencia de * sobre + y asociatividad por la izquierda:

```text
E → E + T | T
T → T * F | F
F → ( E ) | id
```

Derivación por la izquierda de `id + id * id`:

E ⇒ E + T ⇒ T + T ⇒ F + T ⇒ id + T ⇒ id + T * F ⇒ id + F * F ⇒ id + id * F ⇒ id + id * id

![Árbol de derivación](../img/arbol_expresion.png)

En [jflap/](../jflap/) están el AFD y la máquina de Turing de identificadores y esta gramática para JFLAP. En el archivo de la gramática el símbolo inicial E se llama **S**, porque JFLAP toma S como símbolo inicial; con Input → Brute Force Parse acepta `id+id*id` y `(id+id)*id`, y rechaza `id+*id`.

El árbol muestra por qué la gramática codifica la precedencia: `id * id` queda como un subárbol T debajo del +, así que la multiplicación se evalúa primero. Un analizador LR para esta gramática es un autómata de pila determinista.

## Ejemplo 3: una propiedad que ningún compilador puede decidir

**«¿Este programa se detiene con toda entrada?»** y, de forma más cercana a la optimización, **«¿esta instrucción se ejecuta alguna vez?»** (detección exacta de código muerto). Ambas son propiedades no triviales del *comportamiento* del programa, es decir, del lenguaje que acepta o de la función que calcula. Por el **teorema de Rice**, toda propiedad no trivial de los lenguajes Turing-reconocibles es indecidible (Hopcroft et al., 2007, §9.3).

Por ejemplo, si un compilador pudiera decidir siempre si la instrucción `print("hola")` se alcanza en

```c
int main() { P(); print("hola"); }
```

entonces podría decidir si un programa arbitrario `P()` se detiene, lo cual es el problema del paro. Por eso los compiladores usan **aproximaciones conservadoras**: sólo eliminan código cuando pueden *demostrar* que es inalcanzable (por ejemplo, después de un `return`) y dejan el resto aunque nunca se ejecute. Del mismo modo, avisos como «la variable podría usarse sin inicializar» pueden dar falsos positivos.

## Discusión

La Teoría de la Computación da a los compiladores tanto **herramientas** como **límites**:

- **Herramientas.** Las equivalencias expresión regular ↔ AFN ↔ AFD permiten que generadores como Lex/Flex produzcan el analizador léxico automáticamente a partir de expresiones regulares. Las gramáticas libres de contexto y su equivalencia con los autómatas de pila permiten que Yacc/Bison o ANTLR generen el analizador sintáctico a partir de la gramática. Las propiedades de cerradura y los algoritmos de decisión de los lenguajes regulares (por ejemplo, minimización) garantizan que esos analizadores sean correctos y eficientes.
- **Límites.** Como los lenguajes de programación son Turing-completos, las preguntas interesantes sobre el comportamiento de un programa son indecidibles. Eso explica por qué el análisis semántico y la optimización trabajan con aproximaciones seguras y por qué ningún compilador puede detectar todos los errores ni encontrar «el código óptimo».
- **Organización.** La jerarquía de Chomsky explica la división del compilador en fases: lo regular (tokens) se resuelve con autómatas finitos, lo libre de contexto (estructura) con autómatas de pila, y lo que depende del contexto o del comportamiento requiere el poder de una máquina de Turing o es indecidible.
