# Ejercicio 2. Modelado de problemas computacionales

Se seleccionaron dos problemas: el **problema de los jarrones** (un problema de búsqueda en un espacio finito de estados) y el **problema de la mochila** (un problema de optimización que se convierte en decisión con una cota).

## Problema de los jarrones

**Enunciado clásico.** Hay un jarrón de 4 litros (J4) y uno de 3 litros (J3), sin marcas, y una llave de agua. Las operaciones son: llenar un jarrón, vaciarlo, o vaciar uno en el otro hasta que el primero quede vacío o el segundo lleno. ¿Se puede lograr que J4 tenga exactamente 2 litros?

### Formulación como lenguaje

- **Instancia:** tres números naturales ⟨a, b, c⟩: capacidades de los dos jarrones y cantidad objetivo.
- **Codificación como cadena:** en unario, `1ᵃ#1ᵇ#1ᶜ`. Por ejemplo, la instancia del enunciado es `1111#111#11`.
- **Lenguaje:** JARRONES = { ⟨a, b, c⟩ | partiendo de ambos jarrones vacíos, existe una sucesión finita de operaciones que deja exactamente c litros en alguno de los jarrones }.

`1111#111#11` ∈ JARRONES; `11#11#1` ∉ JARRONES (con jarrones de 2 y 2 sólo se obtienen 0 y 2 litros).

### Modelo: gráfica de estados (autómata finito)

Un **estado** es el par (x, y) de litros en J4 y J3, con 0 ≤ x ≤ a y 0 ≤ y ≤ b. Hay a lo más (a + 1)(b + 1) estados, es decir, **un número finito**. Cada operación es una arista dirigida. Por eso el modelo adecuado es una **gráfica dirigida finita**, que es exactamente un **autómata finito**:

- Estados: los pares (x, y).
- Alfabeto: las seis operaciones {Llenar J4, Llenar J3, Vaciar J4, Vaciar J3, J4→J3, J3→J4}.
- Estado inicial: (0, 0).
- Estados de aceptación: los pares con x = c o y = c.

Las sucesiones de operaciones que resuelven el problema forman el lenguaje regular aceptado por ese autómata, y la instancia pertenece a JARRONES si y sólo si algún estado de aceptación es alcanzable. La función de transición de la operación J4→J3 es δ((x, y), J4→J3) = (x − t, y + t) con t = mín(x, b − y), y de forma análoga para las demás.

Para la instancia ⟨4, 3, 2⟩ hay 14 estados alcanzables. El árbol de búsqueda en anchura (cada estado aparece una sola vez, con la operación por la que se descubrió) y la solución más corta, en rojo:

![Jarrones](../img/jarrones_grafica.png)

Solución: (0,0) → Llenar J4 → (4,0) → J4→J3 → (1,3) → Vaciar J3 → (1,0) → J4→J3 → (0,1) → Llenar J4 → (4,1) → J4→J3 → **(2,3)**. Son 6 operaciones.

### Pseudocódigo del decisor

```text
DECIDIR_JARRONES(a, b, c):
    visitados ← {(0,0)};  cola ← [(0,0)]
    mientras cola no esté vacía:
        (x, y) ← sacar(cola)
        si x = c o y = c: ACEPTAR
        para cada operación op:
            (x', y') ← aplicar(op, x, y)
            si (x', y') ∉ visitados:
                agregar (x', y') a visitados y a cola
    RECHAZAR
```

### ¿Es decidible? ¿Es eficiente?

**Es decidible.** Cada estado entra a la cola a lo más una vez y hay a lo más (a + 1)(b + 1) estados, así que el ciclo da como máximo (a + 1)(b + 1) vueltas, cada una con seis operaciones. El algoritmo **siempre se detiene**, aceptando o rechazando. Con la codificación unaria el tiempo es polinomial en la longitud de la entrada. Con una codificación en binario, a·b puede ser exponencial en el número de bits; aun así existe una caracterización directa (la cantidad c es alcanzable si y sólo si c ≤ máx(a, b) y c es múltiplo de mcd(a, b)), que se calcula con el algoritmo de Euclides en tiempo polinomial.

