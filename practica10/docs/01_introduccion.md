# Introducción

Un **problema de decisión** es una pregunta con respuesta sí o no sobre una entrada; al codificar cada entrada como cadena, el problema se convierte en un **lenguaje**: el conjunto de cadenas cuya respuesta es sí. La máquina de Turing es el modelo que usamos para hablar de lo que un algoritmo puede o no puede hacer con esos lenguajes (Sipser, 2012, §3.1).

Hay que distinguir dos cosas:

- Una máquina **reconoce** un lenguaje L si acepta exactamente las cadenas de L. Con una cadena que no está en L puede rechazar **o quedarse ejecutando para siempre**. Los lenguajes que tienen un reconocedor se llaman *Turing-reconocibles* (recursivamente enumerables).
- Una máquina **decide** L si, además de reconocerlo, **se detiene con toda entrada**: siempre termina aceptando o rechazando. Los lenguajes que tienen un decisor se llaman *decidibles* (recursivos).

Todo lenguaje decidible es reconocible, pero no al revés. El problema de aceptación A_TM = {⟨M, w⟩ | M acepta w} es reconocible (basta simular M con w) pero no decidible: ningún algoritmo puede saber, para toda máquina y toda entrada, si la simulación terminará. Lo mismo pasa con el problema del paro (Hopcroft et al., 2007, cap. 9).

Esto tiene una consecuencia práctica: **una simulación no demuestra que una máquina se detenga**. Probar diez cadenas sólo muestra esas diez corridas. Para afirmar que una máquina decide un lenguaje hay que dar un argumento que valga para toda entrada, por ejemplo, una cota del número de pasos en función de la longitud de la cadena. Eso es lo que se hace en el Ejercicio 1 con el simulador AUTECH. En el Ejercicio 2 se modelan problemas clásicos como lenguajes y se discute si son decidibles y si son eficientes, y en el Ejercicio 3 se relacionan estos modelos con las fases de un compilador.
