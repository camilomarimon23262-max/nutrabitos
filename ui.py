"""Elementos de interfaz reutilizables: fondo, textos, botones, campos de texto, pantalla completa y sonidos."""
import array
import math
import random

import pygame

from config import ANCHO, ALTO, BLANCO, NEGRO, VERDE, VERDE_OSCURO, GRIS, GRIS_CLARO, AMARILLO

_fuentes = {}
sesion_actual = None          # main.py la asigna para poder guardar la opción de pantalla completa


def fuente(tam, negrita=False):
    clave = (tam, negrita)
    if clave not in _fuentes:
        _fuentes[clave] = pygame.font.SysFont("segoeui,arial", tam, bold=negrita)
    return _fuentes[clave]


def texto(superficie, msg, tam, color, pos, centro=True, negrita=False):
    img = fuente(tam, negrita).render(str(msg), True, color)
    rect = img.get_rect(center=pos) if centro else img.get_rect(topleft=pos)
    superficie.blit(img, rect)
    return rect


def texto_sombra(superficie, msg, tam, color, pos, sombra=(20, 70, 30), desplazamiento=3, negrita=True):
    """Texto con sombra para títulos."""
    f = fuente(tam, negrita)
    img_s = f.render(str(msg), True, sombra)
    img_s.set_alpha(110)
    img = f.render(str(msg), True, color)
    rect = img.get_rect(center=pos)
    superficie.blit(img_s, rect.move(desplazamiento, desplazamiento))
    superficie.blit(img, rect)
    return rect


def texto_parrafo(superficie, msg, tam, color, rect, interlineado=4):
    """Escribe un texto largo partiéndolo en varias líneas dentro de un rectángulo."""
    f = fuente(tam)
    y = rect.y
    for parrafo in msg.split("\n"):
        linea = ""
        for palabra in parrafo.split(" "):
            prueba = (linea + " " + palabra).strip()
            if f.size(prueba)[0] > rect.width:
                superficie.blit(f.render(linea, True, color), (rect.x, y))
                y += f.get_height() + interlineado
                linea = palabra
            else:
                linea = prueba
        superficie.blit(f.render(linea, True, color), (rect.x, y))
        y += f.get_height() + interlineado
    return y


# ====================================================================== fondo animado
_fondo_base = None
_azar = random.Random(7)
_FLOTANTES = [(_azar.choice(["Manzanita", "Brócoli", "Banano", "Gota de Agua", "Zanahoria", "Huevo", "Pan integral"]),
               _azar.uniform(0, ANCHO), _azar.uniform(60, ALTO - 120), _azar.uniform(12, 28),
               _azar.uniform(0, 6.28), _azar.choice([26, 32, 38])) for _ in range(14)]
_flotantes_img = {}


def _crear_fondo_base():
    s = pygame.Surface((ANCHO, ALTO))
    arriba, abajo = (236, 250, 240), (190, 230, 196)
    for y in range(ALTO):
        k = y / ALTO
        color = tuple(int(arriba[i] + (abajo[i] - arriba[i]) * k) for i in range(3))
        pygame.draw.line(s, color, (0, y), (ANCHO, y))
    pygame.draw.circle(s, (255, 247, 214), (ANCHO - 140, 110), 70)          # sol suave
    pygame.draw.circle(s, (255, 251, 232), (ANCHO - 140, 110), 52)
    for cx, cy, r in [(160, 90, 26), (195, 80, 32), (232, 92, 24), (600, 60, 20), (630, 52, 26), (660, 62, 20)]:
        pygame.draw.circle(s, (250, 253, 251), (cx, cy), r)                 # nubes
    pygame.draw.ellipse(s, (168, 216, 176), (-250, ALTO - 170, 820, 360))   # colinas
    pygame.draw.ellipse(s, (150, 205, 160), (380, ALTO - 140, 900, 330))
    pygame.draw.ellipse(s, (134, 194, 146), (-100, ALTO - 80, 1200, 260))
    return s


def _img_flotante(nombre, tam):
    clave = (nombre, tam)
    if clave not in _flotantes_img:
        import sprites
        img = pygame.transform.smoothscale(sprites.obtener(nombre), (tam, tam)).copy()
        img.set_alpha(95)
        _flotantes_img[clave] = img
    return _flotantes_img[clave]


