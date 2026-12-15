// Ejecuta la máquina de Turing universal (varias cintas) en JFLAP 7.1 sobre cada codificación ⟨M, w⟩.
//
// La entrada va en la cinta 1 y las demás cintas empiezan vacías. La máquina avanza con
// automata.turing.TMSimulator una configuración a la vez, hasta detenerse o llegar al límite.
//
// Uso (Java 11 o posterior):
//   java -Djava.awt.headless=true -cp JFLAP7.1.jar herramientas/jflap/ResultadosMTUJFLAP.java \
//        mtu.jff codificaciones.txt resultados.txt [limite]
//
// codificaciones.txt tiene «máquina<TAB>entrada<TAB>⟨M, w⟩<TAB>esperado» por línea. El resultado tiene
// «máquina<TAB>entrada<TAB>resultado<TAB>pasos».

import automata.Automaton;
import automata.Configuration;
import automata.turing.TMConfiguration;
import automata.turing.TMSimulator;
import file.XMLCodec;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.List;

public class ResultadosMTUJFLAP {
    public static void main(String[] args) throws Exception {
        if (args.length < 3) {
            System.err.println("Uso: ResultadosMTUJFLAP mtu.jff codificaciones.txt resultados.txt [limite]");
            System.exit(2);
        }
        int limite = args.length > 3 ? Integer.parseInt(args[3]) : 3_000_000;
        Automaton mtu = (Automaton) new XMLCodec().decode(new File(args[0]), null);
        List<String> lineas = Files.readAllLines(new File(args[1]).toPath(), StandardCharsets.UTF_8);
        List<String> salida = new ArrayList<>();
        salida.add("# Resultados de JFLAP 7.1 (TMSimulator) de la MTU " + new File(args[0]).getName());
        salida.add("# Límite de pasos: " + limite + ". Columnas: máquina, entrada, resultado, pasos");
        for (String linea : lineas) {
            if (linea.isBlank() || linea.startsWith("#")) continue;
            String[] campos = linea.split("\t");
            String codigo = campos[2].replace(" ", "");
            TMSimulator simulador = new TMSimulator(mtu);
            String[] cintas = new String[] {codigo, "", "", ""};
            Configuration actual = simulador.getInitialConfigurations(cintas)[0];
            int pasos = 0;
            String resultado = null;
            while (resultado == null) {
                List<?> siguientes = simulador.stepConfiguration(actual);
                boolean detenida = siguientes.isEmpty() || ((TMConfiguration) siguientes.get(0)).isHalted();
                if (detenida) {
                    resultado = mtu.isFinalState(actual.getCurrentState()) ? "acepta" : "rechaza";
                } else if (pasos >= limite) {
                    resultado = "limite";
                } else {
                    actual = (Configuration) siguientes.get(0);
                    pasos++;
                }
            }
            salida.add(campos[0] + "\t" + campos[1] + "\t" + resultado + "\t" + pasos);
            System.out.println(campos[0] + " " + campos[1] + ": " + resultado + " (" + pasos + " pasos)");
        }
        Files.write(new File(args[2]).toPath(), salida, StandardCharsets.UTF_8);
        System.exit(0);
    }
}
