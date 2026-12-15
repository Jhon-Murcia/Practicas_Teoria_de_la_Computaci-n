# Ejercicio 1. Detención de máquinas de Turing en problemas decidibles

Se eligieron dos problemas decidibles definidos por una propiedad matemática:

- **Problema A:** L₁ = {aⁿbⁿ | n ≥ 0}, igual número de a seguidas del mismo número de b.
- **Problema B:** L₂ = {w ∈ {0, 1}⁺ | el número binario w es múltiplo de 3}.

Convenciones: **B** es el blanco, que pertenece a Γ pero no a Σ (en AUTECH el blanco se escribe `_` y se dibuja como □, así que en las capturas las transiciones B→B,R aparecen como _→_,R); **R** mueve la cabeza a la derecha y **L** a la izquierda. La máquina **acepta** al entrar al estado final **qa**; **rechaza** cuando se detiene en un estado que no es final porque no hay transición para el símbolo que lee.

## Problema A: lenguaje aⁿbⁿ | n ≥ 0

### Tupla

M = (Q, Σ, Γ, δ, q₀, B, F) con Q = {q0, q1, q3, qa, q2}, Σ = {a, b}, Γ = {a, b, X, Y, B}, q₀ = q0, B = blanco y F = {qa}.

### Idea y papel de cada estado

| Estado | Comportamiento |
|---|---|
| q0 | Inicio de cada pasada. Si ve **a**, la marca con X y va a buscar su b. Si ve **Y**, ya no quedan a sin marcar y pasa a comprobar el resto. Si ve **B** (cadena vacía), acepta. Si ve **b**, rechaza: hay una b sin a que le corresponda. |
| q1 | Avanza a la derecha sobre a y Y hasta la primera **b**, la marca con Y y regresa. Si llega al blanco sin encontrar b, rechaza (sobran a). |
| q2 | Regresa a la izquierda sobre a y Y hasta la última X y vuelve a q0. |
| q3 | Comprueba que después de las Y sólo hay blanco. Si encuentra una b o una a, rechaza (sobran b o el orden es incorrecto). |
| qa | Estado de aceptación. No tiene transiciones de salida. |

### Tabla de transiciones

| Estado | Lee | Escribe | Mueve | Siguiente estado |
|:---:|:---:|:---:|:---:|:---:|
| q0 | a | X | R | q1 |
| q0 | Y | Y | R | q3 |
| q0 | B | B | R | qa |
| q1 | a | a | R | q1 |
| q1 | Y | Y | R | q1 |
| q1 | b | Y | L | q2 |
| q2 | a | a | L | q2 |
| q2 | Y | Y | L | q2 |
| q2 | X | X | R | q0 |
| q3 | Y | Y | R | q3 |
| q3 | B | B | R | qa |

Cualquier par (estado, símbolo) que no aparece en la tabla no tiene transición: ahí la máquina **se detiene y rechaza**.

### Diagrama

![Diagrama de M1](../img/M1_anbn.png)

### Simulaciones

| Cadena | Resultado | Pasos | Estado en que se detiene |
|:---:|:---:|:---:|:---:|
| λ (vacía) | Acepta | 1 | qa |
| ab | Acepta | 5 | qa |
| aabb | Acepta | 13 | qa |
| aaabbb | Acepta | 25 | qa |
| aaaabbbb | Acepta | 41 | qa |
| a | Rechaza | 1 | q1 |
| b | Rechaza | 0 | q0 |
| ba | Rechaza | 0 | q0 |
| aab | Rechaza | 7 | q1 |
| abb | Rechaza | 4 | q3 |
| abab | Rechaza | 4 | q3 |

Casos límite: la cadena vacía (se acepta, n = 0), una sola letra (a o b), cadenas con el orden invertido (ba), con una a de más (aab), con una b de más (abb) y con las letras alternadas (abab).

Traza de una corrida aceptada (ab):

