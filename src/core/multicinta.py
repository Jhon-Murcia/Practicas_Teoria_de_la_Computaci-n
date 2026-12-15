"""Máquinas de Turing de varias cintas (Práctica 9).

Amplía el simulador de la Práctica 8 a k cintas, cada una con su cabeza:

* δ(q, X1…Xk) = (p, Y1…Yk, D1…Dk): lee un símbolo en cada cinta, escribe uno en
  cada cinta y mueve cada cabeza a la izquierda (L), a la derecha (R) o la deja
  en su lugar (S), como en Hopcroft, Motwani y Ullman (2007, sec. 8.4.1).
* La entrada se escribe en la cinta 1; las demás empiezan en blanco. Todas las
  cabezas empiezan en la posición 0.
* Se detiene si no hay transición; acepta si se detiene en un estado de
  aceptación. Con el límite de pasos, el resultado puede ser **inconcluso**.

Una máquina universal da cientos de miles de pasos, así que no se guarda una
foto de las cintas en cada paso: se guardan las transiciones aplicadas y una
foto completa cada ``CADA`` pasos, y cualquier paso se reconstruye desde la
foto anterior.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from core.turing import ACEPTA, BLANCO, INCONCLUSO, RECHAZA

QUIETO, IZQUIERDA, DERECHA = "S", "L", "R"
MOVIMIENTOS = (IZQUIERDA, DERECHA, QUIETO)
CADA = 512


class ErrorMulticinta(ValueError):
    """Definición inválida de una máquina de varias cintas."""


@dataclass(frozen=True)
class TransicionK:
    origen: str
    lee: tuple[str, ...]
    destino: str
    escribe: tuple[str, ...]
    mueve: tuple[str, ...]

    def texto(self) -> str:
        return (f"{self.origen}, ({', '.join(self.lee)}) > {self.destino}, ({', '.join(self.escribe)}), "
                f"({', '.join(self.mueve)})")


@dataclass
class MaquinaMulticinta:
    cintas: int
    estados: list[str] = field(default_factory=list)
    alfabeto_entrada: list[str] = field(default_factory=list)
    alfabeto_cinta: list[str] = field(default_factory=list)
    blanco: str = BLANCO
    inicial: Optional[str] = None
    aceptacion: set[str] = field(default_factory=set)
    transiciones: dict[tuple[str, tuple[str, ...]], TransicionK] = field(default_factory=dict)
    nombre: str = "Máquina de varias cintas"
    descripcion: str = ""
    fases: dict[str, str] = field(default_factory=dict)      # explicación de cada estado (opcional)

    def agregar(self, t: TransicionK) -> None:
        if not (len(t.lee) == len(t.escribe) == len(t.mueve) == self.cintas):
            raise ErrorMulticinta(f"La transición {t.texto()} no tiene {self.cintas} símbolos y movimientos.")
        clave = (t.origen, t.lee)
        if clave in self.transiciones and self.transiciones[clave] != t:
            raise ErrorMulticinta(f"Hay dos transiciones para ({t.origen}, {', '.join(t.lee)}): la máquina debe "
                                  "ser determinista.")
        self.transiciones[clave] = t
        for q in (t.origen, t.destino):
            if q not in self.estados:
                self.estados.append(q)

    def validar(self) -> None:
        if self.cintas < 1:
            raise ErrorMulticinta("La máquina debe tener al menos una cinta.")
        if self.inicial not in self.estados:
            raise ErrorMulticinta("Falta el estado inicial o no está entre los estados.")
        if self.blanco in self.alfabeto_entrada:
            raise ErrorMulticinta(f"El blanco {self.blanco} no puede pertenecer al alfabeto de entrada.")
        gamma = set(self.alfabeto_cinta)
        for t in self.transiciones.values():
            for s in t.lee + t.escribe:
                if s not in gamma:
                    raise ErrorMulticinta(f"En {t.texto()} el símbolo {s} no pertenece al alfabeto de cinta.")
            if any(d not in MOVIMIENTOS for d in t.mueve):
                raise ErrorMulticinta(f"En {t.texto()} los movimientos deben ser L, R o S.")


# ---------------------------------------------------------------------------
# Simulación
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CintaK:
    celdas: tuple[str, ...]
    cabeza: int          # índice dentro de celdas
    origen: int          # posición absoluta de celdas[0]

    @property
    def posicion(self) -> int:
        """Posición absoluta de la cabeza (la entrada empieza en 0)."""
        return self.origen + self.cabeza

    def contenido(self, blanco: str) -> str:
        return "".join(self.celdas).strip(blanco)

    def ventana(self, blanco: str, radio: int = 24) -> tuple[str, int]:
        """Un trozo de la cinta alrededor de la cabeza y el índice de la cabeza dentro de él."""
        izq = max(0, self.cabeza - radio)
        der = min(len(self.celdas), self.cabeza + radio + 1)
        return "".join(self.celdas[izq:der]), self.cabeza - izq


@dataclass(frozen=True)
class ConfiguracionK:
    paso: int
    estado: str
    cintas: tuple[CintaK, ...]
    transicion: Optional[TransicionK]


class _Cintas:
    """Las cintas mutables durante la simulación."""

    def __init__(self, entrada: str, k: int, blanco: str):
        self.blanco = blanco
        self.celdas = [list(entrada) or [blanco]] + [[blanco] for _ in range(k - 1)]
        self.cabezas = [0] * k
        self.origenes = [0] * k

    def leer(self) -> tuple[str, ...]:
        return tuple(c[h] for c, h in zip(self.celdas, self.cabezas))

    def aplicar(self, t: TransicionK) -> None:
        for i, (s, d) in enumerate(zip(t.escribe, t.mueve)):
            celdas = self.celdas[i]
            celdas[self.cabezas[i]] = s
            if d == DERECHA:
                self.cabezas[i] += 1
                if self.cabezas[i] == len(celdas):
                    celdas.append(self.blanco)
            elif d == IZQUIERDA:
                if self.cabezas[i] == 0:
                    celdas.insert(0, self.blanco)
                    self.origenes[i] -= 1
                else:
                    self.cabezas[i] -= 1

    def foto(self) -> tuple[CintaK, ...]:
        return tuple(CintaK(tuple(c), h, o) for c, h, o in zip(self.celdas, self.cabezas, self.origenes))

    @classmethod
    def desde(cls, foto: tuple[CintaK, ...], blanco: str) -> "_Cintas":
        c = cls("", len(foto), blanco)
        c.celdas = [list(x.celdas) for x in foto]
        c.cabezas = [x.cabeza for x in foto]
        c.origenes = [x.origen for x in foto]
        return c


@dataclass
class ResultadoK:
    maquina: MaquinaMulticinta
    cadena: str
    resultado: str
    aplicadas: list[TransicionK]
    fotos: dict[int, tuple[str, tuple[CintaK, ...]]]      # paso → (estado, cintas)
    final: ConfiguracionK

    @property
    def numero_pasos(self) -> int:
        return len(self.aplicadas)

    def configuracion(self, paso: int) -> ConfiguracionK:
        """Reconstruye el paso pedido desde la foto anterior."""
        paso = max(0, min(paso, self.numero_pasos))
        if paso == self.numero_pasos:
            return self.final
        base = paso - paso % CADA
        estado, foto = self.fotos[base]
        cintas = _Cintas.desde(foto, self.maquina.blanco)
        for t in self.aplicadas[base:paso]:
            cintas.aplicar(t)
            estado = t.destino
        return ConfiguracionK(paso, estado, cintas.foto(), self.aplicadas[paso - 1] if paso else None)


def simular_k(m: MaquinaMulticinta, cadena: str, limite: int = 1_000_000) -> ResultadoK:
    m.validar()
    w = "" if cadena.strip() in ("λ", "lambda", "ε") else cadena
    cintas = _Cintas(w, m.cintas, m.blanco)
    estado = m.inicial
    aplicadas: list[TransicionK] = []
    fotos = {0: (estado, cintas.foto())}
    resultado = None
    while resultado is None:
        t = m.transiciones.get((estado, cintas.leer()))
        if t is None:
            resultado = ACEPTA if estado in m.aceptacion else RECHAZA
        elif len(aplicadas) >= limite:
            resultado = INCONCLUSO
        else:
            cintas.aplicar(t)
            estado = t.destino
            aplicadas.append(t)
            if len(aplicadas) % CADA == 0:
                fotos[len(aplicadas)] = (estado, cintas.foto())
    final = ConfiguracionK(len(aplicadas), estado, cintas.foto(), aplicadas[-1] if aplicadas else None)
    return ResultadoK(m, w, resultado, aplicadas, fotos, final)
