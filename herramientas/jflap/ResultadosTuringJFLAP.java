// Resultados de JFLAP 7.1 para una máquina de Turing de una cinta.
//
// Avanza la máquina con automata.turing.TMSimulator (la clase de Input > Step y
// Multiple Run) una configuración a la vez, hasta que no hay transición (la
// máquina se detiene) o se alcanza el límite de pasos. Acepta si se detiene en
// un estado final, rechaza si se detiene en otro, y si llega al límite anota
// «limite».
//
// Uso (Java 11 o posterior):
//   java -Djava.awt.headless=true -cp JFLAP7.1.jar herramientas/jflap/ResultadosTuringJFLAP.java \
//        maquina.jff cadenas.txt resultados.txt [limite]
//
// Cada línea del resultado es «cadena<TAB>resultado<TAB>pasos<TAB>cinta final» (la cinta sin los
// blancos de los extremos; λ si quedó vacía).

import automata.Automaton;
import automata.Configuration;
import automata.turing.TMConfiguration;
import automata.turing.TMSimulator;
import automata.turing.Tape;
import file.XMLCodec;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.List;

public class ResultadosTuringJFLAP {
    public static void main(String[] args) throws Exception {
        if (args.length < 3) {
            System.err.println("Uso: ResultadosTuringJFLAP maquina.jff cadenas.txt resultados.txt [limite]");
            System.exit(2);
        }
        int limite = args.length > 3 ? Integer.parseInt(args[3]) : 1000;
        Automaton maquina = (Automaton) new XMLCodec().decode(new File(args[0]), null);
        List<String> cadenas = Files.readAllLines(new File(args[1]).toPath(), StandardCharsets.UTF_8);
        List<String> salida = new ArrayList<>();
        salida.add("# Resultados de JFLAP 7.1 (TMSimulator, paso a paso) para " + new File(args[0]).getName());
        salida.add("# Límite de pasos: " + limite + ". Columnas: cadena, resultado, pasos, cinta final");
        for (String linea : cadenas) {
            if (linea.isBlank() || linea.startsWith("#")) continue;
            String cadena = linea.strip().equals("λ") ? "" : linea.strip();
            TMSimulator simulador = new TMSimulator(maquina);
            Configuration actual = simulador.getInitialConfigurations(cadena)[0];
            int pasos = 0;
            String resultado = null;
            while (resultado == null) {
                List<?> siguientes = simulador.stepConfiguration(actual);
                // Sin transición, JFLAP devuelve una configuración marcada como detenida (o ninguna):
                // la máquina ya se detuvo y ese paso no se cuenta.
                boolean detenida = siguientes.isEmpty() || ((TMConfiguration) siguientes.get(0)).isHalted();
                if (detenida) {
                    resultado = maquina.isFinalState(actual.getCurrentState()) ? "acepta" : "rechaza";
                } else if (pasos >= limite) {
                    resultado = "limite";
                } else {
                    actual = (Configuration) siguientes.get(0);
                    pasos++;
                }
            }
            Tape cinta = ((TMConfiguration) actual).getTapes()[0];
            String contenido = cinta.getContents().replace(String.valueOf(Tape.BLANK), " ").strip();
            salida.add((cadena.isEmpty() ? "λ" : cadena) + "\t" + resultado + "\t" + pasos + "\t"
                    + (contenido.isEmpty() ? "λ" : contenido.replace(" ", "B")));
        }
        Files.write(new File(args[2]).toPath(), salida, StandardCharsets.UTF_8);
        System.out.println(args[2] + ": " + (salida.size() - 2) + " cadenas");
        System.exit(0);
    }
}