| Paso | Estado | Cinta (cabeza entre [ ]) |
|:---:|:---:|:---|
| 0 | q0 | [a]b |
| 1 | q1 | X[b] |
| 2 | q2 | [X]Y |
| 3 | q0 | X[Y] |
| 4 | q3 | XY[B] |
| 5 | qa | XYB[B] |

### Capturas de AUTECH

> **Nota sobre AUTECH.** En la aplicación el blanco se escribe `_` y se dibuja como □, así que la transición B→B,R de las tablas aparece como `_→_,R`. El contador de la simulación muestra dos configuraciones más que el número de transiciones de las tablas (por ejemplo, aabb: 13 transiciones, contador 15/15), porque cuenta la configuración inicial y la final.

| | |
|:---:|:---:|
| <img src="../capturas/M1_definicion.jpg" width="300" alt="Pestaña Definición de M1 (5 estados, 11 transiciones)"> | <img src="../capturas/M1_grafo.jpg" width="300" alt="Pestaña Grafo de M1"> |
| *Pestaña Definición de M1 (5 estados, 11 transiciones)* | *Pestaña Grafo de M1* |
| <img src="../capturas/M1_acepta_simulacion.jpg" width="300" alt="Simulación: M1 acepta aabb en qa (cinta XXYY)"> | <img src="../capturas/M1_rechaza_simulacion.jpg" width="300" alt="Simulación: M1 rechaza abab; se detiene en q3 sin transición para (q3, a)"> |
| *Simulación: M1 acepta aabb en qa (cinta XXYY)* | *Simulación: M1 rechaza abab; se detiene en q3 sin transición para (q3, a)* |

### Argumento de detención

Sea n = |w|. La máquina sólo puede seguir funcionando mientras encuentre transiciones, y cada fase está acotada:

1. **Cada pasada q0 → q1 → q2 → q0 marca dos símbolos nuevos:** una a (a → X) y una b (b → Y). Los símbolos marcados nunca se desmarcan, así que hay como máximo n/2 pasadas completas.
2. **Cada pasada es finita:** q1 sólo avanza a la derecha y se detiene en la primera b o en el blanco (si es el blanco, rechaza), así que hace a lo más n + 1 movimientos. q2 sólo retrocede sobre a y Y, y siempre encuentra una X a su izquierda, porque la pasada empezó escribiendo una; hace a lo más n movimientos.
3. **La comprobación final es finita:** q3 sólo avanza a la derecha y termina al leer el blanco o un símbolo sin transición: a lo más n + 1 pasos.

Por lo tanto, con toda entrada la máquina se detiene en a lo más (n/2 + 1)(2n + 2) + n + 1 pasos, es decir, O(n²). Para aⁿbⁿ el número exacto de pasos es 2k² + 2k + 1 con k = n/2 (1, 5, 13, 25, 41 en la tabla). Como M1 acepta exactamente las cadenas de L₁ y **siempre se detiene**, M1 decide L₁ y **L₁ es decidible**. (Además, se verificó con un programa que M1 da la respuesta correcta para las 2047 cadenas sobre {a, b} de longitud ≤ 10.)

## Problema B: números binarios múltiplos de 3

### Tupla

M = (Q, Σ, Γ, δ, q₀, B, F) con Q = {s, r0, r1, r2, qa}, Σ = {0, 1}, Γ = {0, 1, B}, q₀ = s, B = blanco y F = {qa}.

### Idea y papel de cada estado

La máquina lee el número de izquierda a derecha y guarda en el estado el **residuo módulo 3** de lo leído. Si el residuo actual es r y se lee el bit b, el nuevo residuo es (2r + b) mod 3.

| Estado | Comportamiento |
|---|---|
| s | Estado inicial: todavía no se lee ningún bit. Con la cadena vacía no hay transición: rechaza (λ no es un número). |
| r0, r1, r2 | Residuo 0, 1 o 2 de los bits leídos hasta ahora. |
| qa | Se llega desde r0 al leer el blanco: el número completo es múltiplo de 3. |