## Problema de la mochila

**Enunciado clásico (optimización).** Hay n objetos; el objeto i pesa wᵢ y vale vᵢ. Se quiere el subconjunto de mayor valor cuyo peso total no exceda la capacidad W.

### Formulación como lenguaje (versión de decisión con cota)

- **Instancia:** ⟨w₁, …, wₙ, v₁, …, vₙ, W, V⟩, donde V es la **cota** de valor.
- **Pregunta:** ¿existe S ⊆ {1, …, n} con Σ_{i∈S} wᵢ ≤ W y Σ_{i∈S} vᵢ ≥ V?
- **Codificación:** los números en binario, separados por `#`, por ejemplo `10#11#100#11#100#101#101#111` para pesos (2, 3, 4), valores (3, 4, 5), W = 5 y V = 7.
- **Lenguaje:** MOCHILA = { ⟨w, v, W, V⟩ | existe un subconjunto con peso ≤ W y valor ≥ V }.

La versión de optimización se resuelve con la de decisión: se busca el mayor V para el que la respuesta es sí (por ejemplo, con búsqueda binaria sobre V).

### Modelo: máquina de Turing (árbol de decisiones)

Se modela con una **máquina de Turing** que recorre en orden los 2ⁿ subconjuntos, representados por un contador binario x₁…xₙ escrito en la cinta (xᵢ = 1 si el objeto i entra). Para cada valor del contador, suma pesos y valores y compara con W y V. Se eligió una máquina de Turing porque la propiedad «la suma de los pesos elegidos ≤ W» requiere aritmética sobre números arbitrariamente grandes, que un autómata finito o de pila no puede hacer. El recorrido se puede dibujar como un árbol de decisiones; en cada nivel se decide si el objeto entra o no:

![Mochila](../img/mochila_arbol.png)

En la instancia del ejemplo, el subconjunto {1, 2} pesa 5 ≤ 5 y vale 7 ≥ 7, así que la instancia **pertenece** a MOCHILA. Si la cota fuera V = 8, ninguna hoja la alcanzaría y la respuesta sería no.

### Pseudocódigo del decisor

```text
DECIDIR_MOCHILA(w[1..n], v[1..n], W, V):
    para cada vector x de n bits, desde 00…0 hasta 11…1:
        peso ← Σ w[i]·x[i];  valor ← Σ v[i]·x[i]
        si peso ≤ W y valor ≥ V: ACEPTAR
    RECHAZAR
```

### ¿Es decidible? ¿Es eficiente?

**Es decidible:** hay exactamente 2ⁿ vectores y cada uno se revisa en tiempo polinomial, así que el algoritmo **siempre se detiene** tras 2ⁿ iteraciones.

**No se conoce un algoritmo eficiente.** MOCHILA está en **NP**: si la respuesta es sí, el propio subconjunto S es un certificado que se comprueba en tiempo polinomial. Además es **NP-completo** (Karp, 1972; Garey y Johnson, 1979), así que un algoritmo de tiempo polinomial para ella implicaría P = NP. La programación dinámica la resuelve en tiempo O(n·W), pero eso es **pseudopolinomial**: W puede ser exponencial respecto del número de bits con que se escribe. Este ejemplo muestra la distinción que pide la práctica: **decidible no significa eficiente** (Sipser, 2012, cap. 7).

| Problema | Modelo | ¿Decidible? | ¿Algoritmo polinomial conocido? |
|---|---|---|---|
| Jarrones | Gráfica finita / autómata finito | Sí (BFS, a lo más (a+1)(b+1) estados) | Sí (mcd con Euclides) |
| Mochila (decisión) | Máquina de Turing que enumera subconjuntos | Sí (2ⁿ subconjuntos) | No se conoce (NP-completo) |
