"""Clases de los personajes: Jugador (Nutri), Alimento y los enemigos de comida chatarra."""
import math
import random

import pygame

import sprites
from config import SALUD_MAX, VELOCIDAD_BASE, GRUPOS_PLATO, TILE

# nombre: (salud que suma, puntos, grupo del plato)
DATOS_ALIMENTOS = {
    "Manzanita": (10, 10, "fruta"),
    "Banano": (10, 10, "fruta"),
    "Brócoli": (15, 15, "verdura"),
    "Zanahoria": (10, 10, "verdura"),
    "Huevo": (10, 15, "proteina"),
    "Pescado": (15, 15, "proteina"),
    "Pan integral": (10, 10, "cereal"),
    "Arroz": (10, 10, "cereal"),
    "Gota de Agua": (5, 10, "agua"),
}
# nombre: (daño, velocidad)
DATOS_ENEMIGOS = {
    "Hamburguesón": (20, 85),
    "Pizza Loca": (15, 110),
    "Gaseosín": (10, 90),
    "Papas Fritas": (10, 0),
    "Mega-Combo": (30, 75),
    "Comida lanzada": (10, 240),
}


def mover_con_colision(rect, dx, dy, muros):
    """Mueve un rectángulo por ejes y lo detiene contra los muros. Devuelve (chocó_x, chocó_y)."""
    choco_x = choco_y = False
    rect.x += int(dx)
    for m in muros:
        if rect.colliderect(m):
            if dx > 0:
                rect.right = m.left
            elif dx < 0:
                rect.left = m.right
            choco_x = True
    rect.y += int(dy)
    for m in muros:
        if rect.colliderect(m):
            if dy > 0:
                rect.bottom = m.top
            elif dy < 0:
                rect.top = m.bottom
            choco_y = True
    return choco_x, choco_y