Si la cadena termina en r1 o r2, no hay transición con B y la máquina rechaza.

### Tabla de transiciones

| Estado | Lee | Escribe | Mueve | Siguiente estado |
|:---:|:---:|:---:|:---:|:---:|
| s | 0 | 0 | R | r0 |
| s | 1 | 1 | R | r1 |
| r0 | 0 | 0 | R | r0 |
| r0 | 1 | 1 | R | r1 |
| r1 | 0 | 0 | R | r2 |
| r1 | 1 | 1 | R | r0 |
| r2 | 0 | 0 | R | r1 |
| r2 | 1 | 1 | R | r2 |
| r0 | B | B | R | qa |

### Diagrama

![Diagrama de M2](../img/M2_mult3.png)

### Simulaciones

| Cadena | Resultado | Pasos | Estado en que se detiene |
|:---:|:---:|:---:|:---:|
| 0 | Acepta | 2 | qa |
| 11 | Acepta | 3 | qa |
| 110 | Acepta | 4 | qa |
| 1001 | Acepta | 5 | qa |
| 1111 | Acepta | 5 | qa |
| 10010 | Acepta | 6 | qa |
| λ (vacía) | Rechaza | 0 | s |
| 1 | Rechaza | 1 | r1 |
| 10 | Rechaza | 2 | r2 |
| 100 | Rechaza | 3 | r1 |
| 111 | Rechaza | 3 | r1 |
| 1010 | Rechaza | 4 | r1 |

Casos límite: la cadena vacía (rechazada), el 0 (aceptado, 0 es múltiplo de 3), números de un solo bit, ceros a la izquierda (por ejemplo 0011 = 3 se acepta) y números que terminan con residuo 1 y con residuo 2.

### Capturas de AUTECH

| | |
|:---:|:---:|
| <img src="../capturas/M2_definicion.jpg" width="300" alt="Pestaña Definición de M2 (5 estados, 9 transiciones)"> | <img src="../capturas/M2_grafo.jpg" width="300" alt="Pestaña Grafo de M2"> |
| *Pestaña Definición de M2 (5 estados, 9 transiciones)* | *Pestaña Grafo de M2* |
| <img src="../capturas/M2_acepta_simulacion.jpg" width="300" alt="Simulación: M2 acepta 1111 (15 = 3·5)"> | <img src="../capturas/M2_rechaza_simulacion.jpg" width="300" alt="Simulación: M2 rechaza 1010 (10, residuo 1); se detiene en r1"> |
| *Simulación: M2 acepta 1111 (15 = 3·5)* | *Simulación: M2 rechaza 1010 (10, residuo 1); se detiene en r1* |

### Argumento de detención

Todas las transiciones de M2 mueven la cabeza a la **derecha** y ninguna escribe un símbolo distinto del que lee. Después de |w| pasos la cabeza está sobre el primer blanco, y ahí sólo hay dos posibilidades: pasar a qa (desde r0) o detenerse sin transición. Por lo tanto M2 se detiene **en a lo más |w| + 1 pasos** con toda entrada. Como acepta exactamente los múltiplos de 3, M2 decide L₂ y **L₂ es decidible** (de hecho es regular: M2 se comporta como un autómata finito). Se verificó con las 2047 cadenas binarias de longitud ≤ 10.

## Reconocer frente a decidir

### Variante de M1 que no se detiene: M1v

Se agregan a M1 un estado **qloop** y estas transiciones:

| Estado | Lee | Escribe | Mueve | Siguiente estado |
|:---:|:---:|:---:|:---:|:---:|
| q0 | b | b | R | qloop |
| qloop | a | a | R | qloop |
| qloop | b | b | R | qloop |
| qloop | B | B | R | qloop |

![Diagrama de M1v](../img/M1v_reconocedor.png)

