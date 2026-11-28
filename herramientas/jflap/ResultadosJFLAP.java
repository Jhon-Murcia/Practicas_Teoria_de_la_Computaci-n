// Ejecuta el simulador de autómatas de pila de JFLAP 7.1 sobre una lista de
// cadenas y guarda si cada una se acepta. Usa las mismas clases que la opción
// Input > Multiple Run de JFLAP (automata.pda.PDAStepByStateSimulator), sin abrir
// la interfaz gráfica.
//
// El constructor de PDAStepByStateSimulator abre un cuadro de diálogo para
// preguntar el criterio de aceptación, que no puede mostrarse sin pantalla. Por
// eso el objeto se crea sin ejecutar ese constructor y se inicializan los campos
// que deja listos el constructor de AutomatonSimulator (el autómata y el
// conjunto de configuraciones); el criterio se fija con setAcceptByFinalState o
// setAcceptByEmptyStack, los mismos métodos que usa JFLAP tras el diálogo.
//
// Uso (Java 11 o posterior, que ejecuta el archivo .java directamente):
//   java -Djava.awt.headless=true -cp JFLAP7.1.jar herramientas/jflap/ResultadosJFLAP.java \
//        automata.jff final|vacia cadenas.txt resultados.txt
//
// cadenas.txt tiene una cadena por línea; λ es la cadena vacía.
// resultados.txt tiene «cadena<TAB>acepta|rechaza|limite» por línea.

import automata.Automaton;
import automata.pda.PDAStepByStateSimulator;
import file.XMLCodec;

import java.io.File;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.concurrent.*;

public class ResultadosJFLAP {
    public static void main(String[] args) throws Exception {
        if (args.length != 4) {
            System.err.println("Uso: ResultadosJFLAP automata.jff final|vacia cadenas.txt resultados.txt");
            System.exit(2);
        }
        Automaton automata = (Automaton) new XMLCodec().decode(new File(args[0]), null);
        boolean pilaVacia = args[1].equals("vacia");
        List<String> cadenas = Files.readAllLines(new File(args[2]).toPath(), StandardCharsets.UTF_8);
        List<String> salida = new ArrayList<>();
        salida.add("# Resultados de JFLAP 7.1 (PDAStepByStateSimulator) para " + new File(args[0]).getName());
        salida.add("# Criterio de aceptación: " + (pilaVacia ? "pila vacía" : "estado final"));
        ExecutorService hilo = Executors.newSingleThreadExecutor(r -> {
            Thread t = new Thread(r);
            t.setDaemon(true);
            return t;
        });
        for (String linea : cadenas) {
            if (linea.isBlank() || linea.startsWith("#")) continue;
            String cadena = linea.strip().equals("λ") ? "" : linea.strip();
            PDAStepByStateSimulator simulador = crear(automata);
            if (pilaVacia) simulador.setAcceptByEmptyStack(); else simulador.setAcceptByFinalState();
            String resultado;
            Future<Boolean> f = hilo.submit(() -> simulador.simulateInput(cadena));
            try {
                resultado = f.get(10, TimeUnit.SECONDS) ? "acepta" : "rechaza";
            } catch (TimeoutException e) {
                f.cancel(true);
                resultado = "limite";
            }
            salida.add((cadena.isEmpty() ? "λ" : cadena) + "\t" + resultado);
        }
        Files.write(new File(args[3]).toPath(), salida, StandardCharsets.UTF_8);
        System.out.println(args[3] + ": " + (salida.size() - 2) + " cadenas");
        System.exit(0);
    }

    static PDAStepByStateSimulator crear(Automaton automata) throws Exception {
        Field f = sun.misc.Unsafe.class.getDeclaredField("theUnsafe");
        f.setAccessible(true);
        sun.misc.Unsafe unsafe = (sun.misc.Unsafe) f.get(null);
        PDAStepByStateSimulator s = (PDAStepByStateSimulator) unsafe.allocateInstance(PDAStepByStateSimulator.class);
        Field a = automata.AutomatonSimulator.class.getDeclaredField("myAutomaton");
        a.setAccessible(true);
        a.set(s, automata);
        Field c = automata.AutomatonSimulator.class.getDeclaredField("myConfigurations");
        c.setAccessible(true);
        c.set(s, new HashSet<>());
        return s;
    }
}