# =============================================================================== JUGADOR
class Jugador:
    TAM_BASE = 26

    def __init__(self, pos, controles="Flechas"):
        self.x, self.y = float(pos[0]), float(pos[1])
        self.escala = 1.0
        self.rect = pygame.Rect(int(self.x), int(self.y), self.TAM_BASE, self.TAM_BASE)
        self.controles = controles
        self.salud = SALUD_MAX
        self.puntaje = 0
        self.sanos_recolectados = 0
        self.municion = 0             # frutas para lanzarle al jefe (Nivel 2)
        self.plato = {g: False for g in GRUPOS_PLATO}
        self.en_meta = False
        self.direccion = (0, 1)
        self.t_rapido = 0.0          # efecto del banano
        self.t_lento = 0.0           # efecto del gaseosín
        self.t_deslizar = 0.0        # charco de aceite
        self.t_invulnerable = 0.0    # parpadeo después de recibir daño
        self.mojado = False          # piso mojado
        self.pos_antes_cruce = (self.x, self.y)

    # ---------------------------------------------------------------- estado
    def tam(self):
        return int(self.TAM_BASE * self.escala)

    def velocidad(self):
        v = VELOCIDAD_BASE
        if self.t_rapido > 0:
            v *= 1.2
        if self.t_lento > 0:
            v *= 0.7
        if self.mojado:
            v *= 0.5
        v *= 1 - (self.escala - 1) * 0.6      # más grande = más lento
        return v

    def leer_teclas(self, teclas):
        if self.controles == "WASD":
            arriba, abajo, izq, der = pygame.K_w, pygame.K_s, pygame.K_a, pygame.K_d
        else:
            arriba, abajo, izq, der = pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT
        dx = (1 if teclas[der] else 0) - (1 if teclas[izq] else 0)
        dy = (1 if teclas[abajo] else 0) - (1 if teclas[arriba] else 0)
        return dx, dy

    # ---------------------------------------------------------------- movimiento
    def mover(self, teclas, muros, dt):
        if self.t_deslizar > 0:                     # resbalando: no hay control
            dx, dy = self.direccion
            v = VELOCIDAD_BASE * 1.2
        else:
            dx, dy = self.leer_teclas(teclas)
            v = self.velocidad()
            if dx or dy:
                self.direccion = (dx, dy)
        if dx and dy:                               # misma velocidad en diagonal
            dx, dy = dx * 0.7071, dy * 0.7071
        self.x += dx * v * dt
        self._sincronizar_x(muros, dx)
        self.y += dy * v * dt
        self._sincronizar_y(muros, dy)
        for nombre in ("t_rapido", "t_lento", "t_deslizar", "t_invulnerable"):
            setattr(self, nombre, max(0.0, getattr(self, nombre) - dt))

    def _sincronizar_x(self, muros, dx):
        self.rect.x = int(self.x)
        for m in muros:
            if self.rect.colliderect(m):
                if dx > 0:
                    self.rect.right = m.left
                elif dx < 0:
                    self.rect.left = m.right
                self.x = float(self.rect.x)
                self.t_deslizar = 0

    def _sincronizar_y(self, muros, dy):
        self.rect.y = int(self.y)
        for m in muros:
            if self.rect.colliderect(m):
                if dy > 0:
                    self.rect.bottom = m.top
                elif dy < 0:
                    self.rect.top = m.bottom
                self.y = float(self.rect.y)
                self.t_deslizar = 0

    def empujar(self, dx, dy, muros):
        """Empuja al jugador respetando los muros (en pasos pequeños)."""
        pasos = int(max(abs(dx), abs(dy)) // 4) + 1
        for _ in range(pasos):
            self.x += dx / pasos
            self._sincronizar_x(muros, dx)
            self.y += dy / pasos
            self._sincronizar_y(muros, dy)

    def ir_a(self, pos):
        self.x, self.y = pos
        self.rect.topleft = (int(self.x), int(self.y))

    def crecer(self, cantidad, muros):
        self.escala = min(1.4, self.escala + cantidad)
        self._ajustar_tamano(muros)

    def _ajustar_tamano(self, muros):
        nuevo = self.tam()
        d = nuevo - self.rect.width
        self.rect.size = (nuevo, nuevo)
        if any(self.rect.colliderect(m) for m in muros):       # si quedó dentro de un muro, lo corre
            for ox, oy in [(-d, 0), (0, -d), (-d, -d), (d, 0), (0, d), (-2 * d, 0), (0, -2 * d)]:
                prueba = self.rect.move(ox, oy)
                if not any(prueba.colliderect(m) for m in muros):
                    self.rect = prueba
                    break
        self.x, self.y = float(self.rect.x), float(self.rect.y)

    # ---------------------------------------------------------------- efectos
    def golpear(self, dano):
        """Resta salud si no está en tiempo de invulnerabilidad. Devuelve True si recibió el golpe."""
        if self.t_invulnerable > 0:
            return False
        self.salud = max(0, self.salud - dano)
        self.t_invulnerable = 1.2
        return True

    def acelerar(self, segundos):
        self.t_rapido = segundos

    def ralentizar(self, segundos):
        self.t_lento = segundos

    def deslizar(self, segundos):
        if self.direccion != (0, 0):
            self.t_deslizar = segundos

    def quitar_efectos(self, muros=()):
        self.t_lento = 0
        if self.escala != 1.0:
            self.escala = 1.0
            self._ajustar_tamano(muros)

    # ---------------------------------------------------------------- dibujo
    def dibujar(self, superficie):
        if self.t_invulnerable > 0 and int(self.t_invulnerable * 10) % 2 == 0:
            return                                   # parpadeo
        img = sprites.obtener("nutri", self.tam() + 4)
        if self.direccion[0] < 0:
            img = pygame.transform.flip(img, True, False)
        superficie.blit(img, (self.rect.x - 2, self.rect.y - 4))
        if self.t_rapido > 0:
            pygame.draw.circle(superficie, (253, 216, 53), self.rect.center, self.tam() // 2 + 6, 2)
        if self.t_lento > 0 or self.escala > 1:
            pygame.draw.circle(superficie, (229, 57, 53), self.rect.center, self.tam() // 2 + 6, 2)


# =============================================================================== ALIMENTO
class Alimento:
    saludable = True

    def __init__(self, nombre, rect, grupo=None):
        self.nombre = nombre
        salud, puntos, grupo_por_defecto = DATOS_ALIMENTOS.get(nombre, (10, 10, None))
        self.salud = salud
        self.puntos = puntos
        self.grupo = grupo or grupo_por_defecto
        self.rect = pygame.Rect(0, 0, 24, 24)
        self.rect.center = rect.center
        self.fase = random.random() * 6

    def dibujar(self, superficie, t):
        dy = 3 * math.sin(t * 3 + self.fase)
        superficie.blit(sprites.obtener(self.nombre), (self.rect.x - 4, self.rect.y - 4 + dy))


# =============================================================================== ENEMIGOS
class Enemigo:
    saludable = False

    def __init__(self, nombre, rect_mapa, props=None, mult=1.0):
        self.nombre = nombre
        self.props = props or {}
        self.dano, vel = DATOS_ENEMIGOS[nombre]
        self.vel = vel * mult
        self.rect = pygame.Rect(0, 0, 26, 26)
        self.rect.center = rect_mapa.center
        self.origen = self.rect.topleft
        self.visible = True
        self.activo = True        # False = no hace daño
        self._fx = self._fy = 0.0

    def _mover(self, dx, dy, muros):
        """Mueve acumulando las fracciones de píxel para que el movimiento sea suave."""
        self._fx += dx
        self._fy += dy
        px, py = int(self._fx), int(self._fy)
        self._fx -= px
        self._fy -= py
        return mover_con_colision(self.rect, px, py, muros)

    def actualizar(self, jugador, muros, dt):
        pass

    def reaparecer(self):
        self.rect.topleft = self.origen

    def imagen(self):
        return sprites.obtener(self.nombre)

    def dibujar(self, superficie, t):
        if self.visible:
            superficie.blit(self.imagen(), (self.rect.x - 3, self.rect.y - 3))


class Hamburguesa(Enemigo):
    """Persigue a Nutri cuando está dentro de su radio de visión."""

    def actualizar(self, jugador, muros, dt):
        radio = self.props.get("radio", 170)
        cx, cy = self.rect.center
        jx, jy = jugador.rect.center
        dist = math.hypot(jx - cx, jy - cy)
        if dist < radio:
            objetivo = (jx, jy)
            vel = self.vel
        else:
            ox, oy = self.origen
            objetivo = (ox + 13, oy + 13)
            vel = self.vel * 0.6
        dx, dy = objetivo[0] - cx, objetivo[1] - cy
        d = math.hypot(dx, dy)
        if d > 2:
            self._mover(dx / d * vel * dt, dy / d * vel * dt, muros)


class Pizza(Enemigo):
    """Rebota en diagonal contra las paredes y gira."""

    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        self.vx = random.choice([-1, 1])
        self.vy = random.choice([-1, 1])
        self.angulo = 0

    def actualizar(self, jugador, muros, dt):
        choco_x, choco_y = self._mover(self.vx * self.vel * dt, self.vy * self.vel * dt, muros)
        if choco_x:
            self.vx *= -1
        if choco_y:
            self.vy *= -1
        self.angulo = (self.angulo + 240 * dt) % 360

    def dibujar(self, superficie, t):
        img = pygame.transform.rotate(sprites.obtener(self.nombre), self.angulo)
        superficie.blit(img, img.get_rect(center=self.rect.center))


class Gaseosa(Enemigo):
    """Patrulla de lado a lado."""

    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        self.min_x = self.rect.x
        self.max_x = self.rect.x + self.props.get("rango", 5) * TILE
        self.dir = 1

    def actualizar(self, jugador, muros, dt):
        choco_x, _ = self._mover(self.dir * self.vel * dt, 0, muros)
        if self.rect.x >= self.max_x:
            self.dir = -1
        elif self.rect.x <= self.min_x:
            self.dir = 1
        elif choco_x:
            self.dir *= -1


class Papas(Enemigo):
    """Se esconden y aparecen al azar dentro de su zona."""

    def __init__(self, nombre, rect_mapa, props=None, mult=1.0):
        super().__init__(nombre, rect_mapa, props, mult)
        self.zona = rect_mapa.copy()
        self.visible = False
        self.timer = random.uniform(0.5, 2.0)

    def actualizar(self, jugador, muros, dt):
        self.timer -= dt
        if self.timer > 0:
            return
        if self.visible:
            self.visible = False
            self.timer = 2.0
        else:
            for _ in range(25):
                x = random.randint(self.zona.left, self.zona.right - self.rect.width)
                y = random.randint(self.zona.top, self.zona.bottom - self.rect.height)
                prueba = self.rect.copy()
                prueba.topleft = (x, y)
                lejos = math.hypot(prueba.centerx - jugador.rect.centerx, prueba.centery - jugador.rect.centery) > 70
                if lejos and not any(prueba.colliderect(m) for m in muros):
                    self.rect = prueba
                    self.visible = True
                    self.timer = 4.0
                    break

    def reaparecer(self):
        self.visible = False
        self.timer = 2.0

    def dibujar(self, superficie, t):
        if self.visible:
            salto = abs(math.sin(t * 6)) * 4
            superficie.blit(self.imagen(), (self.rect.x - 3, self.rect.y - 3 - salto))


class ComidaLanzada(Enemigo):
    """Donas y gaseosas que el Mega-Combo le lanza a Nutri."""

    def __init__(self, centro, objetivo, mult=1.0):
        super().__init__("Comida lanzada", pygame.Rect(centro[0] - 11, centro[1] - 11, 22, 22), mult=mult)
        self.rect = pygame.Rect(0, 0, 22, 22)
        self.rect.center = centro
        self.px, self.py = float(self.rect.x), float(self.rect.y)
        dx, dy = objetivo[0] - centro[0], objetivo[1] - centro[1]
        d = math.hypot(dx, dy) or 1
        self.vx, self.vy = dx / d * self.vel, dy / d * self.vel
        self.vida = 3.5
        self.sprite = random.choice(["donut", "soda"])

    def actualizar(self, jugador, muros, dt):
        self.px += self.vx * dt
        self.py += self.vy * dt
        self.rect.topleft = (int(self.px), int(self.py))
        self.vida -= dt
        if self.vida <= 0 or any(self.rect.colliderect(m) for m in muros):
            self.visible = False

    def imagen(self):
        return sprites.imagen(f"proyectiles/{self.sprite}.png", ancho=26)

    def reaparecer(self):
        self.visible = False


class FrutaDisparada:
    """Manzana que Nutri lanza contra el jefe (tecla F o clic)."""
    VELOCIDAD = 430

    def __init__(self, centro, direccion):
        self.rect = pygame.Rect(0, 0, 18, 18)
        self.rect.center = centro
        self.px, self.py = float(self.rect.x), float(self.rect.y)
        dx, dy = direccion
        d = math.hypot(dx, dy) or 1
        self.vx, self.vy = dx / d * self.VELOCIDAD, dy / d * self.VELOCIDAD
        self.viva = True
        self.vida = 2.0

    def actualizar(self, muros, dt):
        self.px += self.vx * dt
        self.py += self.vy * dt
        self.rect.topleft = (int(self.px), int(self.py))
        self.vida -= dt
        if self.vida <= 0 or any(self.rect.colliderect(m) for m in muros):
            self.viva = False

    def dibujar(self, superficie):
        img = sprites.imagen("proyectiles/apple.png", ancho=24)
        superficie.blit(img, img.get_rect(center=self.rect.center))


class MegaCombo(Enemigo):
    """Jefe del Nivel 2: duerme hasta que Nutri se acerca, patrulla frente a la jaula de la
    princesa y lanza comida chatarra. Se vence lanzándole frutas."""
    ALTO_SPRITE = 104

    def __init__(self, nombre, rect_mapa, props=None, mult=1.0):
        super().__init__(nombre, rect_mapa, props, mult)
        self.rect = pygame.Rect(0, 0, 76, 84)
        self.rect.center = rect_mapa.center
        self.y_min = self.props.get("y_min", 2) * TILE
        self.y_max = self.props.get("y_max", 17) * TILE
        self.mult = mult
        self.vida_max = {0.8: 4, 1.0: 5, 1.3: 7}.get(mult, 5)
        self.vida = self.vida_max
        self.despierto = False
        self.derrotado = False
        self.activo = False               # dormido no hace daño
        self.dir = 1
        self.cooldown = 1.5
        self.t_herido = 0.0
        self.t_ataque = 0.0
        self.proyectiles = []
        self._acum = 0.0

    def despertar(self):
        self.despierto = True
        self.activo = True
        self.cooldown = 1.2

    def golpear(self):
        """Recibe una fruta. Devuelve True si el golpe contó."""
        if not self.despierto or self.derrotado:
            return False
        self.vida -= 1
        self.t_herido = 0.5
        if self.vida <= 0:
            self.derrotado = True
            self.activo = False
            self.proyectiles.clear()
        return True

    def actualizar(self, jugador, muros, dt):
        self.t_herido = max(0.0, self.t_herido - dt)
        self.t_ataque = max(0.0, self.t_ataque - dt)
        if not self.despierto or self.derrotado:
            return
        self._acum += self.dir * self.vel * dt
        paso = int(self._acum)
        self._acum -= paso
        self.rect.y += paso
        if self.rect.top <= self.y_min:
            self.rect.top, self.dir = self.y_min, 1
        elif self.rect.bottom >= self.y_max:
            self.rect.bottom, self.dir = self.y_max, -1
        self.cooldown -= dt
        if self.cooldown <= 0:
            self.proyectiles.append(ComidaLanzada(self.rect.center, jugador.rect.center, self.mult))
            self.cooldown = 1.4 / self.mult
            self.t_ataque = 0.35
        for p in self.proyectiles:
            p.actualizar(jugador, muros, dt)
        self.proyectiles = [p for p in self.proyectiles if p.visible]

    def reaparecer(self):
        pass                       # el jefe no se mueve; el jugador es empujado

    def estado(self):
        if self.derrotado:
            return "derrotado"
        if self.t_herido > 0:
            return "herido"
        if self.t_ataque > 0:
            return "ataque"
        return "reposo"

    def dibujar(self, superficie, t):
        from ui import texto
        img = sprites.imagen(f"jefe/{self.estado()}.png", alto=self.ALTO_SPRITE)
        superficie.blit(img, img.get_rect(midbottom=(self.rect.centerx, self.rect.bottom + 8)))
        if not self.despierto:
            texto(superficie, "Zzz...", 16, (90, 90, 160), (self.rect.right, self.rect.top - 4), negrita=True)
        elif not self.derrotado:                     # barra de vida del jefe
            ancho = 80
            x, y = self.rect.centerx - ancho // 2, self.rect.top - 22
            pygame.draw.rect(superficie, (60, 30, 30), (x - 2, y - 2, ancho + 4, 12), border_radius=5)
            pygame.draw.rect(superficie, (229, 57, 53), (x, y, int(ancho * self.vida / self.vida_max), 8), border_radius=4)
        nombre = "¡DERROTADO!" if self.derrotado else "MEGA-COMBO"
        etiqueta = pygame.Rect(0, 0, 96, 18)
        etiqueta.center = (self.rect.centerx, self.rect.bottom + 18)
        pygame.draw.rect(superficie, (75, 35, 40), etiqueta, border_radius=6)
        pygame.draw.rect(superficie, (255, 195, 90), etiqueta, 1, border_radius=6)
        texto(superficie, nombre, 13, (255, 230, 150), etiqueta.center, negrita=True)
        for p in self.proyectiles:
            p.dibujar(superficie, t)


CLASES_ENEMIGOS = {
    "Hamburguesón": Hamburguesa,
    "Pizza Loca": Pizza,
    "Gaseosín": Gaseosa,
    "Papas Fritas": Papas,
    "Mega-Combo": MegaCombo,
}


def crear_enemigo(nombre, rect, props=None, mult=1.0):
    clase = CLASES_ENEMIGOS.get(nombre)
    if clase is None:
        print(f"Aviso: enemigo desconocido en el mapa: {nombre}")
        return None
    return clase(nombre, rect, props, mult)