M1v **acepta exactamente las mismas cadenas que M1** (las de L₁), así que **reconoce** L₁. Pero con una cadena que empieza con b, como **b** o **ba**, en lugar de rechazar entra a qloop y avanza a la derecha para siempre sobre blancos: **no se detiene**. Por eso M1v **no decide** L₁.

| | |
|:---:|:---:|
| <img src="../capturas/M1v_definicion.jpg" width="300" alt="Pestaña Definición de M1v"> | <img src="../capturas/M1v_grafo.jpg" width="300" alt="Pestaña Grafo de M1v"> |
| *Pestaña Definición de M1v (6 estados, 15 transiciones)* | *Pestaña Grafo de M1v* |
| <img src="../capturas/M1v_cicla.jpg" width="300" alt="Simulación de M1v con b"> | |
| *Simulación: M1v con b; «Simulación no concluyente» al llegar al límite de 500 pasos* | |


> **Lo que muestra la herramienta:** AUTECH ejecuta la máquina hasta un límite de 500 pasos. Con M1v y la cadena b, la máquina pasa a qloop y la cabeza avanza a la derecha sobre blancos; al llegar al paso 500 la app se detiene y muestra «Simulación no concluyente: se alcanzó el límite de 500 pasos sin observar una parada». No marca la cadena como aceptada ni como rechazada, porque un simulador no puede saber si la máquina terminaría más adelante: sólo observa que no se detuvo en los pasos que ejecutó. En cambio, con M1 la misma cadena se rechaza de inmediato en q0. Con M2v ocurre lo mismo: los números con residuo 1 llegan a qloop y la simulación termina como «no concluyente», mientras que 110 se sigue aceptando.

### Variante de M2 que no se detiene: M2v

Se agrega δ(r1, B) = (qloop, B, R) y δ(qloop, B) = (qloop, B, R). Cuando el residuo final es 1 (por ejemplo con **1**, **100** o **111**), M2v no rechaza sino que se queda moviéndose a la derecha para siempre. Con residuo 2 sigue rechazando. Acepta los mismos números que M2.

![Diagrama de M2v](../img/M2v_reconocedor.png)

| | |
|:---:|:---:|
| <img src="../capturas/M2v_definicion.jpg" width="300" alt="Pestaña Definición de M2v (6 estados, 11 transiciones)"> | <img src="../capturas/M2v_grafo.jpg" width="300" alt="Pestaña Grafo de M2v"> |
| *Pestaña Definición de M2v (6 estados, 11 transiciones)* | *Pestaña Grafo de M2v* |
| <img src="../capturas/M2v_acepta_simulacion.jpg" width="300" alt="Simulación: M2v sigue aceptando 110"> | <img src="../capturas/M2v_cicla.jpg" width="300" alt="Simulación: M2v con una cadena de residuo 1; «Simulación no concluyente» a los 500 pasos"> |
| *Simulación: M2v sigue aceptando 110* | *Simulación: M2v con una cadena de residuo 1; «Simulación no concluyente» a los 500 pasos* |


### Diferencia

| | Decidir (M1, M2) | Reconocer (M1v, M2v) |
|---|---|---|
| Cadenas del lenguaje | Se detiene y acepta | Se detiene y acepta |
| Cadenas fuera del lenguaje | **Siempre** se detiene y rechaza | Puede rechazar **o no detenerse nunca** |
| Qué podemos concluir al ver la máquina «trabajando» mucho tiempo | Que todavía no termina, pero sabemos que terminará (hay una cota) | Nada: no sabemos si aceptará más adelante o si cicla para siempre |

Ambas parejas reconocen el mismo lenguaje; lo que cambia es la **garantía de detención**. Un lenguaje es decidible si **existe al menos una** máquina que lo decida. Que M1v cicle no hace que L₁ deje de ser decidible: M1 lo decide. En cambio, para lenguajes como A_TM no existe ningún decisor, sólo reconocedores.
