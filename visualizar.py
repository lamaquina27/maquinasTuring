

import random
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from maquina_turing import (BLANCO, SEMILLA, Turing, tarjetas_filtros,
                            tarjetas_maquinas, tarjetas_oscilador,
                            tarjetas_ruido)

SALIDA = "traza_maquinas.png"
LIMITE_PASOS = 5000        
SUPERFICIE = "#fcfcfb"
C_BIT0 = "#86b6ef"
C_BIT1 = "#1c5cab"
C_RUIDO = "#eb6834"
C_REJILLA = "#e1e0d9"
TINTA = "#0b0b0b"
TINTA_2 = "#52514e"
TINTA_3 = "#898781"


def color_de(simbolo):
    if simbolo == "0":
        return C_BIT0
    if simbolo == "1":
        return C_BIT1
    return C_RUIDO



def trazar(cinta, qi, transiciones):
  
    mt = Turing(cinta=cinta, qi=qi, qf=["qf"], transiciones=transiciones)
    fotos = []
    while not mt.final():
        fotos.append((mt.estado_actual, mt.cabeza, dict(mt.cinta.cinta)))
        if len(fotos) > LIMITE_PASOS:
            raise RuntimeError(f"la máquina no se detuvo en {LIMITE_PASOS} pasos")
        mt.paso()
    fotos.append((mt.estado_actual, mt.cabeza, dict(mt.cinta.cinta)))
    return fotos, mt.obtener_cinta()


def rango(fotos):
    lo = min(min(c) if c else 0 for _, _, c in fotos)
    hi = max(max(c) if c else 0 for _, _, c in fotos)
    lo = min(lo, min(cab for _, cab, _ in fotos))
    hi = max(hi, max(cab for _, cab, _ in fotos))
    return lo, hi


class Etapa:
    def __init__(self, titulo, subtitulo, entrada, qi, transiciones, limpieza):
        self.titulo = titulo
        self.subtitulo = subtitulo
        self.entrada = entrada
        self.fotos, cruda = trazar(entrada, qi, transiciones)
        self.salida = limpieza(cruda)
        self.lo, self.hi = rango(self.fotos)


def sin_blancos(cadena):
    return cadena.replace(BLANCO, "")


def bordes(cadena):
    return cadena.strip(BLANCO)


def tal_cual(cadena):
    return cadena

def construir_etapas(señal):
    n = len(señal)
    tarjetas_del_canal = tarjetas_ruido()   

    osc = Etapa("1. OSCILADOR", f"LFSR de 4 bits, semilla {SEMILLA} — genera la portadora",
                "0" * n, f"r{SEMILLA}", tarjetas_oscilador(), bordes)

    mod = Etapa("2. MODULADOR  (emisor)", "suma módulo 2 de la señal con la portadora",
                señal, "f0", tarjetas_maquinas(osc.salida), bordes)

    rui = Etapa("3. RUIDO  (canal)", "añade símbolos no binarios en los dos bordes",
                mod.salida, "g", tarjetas_del_canal, tal_cual)

    fil = Etapa("4. FILTRO  (receptor)", "borra todo lo que no sea 0 o 1",
                rui.salida, "t", tarjetas_filtros(), sin_blancos)

    osc2 = Etapa("5. OSCILADOR  (receptor)", "misma semilla, luego misma portadora",
                 "0" * len(fil.salida), f"r{SEMILLA}", tarjetas_oscilador(), bordes)

    dem = Etapa("6. DESMODULADOR  (receptor)", "vuelve a sumar: recupera la señal",
                fil.salida, "f0", tarjetas_maquinas(osc2.salida), bordes)

    return [osc, mod, rui, fil, osc2, dem]


def imprimir_etapa(etapa):
    print(f"\n{etapa.titulo}")
    print(f"   {etapa.subtitulo}")
    print(f"   entra: {etapa.entrada or '(vacío)'}")

    lo, hi = etapa.lo, etapa.hi
    encabezado = "".join(f"{i:>3}" for i in range(lo, hi + 1))
    print(f"\n   {'paso':>4}  {'estado':<7} {encabezado}")

    for numero, (estado, cabeza, cinta) in enumerate(etapa.fotos):
        celdas = "".join(
            f"[{cinta.get(i, BLANCO)}]" if i == cabeza else f" {cinta.get(i, BLANCO)} "
            for i in range(lo, hi + 1)
        )
        print(f"   {numero:>4}  {estado:<7} {celdas}")

    print(f"\n   sale : {etapa.salida or '(vacío)'}   ({len(etapa.fotos) - 1} pasos)")



MARGEN_ESTADO = 5.5    
SEPARACION = 5.0       
CABECERA = 4.5         
CELDA_PULGADAS = 0.17


