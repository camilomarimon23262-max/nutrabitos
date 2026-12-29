"""Obstáculos de los niveles: semáforos, carros, charcos, carritos, piso mojado y cajas sorpresa."""
import random

import pygame

import sprites
from config import ANCHO, TILE, ROJO

CICLO_SEMAFORO = 8.0       # 4 s en verde para el peatón y 4 s en rojo


class Obstaculo:
    def __init__(self, nombre, rect, props=None, mult=1.0):
        self.nombre = nombre
        self.rect = pygame.Rect(rect)
        self.props = props or {}
        self.mult = mult
        self.dentro = False
        self.activo = True

    def actualizar(self, dt, nivel):
        pass

    def revisar(self, jugador, nivel):
        """Llama a afectar() cuando el jugador toca el obstáculo."""
        tocando = self.activo and self.rect.colliderect(jugador.rect)
        if tocando:
            self.afectar(jugador, nivel, entrando=not self.dentro)
        # se vuelve a revisar porque afectar() pudo mover al jugador
        self.dentro = self.activo and self.rect.colliderect(jugador.rect)

    def afectar(self, jugador, nivel, entrando):
        pass

    def dibujar_fondo(self, superficie, t):
        """Se dibuja debajo de los personajes."""

    def dibujar(self, superficie, t):
        """Se dibuja encima de los personajes."""


class Semaforo(Obstaculo):
    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        self.t = float(self.props.get("desfase", 0))

    @property
    def verde(self):
        return (self.t % CICLO_SEMAFORO) < CICLO_SEMAFORO / 2

    def actualizar(self, dt, nivel):
        self.t += dt

    def afectar(self, jugador, nivel, entrando):
        if entrando and not self.verde:
            jugador.golpear(15)
            jugador.ir_a(jugador.pos_antes_cruce)
            self.dentro = False
            nivel.aviso("¡Semáforo en rojo! Espera el verde para cruzar", ROJO)
            nivel.flotar("-15", ROJO, jugador.rect.center)
            nivel.sonido("dano")

    def dibujar_fondo(self, superficie, t):
        velo = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        velo.fill((76, 175, 80, 70) if self.verde else (229, 57, 53, 70))
        superficie.blit(velo, self.rect.topleft)

    def dibujar(self, superficie, t):
        x, y = self.rect.right + 2, self.rect.y - 30
        pygame.draw.rect(superficie, (60, 60, 60), (x + 5, y + 20, 4, 12))
        pygame.draw.rect(superficie, (33, 33, 33), (x, y, 14, 24), border_radius=4)
        rojo = (229, 57, 53) if not self.verde else (90, 30, 30)
        verde = (102, 255, 102) if self.verde else (30, 70, 30)
        pygame.draw.circle(superficie, rojo, (x + 7, y + 6), 4)
        pygame.draw.circle(superficie, verde, (x + 7, y + 17), 4)
        restante = CICLO_SEMAFORO / 2 - (self.t % (CICLO_SEMAFORO / 2))
        if restante < 1.5 and int(restante * 6) % 2 == 0:       # parpadea antes de cambiar
            pygame.draw.rect(superficie, (255, 235, 59), (x - 1, y - 1, 16, 26), 1, border_radius=4)


class Carro(Obstaculo):
    COLORES = [(229, 57, 53), (30, 136, 229), (253, 216, 53), (142, 36, 170), (0, 137, 123), (255, 112, 67)]

    def __init__(self, nombre, rect, props=None, mult=1.0):
        super().__init__(nombre, rect, props, mult)
        self.direccion = int(self.props.get("direccion", 1))
        self.vel = float(self.props.get("velocidad", 120)) * mult
        self.rect = pygame.Rect(rect.x, rect.y + 4, 56, 24)
        self.px = float(self.rect.x)
        self.color = random.choice(self.COLORES)

    def actualizar(self, dt, nivel):
        nuevo_x = self.px + self.direccion * self.vel * dt
        siguiente = self.rect.copy()
        siguiente.x = int(nuevo_x)
        # se detiene antes de la cebra si el semáforo está en verde para el peatón
        for s in nivel.semaforos:
            if s.verde and siguiente.colliderect(s.rect) and not self.rect.colliderect(s.rect):
                return
        # no se choca con el carro de adelante
        for otro in nivel.carros:
            if otro is not self and otro.direccion == self.direccion and otro.rect.y == self.rect.y:
                if siguiente.colliderect(otro.rect.inflate(16, 0)) and \
                        (otro.rect.x - self.rect.x) * self.direccion > 0:
                    return
        self.px = nuevo_x
        if self.direccion > 0 and self.px > ANCHO:
            self.px = -self.rect.width
        elif self.direccion < 0 and self.px < -self.rect.width:
            self.px = ANCHO
        self.rect.x = int(self.px)

    def afectar(self, jugador, nivel, entrando):
        if jugador.golpear(20):
            nivel.flotar("-20", ROJO, jugador.rect.center)
            nivel.aviso("¡Cuidado con los carros! Cruza por la cebra", ROJO)
            nivel.sonido("dano")
            arriba = jugador.rect.centery < self.rect.centery
            jugador.empujar(0, -40 if arriba else 40, nivel.muros_actuales())

    def dibujar(self, superficie, t):
        superficie.blit(sprites.obtener("carro", self.direccion, self.color), self.rect.topleft)


