#emisor

import socket

from maquina_turing import SEMILLA, ruido, modular, oscilador

HOST, PUERTO = "127.0.0.1", 5000


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cliente:
        cliente.connect((HOST, PUERTO))
        print(f"[emisor] conectado. Semilla del oscilador = {SEMILLA}")
        print("Escribe una señal binaria (línea vacía para salir).")

        while True:
            señal = input("> ").strip()
            if not señal:
                break
            if set(señal) - set("01"):
                print("  solo se admiten 0 y 1")
                continue

            osc = oscilador(len(señal))
            modulada = modular(señal, osc)
            trama = ruido(modulada)

            print(f"  señal     : {señal}")
            print(f"  oscilador : {osc}")
            print(f"  modulada  : {modulada}")
            print(f"  con ruido : {trama}")

            cliente.sendall((trama + "\n").encode("ascii"))

    print("[emisor] cerrado")


if __name__ == "__main__":
    main()