def fondo(superficie, titulo=None):
    """Fondo con degradado, colinas y alimentos sanos flotando. Incluye el botón de pantalla completa."""
    global _fondo_base
    if _fondo_base is None:
        _fondo_base = _crear_fondo_base().convert()
    superficie.blit(_fondo_base, (0, 0))
    t = pygame.time.get_ticks() / 1000
    for nombre, x0, y0, vel, fase, tam in _FLOTANTES:
        x = (x0 + t * vel) % (ANCHO + 80) - 40
        y = y0 + 9 * math.sin(t * 1.1 + fase)
        superficie.blit(_img_flotante(nombre, tam), (x, y))
    if titulo:
        texto_sombra(superficie, titulo, 46, VERDE_OSCURO, (ANCHO // 2, 70))
    dibujar_boton_pantalla_completa(superficie)


def sombra_suave(superficie, rect, radio=22, intensidad=60, capas=6):
    for i in range(capas, 0, -1):
        s = pygame.Surface((rect.width + i * 4, rect.height + i * 4), pygame.SRCALPHA)
        pygame.draw.rect(s, (20, 60, 30, intensidad // (i + 1)), s.get_rect(), border_radius=radio + i)
        superficie.blit(s, (rect.x - i * 2, rect.y - i * 2 + 6))


def tarjeta(superficie, rect, radio=24):
    """Tarjeta blanca con sombra suave (para formularios)."""
    sombra_suave(superficie, rect, radio)
    pygame.draw.rect(superficie, (255, 255, 255), rect, border_radius=radio)
    franja = pygame.Rect(rect.x, rect.y, rect.width, 10)
    pygame.draw.rect(superficie, VERDE, franja, border_top_left_radius=radio, border_top_right_radius=radio)
    pygame.draw.rect(superficie, VERDE, (rect.x, rect.y + 5, rect.width, 5))


def panel(superficie, rect, color=(255, 255, 255), alfa=235):
    s = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(s, color + (alfa,), s.get_rect(), border_radius=16)
    superficie.blit(s, rect.topleft)
    pygame.draw.rect(superficie, (165, 214, 167), rect, 2, border_radius=16)


# ====================================================================== botones
def _aclarar(color, k):
    return tuple(min(255, int(c + (255 - c) * k)) for c in color)


def _oscurecer(color, k):
    return tuple(max(0, int(c * (1 - k))) for c in color)


class Boton:
    def __init__(self, texto_boton, centro, ancho=280, alto=50, color=VERDE, activo=True, estilo="solido", tam_texto=22):
        self.texto = texto_boton
        self.rect = pygame.Rect(0, 0, ancho, alto)
        self.rect.center = centro
        self.color = color
        self.activo = activo
        self.seleccionado = False
        self.estilo = estilo            # "solido", "contorno" o "enlace"
        self.tam_texto = tam_texto

    def dibujar(self, superficie):
        encima = self.activo and (self.rect.collidepoint(pygame.mouse.get_pos()) or self.seleccionado)
        color = self.color if self.activo else GRIS
        r = self.rect.move(0, -2) if encima else self.rect
        if self.estilo == "enlace":
            img = fuente(self.tam_texto, True).render(self.texto, True, _oscurecer(color, 0.1))
            superficie.blit(img, img.get_rect(center=r.center))
            if encima:
                ancho = img.get_width()
                pygame.draw.line(superficie, color, (r.centerx - ancho // 2, r.centery + 13), (r.centerx + ancho // 2, r.centery + 13), 2)
            return
        if self.estilo == "contorno":
            pygame.draw.rect(superficie, _aclarar(color, 0.88 if encima else 0.94), r, border_radius=14)
            pygame.draw.rect(superficie, color, r, 2, border_radius=14)
            texto(superficie, self.texto, self.tam_texto, _oscurecer(color, 0.15), r.center, negrita=True)
            return
        pygame.draw.rect(superficie, _oscurecer(color, 0.35), self.rect.move(0, 4), border_radius=14)   # sombra
        pygame.draw.rect(superficie, _aclarar(color, 0.12) if encima else color, r, border_radius=14)
        brillo = pygame.Rect(r.x + 3, r.y + 3, r.width - 6, r.height // 2 - 2)
        s = pygame.Surface(brillo.size, pygame.SRCALPHA)
        pygame.draw.rect(s, (255, 255, 255, 45), s.get_rect(), border_radius=11)
        superficie.blit(s, brillo.topleft)
        if encima:
            pygame.draw.rect(superficie, AMARILLO, r, 3, border_radius=14)
        texto(superficie, self.texto, self.tam_texto, BLANCO, r.center, negrita=True)

    def clic(self, evento):
        return (self.activo and evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1
                and self.rect.collidepoint(evento.pos))


class MenuBotones:
    """Lista de botones que se puede usar con el mouse o con flechas + Enter."""

    def __init__(self, botones):
        self.botones = botones
        self.indice = 0

    def manejar(self, evento):
        """Devuelve el texto del botón elegido o None."""
        for b in self.botones:
            if b.clic(evento):
                return b.texto
        if evento.type == pygame.KEYDOWN:
            activos = [i for i, b in enumerate(self.botones) if b.activo]
            if not activos:
                return None
            if self.indice not in activos:
                self.indice = activos[0]
            pos = activos.index(self.indice)
            if evento.key in (pygame.K_DOWN, pygame.K_s, pygame.K_TAB):
                self.indice = activos[(pos + 1) % len(activos)]
            elif evento.key in (pygame.K_UP, pygame.K_w):
                self.indice = activos[(pos - 1) % len(activos)]
            elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                return self.botones[self.indice].texto
        return None

    def dibujar(self, superficie):
        for i, b in enumerate(self.botones):
            b.seleccionado = (i == self.indice)
            b.dibujar(superficie)


# ====================================================================== campos de texto
def _icono_usuario(superficie, centro, color):
    x, y = centro
    pygame.draw.circle(superficie, color, (x, y - 5), 5)
    pygame.draw.ellipse(superficie, color, (x - 9, y + 2, 18, 11))


def _icono_candado(superficie, centro, color):
    x, y = centro
    pygame.draw.arc(superficie, color, (x - 6, y - 11, 12, 14), 0, math.pi, 3)
    pygame.draw.rect(superficie, color, (x - 9, y - 3, 18, 13), border_radius=3)
    pygame.draw.circle(superficie, BLANCO, (x, y + 3), 2)


def _icono_ojo(superficie, centro, color, tachado):
    x, y = centro
    pygame.draw.ellipse(superficie, color, (x - 10, y - 6, 20, 12), 2)
    pygame.draw.circle(superficie, color, (x, y), 3)
    if tachado:
        pygame.draw.line(superficie, color, (x - 9, y + 7), (x + 9, y - 7), 2)


class CampoTexto:
    def __init__(self, etiqueta, centro, ancho=360, oculto=False, maximo=20, icono=None):
        self.etiqueta = etiqueta
        self.rect = pygame.Rect(0, 0, ancho, 46)
        self.rect.center = centro
        self.valor = ""
        self.oculto = oculto
        self.ver = False                 # mostrar la contraseña
        self.maximo = maximo
        self.activo = False
        self.icono = icono               # "usuario", "candado" o None
        self.rect_ojo = pygame.Rect(self.rect.right - 40, self.rect.y + 8, 30, 30)

    def manejar(self, evento):
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self.oculto and self.rect_ojo.collidepoint(evento.pos):
                self.ver = not self.ver
                return
            self.activo = self.rect.collidepoint(evento.pos)
        elif self.activo and evento.type == pygame.TEXTINPUT:
            if len(self.valor) < self.maximo and evento.text != ";":
                self.valor += evento.text
        elif self.activo and evento.type == pygame.KEYDOWN and evento.key == pygame.K_BACKSPACE:
            self.valor = self.valor[:-1]

    def dibujar(self, superficie):
        texto(superficie, self.etiqueta, 16, (70, 90, 75), (self.rect.x + 2, self.rect.y - 24), centro=False, negrita=True)
        fondo_c = (255, 255, 255) if self.activo else (245, 248, 246)
        if self.activo:
            pygame.draw.rect(superficie, (200, 230, 201), self.rect.inflate(8, 8), border_radius=14)
        pygame.draw.rect(superficie, fondo_c, self.rect, border_radius=12)
        pygame.draw.rect(superficie, VERDE if self.activo else (205, 215, 208), self.rect, 2, border_radius=12)
        x_texto = self.rect.x + 14
        color_icono = VERDE if self.activo else (150, 165, 155)
        if self.icono == "usuario":
            _icono_usuario(superficie, (self.rect.x + 22, self.rect.centery), color_icono)
            x_texto = self.rect.x + 42
        elif self.icono == "candado":
            _icono_candado(superficie, (self.rect.x + 22, self.rect.centery), color_icono)
            x_texto = self.rect.x + 42
        if self.oculto:
            _icono_ojo(superficie, self.rect_ojo.center, (130, 145, 135), tachado=not self.ver)
        mostrar = "•" * len(self.valor) if (self.oculto and not self.ver) else self.valor
        img = fuente(21).render(mostrar, True, NEGRO)
        superficie.blit(img, (x_texto, self.rect.centery - img.get_height() // 2))
        if self.activo and (pygame.time.get_ticks() // 500) % 2 == 0:
            x = x_texto + img.get_width() + 2
            pygame.draw.line(superficie, VERDE_OSCURO, (x, self.rect.y + 11), (x, self.rect.bottom - 11), 2)


def enfocar(campos, indice):
    for i, c in enumerate(campos):
        c.activo = (i == indice)


# ====================================================================== eventos globales y pantalla completa
BOTON_PC = pygame.Rect(ANCHO - 46, 8, 36, 36)
_boton_pc_visible = False
_pantalla_completa = False
ultimo_cambio_pantalla = -10000      # momento del último cambio (para no pausar el juego por error)


def _cambiar_modo():
    """Cambia entre ventana y pantalla completa. Si un método no funciona en el equipo, prueba otro."""
    global _pantalla_completa, ultimo_cambio_pantalla
    quiere_completa = not _pantalla_completa
    try:
        pygame.display.toggle_fullscreen()
    except pygame.error:
        try:
            banderas = pygame.SCALED | (pygame.FULLSCREEN if quiere_completa else 0)
            pygame.display.set_mode((ANCHO, ALTO), banderas)
        except pygame.error:
            return                      # no se pudo: el juego sigue en el modo actual
    _pantalla_completa = quiere_completa
    ultimo_cambio_pantalla = pygame.time.get_ticks()


def dibujar_boton_pantalla_completa(superficie):
    global _boton_pc_visible
    _boton_pc_visible = True
    encima = BOTON_PC.collidepoint(pygame.mouse.get_pos())
    pygame.draw.rect(superficie, (255, 255, 255) if encima else (245, 250, 246), BOTON_PC, border_radius=10)
    pygame.draw.rect(superficie, VERDE, BOTON_PC, 2, border_radius=10)
    r = BOTON_PC.inflate(-16, -16)
    d = 6 if not _pantalla_completa else -6        # flechas hacia afuera o hacia adentro
    for (cx, cy), (sx, sy) in [((r.left, r.top), (1, 1)), ((r.right, r.top), (-1, 1)),
                               ((r.left, r.bottom), (1, -1)), ((r.right, r.bottom), (-1, -1))]:
        pygame.draw.line(superficie, VERDE_OSCURO, (cx, cy), (cx + sx * abs(d), cy), 3)
        pygame.draw.line(superficie, VERDE_OSCURO, (cx, cy), (cx, cy + sy * abs(d)), 3)
    if encima:
        etiqueta = "Salir de pantalla completa (F11)" if _pantalla_completa else "Pantalla completa (F11)"
        img = fuente(14, True).render(etiqueta, True, BLANCO)
        caja = img.get_rect(topright=(BOTON_PC.right, BOTON_PC.bottom + 8)).inflate(14, 8)
        pygame.draw.rect(superficie, (40, 70, 45), caja, border_radius=6)
        superficie.blit(img, img.get_rect(center=caja.center))


def es_pantalla_completa():
    return _pantalla_completa


def alternar_pantalla_completa():
    """Cambia entre ventana y pantalla completa y lo guarda en la configuración del usuario."""
    _cambiar_modo()
    if sesion_actual and sesion_actual.get("usuario") and sesion_actual.get("config"):
        sesion_actual["config"]["pantalla_completa"] = "Sí" if _pantalla_completa else "No"
        import persistencia
        persistencia.guardar_config(sesion_actual["usuario"], sesion_actual["config"])


def aplicar_pantalla(config):
    """Pone la pantalla completa o la ventana según la configuración."""
    if (config.get("pantalla_completa") == "Sí") != _pantalla_completa:
        _cambiar_modo()


def eventos():
    """Reemplaza a pygame.event.get(): atiende F11 y el botón de pantalla completa en todas las pantallas."""
    global _boton_pc_visible
    visible = _boton_pc_visible
    _boton_pc_visible = False
    lista = []
    for evento in pygame.event.get():
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_F11:
            alternar_pantalla_completa()
            continue
        if visible and evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1 and BOTON_PC.collidepoint(evento.pos):
            alternar_pantalla_completa()
            continue
        lista.append(evento)
    return lista


def evento_salir(evento):
    """True si el usuario cerró la ventana."""
    return evento.type == pygame.QUIT


def tecla_silencio(evento):
    if evento.type == pygame.KEYDOWN and evento.key == pygame.K_m:
        obtener_audio().alternar_silencio()


# ====================================================================== sonido
class Audio:
    """Genera sonidos simples con código (no necesita archivos de audio)."""

    def __init__(self):
        self.ok = False
        self.efectos = {}
        self.musica = None
        self.vol_efectos = 0.7
        self.vol_musica = 0.5
        self.silencio = False
        try:
            pygame.mixer.init(22050, -16, 1)
            self.ok = True
        except pygame.error:
            return
        self.efectos = {
            "comer": self._tono([880, 1320], 0.08),
            "dano": self._tono([220, 160], 0.12, onda="cuadrada"),
            "boton": self._tono([660], 0.05),
            "ganar": self._tono([523, 659, 784, 1047], 0.14),
            "perder": self._tono([392, 330, 262, 196], 0.18),
            "caja": self._tono([500, 750, 1000], 0.06),
        }
        melodia = [523, 659, 784, 659, 587, 698, 880, 698, 523, 659, 784, 1047, 988, 784, 659, 587]
        self.musica = self._tono(melodia, 0.25, volumen=0.18)

    def _tono(self, freqs, duracion, onda="seno", volumen=0.5):
        tasa = 22050
        muestras = array.array("h")
        for f in freqs:
            n = int(tasa * duracion)
            for i in range(n):
                t = i / tasa
                v = math.sin(2 * math.pi * f * t)
                if onda == "cuadrada":
                    v = 1.0 if v > 0 else -1.0
                env = min(1.0, i / 200) * min(1.0, (n - i) / 400)
                muestras.append(int(32767 * volumen * v * env))
        return pygame.mixer.Sound(buffer=muestras.tobytes())

    def configurar(self, config):
        self.vol_efectos = config["volumen_efectos"] / 10
        self.vol_musica = config["volumen_musica"] / 10
        if self.ok and self.musica:
            self.musica.set_volume(0 if self.silencio else self.vol_musica)

    def efecto(self, nombre):
        if self.ok and not self.silencio and nombre in self.efectos:
            s = self.efectos[nombre]
            s.set_volume(self.vol_efectos)
            s.play()

    def iniciar_musica(self):
        if self.ok and self.musica and self.musica.get_num_channels() == 0:
            self.musica.set_volume(0 if self.silencio else self.vol_musica)
            self.musica.play(loops=-1)

    def alternar_silencio(self):
        self.silencio = not self.silencio
        if self.ok and self.musica:
            self.musica.set_volume(0 if self.silencio else self.vol_musica)


audio = None


def obtener_audio():
    global audio
    if audio is None:
        audio = Audio()
    return audio
