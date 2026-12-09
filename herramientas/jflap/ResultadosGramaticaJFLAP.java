// Resultados de JFLAP 7.1 para una gramática independiente del contexto:
//
// * la columna «gramatica» usa el analizador de fuerza bruta de JFLAP
//   (grammar.parse.BruteParser, el de Input > Multiple Brute Force Parse);
// * la columna «ap_jflap» convierte la gramática con el conversor LL de JFLAP
//   (grammar.cfg.CFGToPDALLConverter, el de Convert > Convert CFG to PDA (LL))
//   y simula el autómata obtenido con PDAStepByStateSimulator por estado final.
//
// El autómata que construye JFLAP se guarda también en un .jff.
//
// Uso (Java 11 o posterior):
//   java -Djava.awt.headless=true -cp JFLAP7.1.jar herramientas/jflap/ResultadosGramaticaJFLAP.java \
//        gramatica.jff cadenas.txt resultados.txt ap_jflap.jff
//
// Cada línea del resultado es «cadena<TAB>gramatica<TAB>ap_jflap», con acepta, rechaza o limite
// (si JFLAP no terminó en 10 segundos o pidió confirmación para seguir buscando).

import automata.Automaton;
import automata.pda.PDAStepByStateSimulator;
import automata.pda.PushdownAutomaton;
import file.XMLCodec;
import grammar.Grammar;
import grammar.Production;
import grammar.cfg.CFGToPDALLConverter;
import grammar.parse.BruteParser;

import java.io.File;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.concurrent.*;

public class ResultadosGramaticaJFLAP {
    static final long LIMITE_MS = 10_000;

    public static void main(String[] args) throws Exception {
        if (args.length != 4) {
            System.err.println("Uso: ResultadosGramaticaJFLAP gramatica.jff cadenas.txt resultados.txt ap_jflap.jff");
            System.exit(2);
        }
        XMLCodec codec = new XMLCodec();
        Grammar gramatica = (Grammar) codec.decode(new File(args[0]), null);
        // Los mismos pasos que hace la interfaz de JFLAP al convertir: crea los estados y las transiciones
        // fijas, y después agrega la transición de cada producción. (convertToAutomaton no sirve aquí porque
        // crea un autómata genérico en lugar de uno de pila.)
        CFGToPDALLConverter conversor = new CFGToPDALLConverter();
        PushdownAutomaton pda = new PushdownAutomaton();
        conversor.initialize();
        conversor.createStatesForConversion(gramatica, pda);
        for (Production p : gramatica.getProductions()) pda.addTransition(conversor.getTransitionForProduction(p));
        codec.encode(pda, new File(args[3]), null);
        List<String> cadenas = Files.readAllLines(new File(args[1]).toPath(), StandardCharsets.UTF_8);
        List<String> salida = new ArrayList<>();
        salida.add("# Resultados de JFLAP 7.1 para " + new File(args[0]).getName());
        salida.add("# gramatica: BruteParser (Multiple Brute Force Parse); ap_jflap: CFGToPDALLConverter + "
                + "PDAStepByStateSimulator por estado final");
        ExecutorService hilo = Executors.newSingleThreadExecutor(r -> {
            Thread t = new Thread(r);
            t.setDaemon(true);
            return t;
        });
        for (String linea : cadenas) {
            if (linea.isBlank() || linea.startsWith("#")) continue;
            String cadena = linea.strip().equals("λ") ? "" : linea.strip();
            String g = analizar(gramatica, cadena);
            String a = conLimite(hilo, () -> crear(pda).simulateInput(cadena));
            salida.add((cadena.isEmpty() ? "λ" : cadena) + "\t" + g + "\t" + a);
        }
        Files.write(new File(args[2]).toPath(), salida, StandardCharsets.UTF_8);
        System.out.println(args[2] + ": " + (salida.size() - 2) + " cadenas");
        System.exit(0);
    }

    // BruteParser trabaja en su propio hilo: se arranca y se espera a que termine.
    static String analizar(Grammar g, String cadena) throws InterruptedException {
        BruteParser p = BruteParser.get(g, cadena);
        p.start();
        long fin = System.currentTimeMillis() + LIMITE_MS;
        while (!p.isFinished() && System.currentTimeMillis() < fin) Thread.sleep(2);
        if (!p.isFinished()) {
            p.pause();
            return "limite";
        }
        return p.getAnswer() != null ? "acepta" : "rechaza";
    }

    static String conLimite(ExecutorService hilo, Callable<Boolean> tarea) throws Exception {
        Future<Boolean> f = hilo.submit(tarea);
        try {
            return f.get(LIMITE_MS, TimeUnit.MILLISECONDS) ? "acepta" : "rechaza";
        } catch (TimeoutException e) {
            f.cancel(true);
            return "limite";
        } catch (ExecutionException e) {
            // Cuando la búsqueda se alarga, el simulador de JFLAP abre un cuadro de diálogo para
            // preguntar si continúa; sin pantalla no puede mostrarlo. Se cuenta como límite.
            if (e.getCause() instanceof java.awt.HeadlessException) return "limite";
            throw e;
        }
    }

    // Igual que en ResultadosJFLAP.java: se evita el cuadro de diálogo del constructor.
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
        s.setAcceptByFinalState();
        return s;
    }
}
