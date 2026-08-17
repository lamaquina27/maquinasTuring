import random
BLANCO = "_"
PATRON_FILTRO = "2345"
SEMILLA = "1010"


class Cinta:
    def __init__(self, cinta_string="", blanco=BLANCO):
        self.blanco = blanco
        self.cinta = dict(enumerate(cinta_string))

    def obtener_item(self, index):
        return self.cinta.get(index, self.blanco)

    def actualizar_item(self, index, item):
        self.cinta[index] = item

    def string_completo(self):
        if not self.cinta:
            return ""
        return "".join(self.obtener_item(i)
                       for i in range(min(self.cinta), max(self.cinta) + 1))


class Turing:
    def __init__(self, cinta="", qi="", qf=None, transiciones=None, blanco=BLANCO):
        self.blanco = blanco
        self.cinta = Cinta(cinta, blanco)
        self.cabeza = 0
        self.estado_actual = qi
        self.transiciones = transiciones or {}
        self.qf = set(qf or [])
        self.pasos = 0

    def obtener_cinta(self):
        return self.cinta.string_completo()

    def final(self):
        return self.estado_actual in self.qf

    def paso(self):
        simbolo = self.cinta.obtener_item(self.cabeza)
        clave = (self.estado_actual, simbolo)
        if clave not in self.transiciones:
            raise ValueError(f"No hay tarjeta para {clave}")
        direccion, escribir, estado_nuevo = self.transiciones[clave]
        self.cinta.actualizar_item(self.cabeza, escribir)
        if direccion == "R":
            self.cabeza += 1
        elif direccion == "L":
            self.cabeza -= 1
        self.estado_actual = estado_nuevo
        self.pasos += 1

    def ejecutar(self, traza=False):
        while not self.final():
            if traza:
                print(f"  {self.estado_actual}  cabeza={self.cabeza}  {self.obtener_cinta()}")
            self.paso()
        return self.obtener_cinta()


def tarjetas_oscilador():
    T = {}
    for i in range(16):
        reg = f"{i:04b}"
        salida = reg[3]
        realimentacion = str(int(reg[3]) ^ int(reg[2]))
        siguiente = realimentacion + reg[:3]
        T[(f"r{reg}", "0")] = ("R", salida, f"r{siguiente}")
        T[(f"r{reg}", BLANCO)] = ("N", BLANCO, "qf")
    return T


def tarjetas_maquinas(patron):
    T = {}
    n = len(patron)
    for i, bit_osc in enumerate(patron):
        actual = f"f{i}"
        siguiente = f"f{(i + 1) % n}"
        for bit in "01":
            suma = str((int(bit) + int(bit_osc)) % 2)
            T[(actual, bit)] = ("R", suma, siguiente)
        T[(actual, BLANCO)] = ("N", BLANCO, "qf")
    return T


def tarjetas_filtros():
    T = {}
    for simbolo in "01":
        T[("t", simbolo)] = ("R", simbolo, "t")
    for simbolo in PATRON_FILTRO:
        T[("t", simbolo)] = ("R", BLANCO, "t")
    T[("t", BLANCO)] = ("N", BLANCO, "qf")
    return T

def tarjetas_ruido():
    izq = "".join(random.choice(PATRON_FILTRO) for _ in range(random.randint(1, 5)))
    der = "".join(random.choice(PATRON_FILTRO) for _ in range(random.randint(1, 5)))
    T = {}

    for simbolo in "01":                                       
        T[("g", simbolo)] = ("R", simbolo, "g")
    T[("g", BLANCO)] = ("N", BLANCO, "d0")

    for i, simbolo in enumerate(der):                          
        if i < len(der) - 1:
            T[(f"d{i}", BLANCO)] = ("R", simbolo, f"d{i + 1}")
        else:
            T[(f"d{i}", BLANCO)] = ("L", simbolo, "v")

    for simbolo in "01" + PATRON_FILTRO:                      
        T[("v", simbolo)] = ("L", simbolo, "v")
    T[("v", BLANCO)] = ("N", BLANCO, "i0")

    for i, simbolo in enumerate(izq):                          
        if i < len(izq) - 1:
            T[(f"i{i}", BLANCO)] = ("L", simbolo, f"i{i + 1}")
        else:
            T[(f"i{i}", BLANCO)] = ("N", simbolo, "qf")
    return T


def ruido(senal):
    mt = Turing(cinta=senal, qi="g", qf=["qf"],
                transiciones=tarjetas_ruido())
    mt.ejecutar()
    return mt.obtener_cinta()
def oscilador(n, semilla=SEMILLA):
    mt = Turing(cinta="0" * n, qi=f"r{semilla}", qf=["qf"],
                transiciones=tarjetas_oscilador())
    mt.ejecutar()
    return mt.obtener_cinta().strip(BLANCO)


def modular(bits, osc):
    mt = Turing(cinta=bits, qi="f0", qf=["qf"],
                transiciones=tarjetas_maquinas(osc))
    mt.ejecutar()
    return mt.obtener_cinta().strip(BLANCO)


def filtrar(bits):
    mt = Turing(cinta=bits, qi="t", qf=["qf"],
                transiciones=tarjetas_filtros())
    mt.ejecutar()
    return mt.obtener_cinta().replace(BLANCO, "")