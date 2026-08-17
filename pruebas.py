
import random

from maquina_turing import (PATRON_FILTRO, SEMILLA, ruido, filtrar,
                            modular, oscilador)

LONGITUDES = [1, 2, 8, 10, 15, 16, 20, 32, 64, 100]


def ok(condicion):
    return "OK  " if condicion else "FALLA"


def señal_aleatoria(n):
    """Solo para generar casos de prueba, no es parte del canal."""
    return "".join(random.choice("01") for _ in range(n))


def prueba_oscilador():
    print("\n1. OSCILADOR")
    print("   determinista :", ok(oscilador(20) == oscilador(20)))
    print("   semillas distintas dan secuencias distintas :",
          ok(oscilador(20, "1010") != oscilador(20, "0110")))
    s = oscilador(30)
    print("   periodo 15   :", ok(s[:15] == s[15:30]), "->", s[:15])
    print("   ejemplo n=8  :", oscilador(8))


def prueba_ida_y_vuelta():
    print("\n2. MODULAR + DESMODULAR (sin ruido)")
    for n in LONGITUDES:
        señal = señal_aleatoria(n)
        osc = oscilador(n)
        mod = modular(señal, osc)
        dem = modular(mod, osc)
        print(f"   n={n:4d}  {ok(dem == señal)}  "
              f"cambió el {100 * sum(a != b for a, b in zip(señal, mod)) // max(n, 1):3d}% de los bits")


def prueba_filtro():
    print("\n3. FILTRO")
    casos = ["1031201", "2345", "", "0101", "20304050"]
    for caso in casos:
        limpio = filtrar(caso)
        esperado = "".join(c for c in caso if c in "01")
        print(f"   {caso!r:12} -> {limpio!r:10} {ok(limpio == esperado)}")


def prueba_canal_completo():
    print("\n4. CANAL COMPLETO (con ruido en los bordes)")
    for n in LONGITUDES:
        señal = señal_aleatoria(n)
        osc = oscilador(n)
        enviado = ruido(modular(señal, osc))
        limpio = filtrar(enviado)
        recibido = modular(limpio, oscilador(len(limpio)))
        print(f"   n={n:4d}  {ok(recibido == señal)}  "
              f"viajaron {len(enviado)} símbolos, llegaron {len(limpio)} bits, "
              f"sin pérdida: {ok(len(limpio) == n)}")


def prueba_desincronizacion():
    print("\n6. SEMILLAS DISTINTAS (debe fallar: así se demuestra la sincronía)")
    señal = señal_aleatoria(20)
    mod = modular(señal, oscilador(20, "1010"))
    mal = modular(mod, oscilador(20, "0110"))
    print(f"   enviada  : {señal}")
    print(f"   recibida : {mal}")
    print("   se corrompió :", ok(mal != señal))


if __name__ == "__main__":
    random.seed(7)   # para que las pruebas sean repetibles
    print(f"SEMILLA = {SEMILLA}   RUIDO = {PATRON_FILTRO}")
    prueba_oscilador()
    prueba_ida_y_vuelta()
    prueba_filtro()
    prueba_canal_completo()
    prueba_desincronizacion()