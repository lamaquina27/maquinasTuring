
#receptor
import socket

from maquina_turing import SEMILLA, filtrar, modular, oscilador

HOST, PUERTO = "127.0.0.1", 5000


def main():
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, PUERTO))
    servidor.listen(1)
    print(f"[receptor] escuchando en {HOST}:{PUERTO}. Semilla = {SEMILLA}")

    try:
        conexion, _ = servidor.accept()
        with conexion:
            buffer = ""
            while True:
                datos = conexion.recv(4096)
                if not datos:
                    break
                buffer += datos.decode("ascii")
                while "\n" in buffer:
                    trama, buffer = buffer.split("\n", 1)
                    if trama.strip():
                        procesar(trama.strip())
    except KeyboardInterrupt:
        pass
    finally:
        servidor.close()
        print("\n[receptor] cerrado")


def procesar(trama):
    limpia = filtrar(trama)
    osc = oscilador(len(limpia))
    señal = modular(limpia, osc)

    print(f"\n[receptor] recibida    : {trama}")
    print(f"           filtrada    : {limpia}")
    print(f"           oscilador   : {osc}")
    print(f"           desmodulada : {señal}")


if __name__ == "__main__":
    main()