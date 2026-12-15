# Práctica 10 — Detención de máquinas de Turing, modelado de problemas y compiladores

**Instituto Politécnico Nacional · Escuela Superior de Cómputo**
**Unidad de aprendizaje:** Teoría de la Computación
**Alumno:** Jhon Sebastian Murcia Romero · **Boleta:** 202763I007 · **Grupo:** 4CM4
**Herramienta:** AUTECH (Android), simulador de máquinas de Turing
**Etiqueta de entrega:** `practica10`

## Índice

1. [Introducción](docs/01_introduccion.md)
2. [Ejercicio 1. Detención de máquinas de Turing en problemas decidibles](docs/02_ejercicio1.md)
   - [Problema A: {aⁿbⁿ | n ≥ 0}](docs/02_ejercicio1.md)
   - [Problema B: binarios múltiplos de 3](docs/02_ejercicio1.md)
   - [Reconocer frente a decidir](docs/02_ejercicio1.md)
3. [Ejercicio 2. Modelado de problemas computacionales](docs/03_ejercicio2.md)
   - [Problema de los jarrones](docs/03_ejercicio2.md)
   - [Problema de la mochila](docs/03_ejercicio2.md)
4. [Ejercicio 3. Teoría de la Computación y compiladores](docs/04_ejercicio3.md)
5. [Conclusiones](docs/05_conclusiones.md)
6. [Referencias](docs/06_referencias.md)

## Índice de evidencias

| Evidencia | Archivo |
|---|---|
| Diagrama de M1 (aⁿbⁿ) | [img/M1_anbn.png](img/M1_anbn.png) |
| Diagrama de M1v (reconocedor que cicla) | [img/M1v_reconocedor.png](img/M1v_reconocedor.png) |
| Diagrama de M2 (múltiplos de 3) | [img/M2_mult3.png](img/M2_mult3.png) |
| Diagrama de M2v (reconocedor que cicla) | [img/M2v_reconocedor.png](img/M2v_reconocedor.png) |
| AUTECH: M1 (Definición, Grafo, acepta aabb, rechaza abab) | [M1_definicion](capturas/M1_definicion.jpg), [M1_grafo](capturas/M1_grafo.jpg), [M1_acepta_simulacion](capturas/M1_acepta_simulacion.jpg), [M1_rechaza_simulacion](capturas/M1_rechaza_simulacion.jpg) |
| AUTECH: M2 (Definición, Grafo, acepta 1111, rechaza 1010) | [M2_definicion](capturas/M2_definicion.jpg), [M2_grafo](capturas/M2_grafo.jpg), [M2_acepta_simulacion](capturas/M2_acepta_simulacion.jpg), [M2_rechaza_simulacion](capturas/M2_rechaza_simulacion.jpg) |
| AUTECH: M1v (Definición, Grafo, no se detiene con b) | [M1v_definicion](capturas/M1v_definicion.jpg), [M1v_grafo](capturas/M1v_grafo.jpg), [M1v_cicla](capturas/M1v_cicla.jpg) |
| AUTECH: M2v (Definición, Grafo, acepta 110, no se detiene con residuo 1) | [M2v_definicion](capturas/M2v_definicion.jpg), [M2v_grafo](capturas/M2v_grafo.jpg), [M2v_acepta_simulacion](capturas/M2v_acepta_simulacion.jpg), [M2v_cicla](capturas/M2v_cicla.jpg) |
| Jarrones: árbol de búsqueda | [img/jarrones_grafica.png](img/jarrones_grafica.png) |
| Mochila: árbol de decisiones | [img/mochila_arbol.png](img/mochila_arbol.png) |
| Identificadores: diagrama y AUTECH | [img/ID_identificadores.png](img/ID_identificadores.png), [ID_grafo](capturas/ID_grafo.jpg), [ID_acepta_simulacion](capturas/ID_acepta_simulacion.jpg), [ID_rechaza_simulacion](capturas/ID_rechaza_simulacion.jpg) |
| Archivos de JFLAP del Ejercicio 3 (AFD y MT de identificadores, gramática de expresiones) | [jflap/](jflap/) |
| Árbol de derivación de id + id * id | [img/arbol_expresion.png](img/arbol_expresion.png) |

Las tablas de transiciones están en Markdown dentro de cada ejercicio, así que todas las máquinas se pueden reconstruir sin la aplicación. En las tablas, **B** es el blanco, **R** mueve a la derecha y **L** a la izquierda. En AUTECH el blanco se escribe `_`, por eso en las capturas aparece `_→_,R`.
