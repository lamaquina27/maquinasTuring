# Canal binario con máquinas de Turing

Dos terminales que se pasan una señal binaria por un socket. El emisor la
**modula** con un oscilador, el canal le mete **ruido**, y el receptor lo
**filtra** y la **desmodula** hasta recuperar la señal original.

Todo el procesamiento lo hacen máquinas de Turing: no hay operaciones sobre
bits en Python, solo tablas de transición y una cinta.

```
EMISOR                        CANAL                 RECEPTOR
señal → oscilador → modular → ruido  ── socket ──→  filtrar → desmodular → señal
```

## Las cuatro máquinas

| Máquina | Qué hace |
|---|---|
| **Oscilador** | Un LFSR de 4 bits que genera la portadora. El registro vive en los estados (`r0000`…`r1111`), no en la cinta. |
| **Modulador** | Suma módulo 2 (XOR) la señal con la portadora. Es involutivo: la misma máquina modula y desmodula. |
| **Ruido** | Ensucia los bordes de la trama con símbolos `2345`. Es la única que recorre la cinta en los dos sentidos. |
| **Filtro** | Borra de la cinta todo lo que no sea `0` o `1`. |

Emisor y receptor comparten la semilla `1010`, así que los dos generan la
misma portadora sin negociar nada.

## Requisitos

- Python 3.7 o superior
- `matplotlib` — solo para `visualizar.py`

```bash
pip install matplotlib
```

## Cómo ejecutarlo

### Opción 1 — ver el paso a paso (lo más fácil)

No necesita sockets ni dos terminales:

```bash
python visualizar.py              # señal por defecto 10110010
python visualizar.py 1011         # cualquier señal binaria
```

Imprime la traza de cada máquina (una fila por paso, los corchetes marcan
dónde está la cabeza) y genera `traza_maquinas.png` con las cuadrículas.

```
   paso  estado    0  1  2  3  4  5  6  7  8
      0  r1010   [0] 0  0  0  0  0  0  0  _
      1  r1101    0 [0] 0  0  0  0  0  0  _
      2  r1110    0  1 [0] 0  0  0  0  0  _
```

### Opción 2 — las dos terminales

Hacen falta **dos consolas**. El receptor va primero, porque es quien abre el
puerto:

```bash
# terminal 1
python receptor.py
```

```bash
# terminal 2
python emisor.py
```

En el emisor escribe una señal binaria y pulsa Enter. Línea vacía para salir.

```
> 10110010
  señal     : 10110010
  oscilador : 01011110
  modulada  : 11101100
  con ruido : 4431110110053
```

Y en el receptor aparece el camino de vuelta:

```
[receptor] recibida    : 4431110110053
           filtrada    : 11101100
           oscilador   : 01011110
           desmodulada : 10110010
```

Se comunican por `127.0.0.1:5000`. Si el puerto está ocupado, cámbialo en la
línea `HOST, PUERTO` de los dos archivos.

## Archivos

| Archivo | Contenido |
|---|---|
| `maquina_turing.py` | La cinta, la máquina y las tablas de transición de las cuatro máquinas |
| `emisor.py` | Terminal 1: lee la señal, la modula y la envía |
| `receptor.py` | Terminal 2: recibe, filtra y desmodula |
| `visualizar.py` | Ejecuta una prueba completa y grafica el paso a paso |
| `pruebas.py` | Banco de pruebas — **no arranca ahora mismo**: importa `ensuciar`, pero la función se llama `ruido` |

## Notas

- El receptor atiende **una sola conexión** y termina cuando el emisor cierra.
  Para otra ronda hay que relanzarlo.
- Si llega una trama con símbolos que no sean `0`, `1` o `2345`, el receptor
  se cae: no captura el `ValueError` de la máquina.
- Lo que viaja por el socket **no es binario puro**: el ruido mete símbolos
  `2345` en la trama.