class Charco(Obstaculo):
    def afectar(self, jugador, nivel, entrando):
        if entrando and jugador.t_deslizar <= 0:
            jugador.deslizar(1.0)
            nivel.flotar("¡Resbalón!", (121, 85, 72), jugador.rect.center)

    def dibujar_fondo(self, superficie, t):
        superficie.blit(sprites.obtener("charco", self.rect.width, self.rect.height), self.rect.topleft)


class Carrito(Obstaculo):
    def __init__(self, nombre, rect, props=None, mult=1.0):
        super().__init__(nombre, rect, props, mult)
        self.rect = pygame.Rect(0, 0, 28, 28)
        self.rect.center = pygame.Rect(rect).center
        self.vertical = self.props.get("direccion", "h") == "v"
        self.inicio = self.rect.y if self.vertical else self.rect.x
        self.fin = self.inicio + int(self.props.get("rango", 5)) * TILE
        self.pos = float(self.inicio)
        self.dir = 1
        self.vel = 80 * mult

    def actualizar(self, dt, nivel):
        self.pos += self.dir * self.vel * dt
        if self.pos >= self.fin:
            self.pos, self.dir = self.fin, -1
        elif self.pos <= self.inicio:
            self.pos, self.dir = self.inicio, 1
        if self.vertical:
            self.rect.y = int(self.pos)
        else:
            self.rect.x = int(self.pos)

    def afectar(self, jugador, nivel, entrando):
        if jugador.golpear(10):
            nivel.flotar("-10", ROJO, jugador.rect.center)
            nivel.sonido("dano")
            dx = jugador.rect.centerx - self.rect.centerx
            dy = jugador.rect.centery - self.rect.centery
            if abs(dx) > abs(dy):
                jugador.empujar(40 if dx > 0 else -40, 0, nivel.muros_actuales())
            else:
                jugador.empujar(0, 40 if dy > 0 else -40, nivel.muros_actuales())

    def dibujar(self, superficie, t):
        superficie.blit(sprites.obtener("carrito"), (self.rect.x - 2, self.rect.y - 2))


class PisoMojado(Obstaculo):
    def afectar(self, jugador, nivel, entrando):
        jugador.mojado = True

    def dibujar_fondo(self, superficie, t):
        superficie.blit(sprites.obtener("piso_mojado", self.rect.width, self.rect.height), self.rect.topleft)


class CajaSorpresa(Obstaculo):
    def afectar(self, jugador, nivel, entrando):
        if not entrando:
            return
        self.activo = False
        nivel.sonido("caja")
        if random.random() < 0.5:
            jugador.salud = min(100, jugador.salud + 10)
            jugador.puntaje += 15
            nivel.flotar("¡Premio! +10 salud", (46, 125, 50), self.rect.center)
        else:
            from personajes import crear_enemigo
            nombre = random.choice(["Gaseosín", "Pizza Loca"])
            enemigo = crear_enemigo(nombre, self.rect, {"rango": 4}, nivel.mult)
            # aparece un poco lejos para que el jugador alcance a reaccionar
            enemigo.rect.y += -48 if self.rect.y > 300 else 48
            if any(enemigo.rect.colliderect(m) for m in nivel.muros):
                enemigo.rect.center = self.rect.center
            enemigo.origen = enemigo.rect.topleft
            nivel.enemigos.append(enemigo)
            nivel.aviso(f"¡Oferta trampa! Salió un {nombre}", ROJO)

    def dibujar(self, superficie, t):
        if self.activo:
            superficie.blit(sprites.obtener("caja"), self.rect.topleft)


CLASES_OBSTACULOS = {
    "Semaforo": Semaforo,
    "Carro": Carro,
    "Charco": Charco,
    "Carrito": Carrito,
    "Piso mojado": PisoMojado,
    "Caja sorpresa": CajaSorpresa,
}


def crear_obstaculo(nombre, rect, props=None, mult=1.0):
    clase = CLASES_OBSTACULOS.get(nombre)
    if clase is None:
        print(f"Aviso: obstáculo desconocido en el mapa: {nombre}")
        return None
    return clase(nombre, rect, props, mult)