def dibujar_panel(ax, etapa, xcol, y0):
    lo, hi = etapa.lo, etapa.hi
    x0 = xcol + MARGEN_ESTADO      # dónde cae la celda 0 de la cinta

    ax.text(xcol, y0 - 3.0, etapa.titulo, ha="left", va="baseline",
            fontsize=9, color=TINTA, weight="bold")
    ax.text(xcol, y0 - 1.9, etapa.subtitulo, ha="left", va="baseline",
            fontsize=6.8, color=TINTA_2)
    ax.text(xcol, y0 - 0.9, f"{etapa.entrada or '∅'}  →  {etapa.salida or '∅'}",
            ha="left", va="baseline", fontsize=6.8, color=TINTA_2,
            family="monospace")

    for i in range(lo, hi + 1):        # índices de la cinta
        ax.text(x0 + i - lo + 0.5, y0 - 0.25, str(i), ha="center", va="baseline",
                fontsize=5, color=TINTA_3)

    for fila, (estado, cabeza, cinta) in enumerate(etapa.fotos):
        y = y0 + fila
        for i in range(lo, hi + 1):
            simbolo = cinta.get(i, BLANCO)
            x = x0 + i - lo
            if simbolo == BLANCO:
                ax.add_patch(Rectangle((x + 0.06, y + 0.06), 0.88, 0.88,
                                       facecolor=SUPERFICIE, edgecolor=C_REJILLA,
                                       linewidth=0.35))
            else:
                ax.add_patch(Rectangle((x + 0.06, y + 0.06), 0.88, 0.88,
                                       facecolor=color_de(simbolo), edgecolor="none"))
                ax.text(x + 0.5, y + 0.52, simbolo, ha="center", va="center",
                        fontsize=6, color="#ffffff" if simbolo == "1" else TINTA)

        # anillo: la celda que la cabeza está leyendo en este paso
        ax.add_patch(Rectangle((x0 + cabeza - lo + 0.06, y + 0.06), 0.88, 0.88,
                               facecolor="none", edgecolor=TINTA, linewidth=1.3))
        ax.text(x0 - 0.5, y + 0.52, estado, ha="right", va="center", fontsize=5.5,
                color=TINTA_2, family="monospace")


def dibujar_leyenda(ax, x, y):
    claves = [("bit 0", C_BIT0), ("bit 1", C_BIT1), ("ruido (2-5)", C_RUIDO)]
    for etiqueta, color in claves:
        ax.add_patch(Rectangle((x, y), 0.9, 0.9, facecolor=color, edgecolor="none"))
        ax.text(x + 1.3, y + 0.5, etiqueta, ha="left", va="center",
                fontsize=6.5, color=TINTA_2)
        x += 1.5 + len(etiqueta) * 0.42

    ax.add_patch(Rectangle((x, y), 0.9, 0.9, facecolor=SUPERFICIE,
                           edgecolor=C_REJILLA, linewidth=0.7))
    ax.text(x + 1.3, y + 0.5, "celda vacía", ha="left", va="center",
            fontsize=6.5, color=TINTA_2)
    x += 1.5 + len("celda vacía") * 0.42

    ax.add_patch(Rectangle((x, y), 0.9, 0.9, facecolor="none",
                           edgecolor=TINTA, linewidth=1.3))
    ax.text(x + 1.3, y + 0.5, "cabeza", ha="left", va="center",
            fontsize=6.5, color=TINTA_2)


def graficar(etapas, señal, recuperada, ruta):
    columnas = [("EMISOR  +  CANAL", etapas[:3]), ("RECEPTOR", etapas[3:])]
    ancho_col = max(e.hi - e.lo + 1 for e in etapas) + MARGEN_ESTADO + 2.0

    alto = CABECERA + max(
        sum(len(e.fotos) + SEPARACION for e in grupo) for _, grupo in columnas
    )
    ancho = ancho_col * len(columnas)

    izq, der = -1.0, ancho - 1.0
    arriba, abajo = -8.0, alto - 1.5

    fig = plt.figure(figsize=((der - izq) * CELDA_PULGADAS,
                              (abajo - arriba) * CELDA_PULGADAS))
    fig.patch.set_facecolor(SUPERFICIE)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(SUPERFICIE)
    ax.set_xlim(izq, der)
    ax.set_ylim(abajo, arriba)            
    ax.set_aspect("equal")
    ax.axis("off")

    ok = señal == recuperada
    ax.text(0, -6.3, "Recorrido de la señal por cada máquina de Turing",
            ha="left", va="baseline", fontsize=12.5, color=TINTA)
    ax.text(0, -5.0,
            f"enviada {señal}   →   recuperada {recuperada}   "
            f"({'idénticas' if ok else 'NO COINCIDEN'})",
            ha="left", va="baseline", fontsize=7.5,
            color=TINTA_2 if ok else C_RUIDO, family="monospace")
    dibujar_leyenda(ax, 0, -4.1)

    for indice, (rotulo, grupo) in enumerate(columnas):
        xcol = indice * ancho_col
        y = CABECERA
        ax.text(xcol, -1.5, rotulo, ha="left", va="baseline",
                fontsize=7, color=TINTA_2, weight="bold")
        for etapa in grupo:
            dibujar_panel(ax, etapa, xcol, y)
            y += len(etapa.fotos) + SEPARACION

    fig.savefig(ruta, dpi=170, facecolor=SUPERFICIE)
    plt.close(fig)



def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")   

    señal = sys.argv[1] if len(sys.argv) > 1 else "10110010"
    if set(señal) - set("01"):
        print("la señal solo puede llevar 0 y 1")
        return 1

    random.seed(7)   
    etapas = construir_etapas(señal)
    recuperada = etapas[-1].salida

    print("=" * 72)
    print(f"PRUEBA DEL CANAL   señal = {señal}   semilla = {SEMILLA}")
    print("=" * 72)
    print("\nCada fila es un paso. Los corchetes [ ] marcan la celda que la")
    print("cabeza está leyendo. La columna 'estado' es el estado de la máquina.")

    for etapa in etapas:
        imprimir_etapa(etapa)

    print("\n" + "=" * 72)
    print(f"enviada    : {señal}")
    print(f"recuperada : {recuperada}")
    print(f"resultado  : {'OK, idénticas' if señal == recuperada else 'FALLA, no coinciden'}")
    total = sum(len(e.fotos) - 1 for e in etapas)
    print(f"pasos totales de todas las máquinas: {total}")

    graficar(etapas, señal, recuperada, SALIDA)
    print(f"gráfico    : {SALIDA}")
    print("=" * 72)
    return 0 if señal == recuperada else 1


if __name__ == "__main__":
    raise SystemExit(main())
