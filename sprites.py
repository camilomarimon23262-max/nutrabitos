"""Dibujos de los personajes hechos con código (no necesitan imágenes externas).

Si más adelante tienen imágenes .png, pueden reemplazar cada función por pygame.image.load(...).
"""
import math
import os

import pygame

_cache = {}


def _nueva(w, h):
    return pygame.Surface((w, h), pygame.SRCALPHA)


def _cara(s, cx, cy, enojado=False, color=(30, 30, 30)):
    pygame.draw.circle(s, (255, 255, 255), (cx - 5, cy), 4)
    pygame.draw.circle(s, (255, 255, 255), (cx + 5, cy), 4)
    pygame.draw.circle(s, color, (cx - 5, cy + 1), 2)
    pygame.draw.circle(s, color, (cx + 5, cy + 1), 2)
    if enojado:
        pygame.draw.line(s, color, (cx - 9, cy - 6), (cx - 2, cy - 3), 2)
        pygame.draw.line(s, color, (cx + 9, cy - 6), (cx + 2, cy - 3), 2)
        pygame.draw.arc(s, color, (cx - 5, cy + 5, 10, 6), 0.2, math.pi - 0.2, 2)
    else:
        pygame.draw.arc(s, color, (cx - 5, cy + 2, 10, 7), math.pi + 0.3, 2 * math.pi - 0.3, 2)


# ----------------------------------------------------------------- protagonista y guía
def nutri(tam=28):
    """Mateo, el personaje principal: pelo oscuro despeinado, buzo negro, jeans y tenis."""
    s = _nueva(32, 32)
    pygame.draw.rect(s, (56, 142, 60), (5, 14, 6, 11), border_radius=3)        # morral
    pygame.draw.rect(s, (52, 86, 150), (11, 24, 4, 4))                          # jeans
    pygame.draw.rect(s, (52, 86, 150), (17, 24, 4, 4))
    pygame.draw.rect(s, (245, 245, 245), (10, 28, 6, 3))                        # tenis
    pygame.draw.rect(s, (245, 245, 245), (16, 28, 6, 3))
    pygame.draw.rect(s, (200, 50, 50), (10, 30, 6, 1))
    pygame.draw.rect(s, (200, 50, 50), (16, 30, 6, 1))
    pygame.draw.rect(s, (38, 40, 50), (9, 14, 14, 11), border_radius=4)        # buzo negro
    pygame.draw.rect(s, (235, 235, 235), (13, 15, 1, 4))                        # cordones
    pygame.draw.rect(s, (235, 235, 235), (18, 15, 1, 4))
    pygame.draw.circle(s, (247, 205, 165), (16, 9), 7)                          # cabeza
    pygame.draw.rect(s, (52, 36, 30), (9, 1, 14, 5), border_radius=2)          # pelo
    for x in (9, 12, 16, 20):
        pygame.draw.rect(s, (52, 36, 30), (x, 5, 3, 2))
    pygame.draw.rect(s, (52, 36, 30), (11, 0, 3, 2))
    pygame.draw.rect(s, (52, 36, 30), (17, 0, 3, 2))
    pygame.draw.circle(s, (30, 30, 30), (13, 10), 1)
    pygame.draw.circle(s, (30, 30, 30), (19, 10), 1)
    pygame.draw.arc(s, (150, 75, 60), (12, 10, 8, 5), math.pi + 0.3, 2 * math.pi - 0.3, 1)
    return pygame.transform.smoothscale(s, (tam, tam)) if tam != 32 else s


def dona_fruta(tam=120):
    s = _nueva(120, 120)
    pygame.draw.rect(s, (255, 255, 255), (32, 60, 56, 58), border_radius=14)   # delantal
    pygame.draw.rect(s, (233, 30, 99), (28, 56, 64, 30), border_radius=14)      # blusa
    pygame.draw.rect(s, (255, 255, 255), (40, 66, 40, 50), border_radius=10)
    pygame.draw.circle(s, (210, 160, 120), (60, 38), 24)                        # cara
    pygame.draw.circle(s, (93, 64, 55), (60, 20), 20)                           # pelo
    pygame.draw.circle(s, (210, 160, 120), (60, 42), 21)
    _cara(s, 60, 40)
    pygame.draw.ellipse(s, (141, 110, 99), (70, 84, 44, 24))                    # canasta
    for x, c in [(78, (229, 57, 53)), (90, (255, 235, 59)), (102, (124, 179, 66))]:
        pygame.draw.circle(s, c, (x, 86), 7)
    return pygame.transform.smoothscale(s, (tam, tam)) if tam != 120 else s


# ----------------------------------------------------------------- alimentos saludables
def manzanita():
    s = _nueva(32, 32)
    pygame.draw.circle(s, (229, 57, 53), (12, 19), 10)
    pygame.draw.circle(s, (229, 57, 53), (20, 19), 10)
    pygame.draw.line(s, (93, 64, 55), (16, 10), (17, 4), 3)
    pygame.draw.ellipse(s, (76, 175, 80), (18, 3, 10, 6))
    pygame.draw.circle(s, (255, 205, 210), (11, 15), 3)
    return s


def brocoli():
    s = _nueva(32, 32)
    pygame.draw.rect(s, (139, 195, 74), (13, 16, 7, 14), border_radius=3)
    for x, y in [(9, 12), (16, 8), (23, 12), (12, 17), (20, 17)]:
        pygame.draw.circle(s, (46, 125, 50), (x, y), 7)
    for x, y in [(10, 10), (17, 6), (22, 10)]:
        pygame.draw.circle(s, (102, 187, 106), (x, y), 2)
    return s


def banano():
    s = _nueva(32, 32)
    pygame.draw.arc(s, (253, 216, 53), (4, -6, 26, 32), math.pi + 0.4, 2 * math.pi - 0.2, 8)
    pygame.draw.circle(s, (93, 64, 55), (27, 12), 2)
    return s


def agua():
    s = _nueva(32, 32)
    pygame.draw.rect(s, (144, 202, 249), (10, 8, 12, 22), border_radius=4)
    pygame.draw.rect(s, (30, 136, 229), (12, 3, 8, 6), border_radius=2)
    pygame.draw.rect(s, (255, 255, 255), (10, 15, 12, 6))
    pygame.draw.circle(s, (30, 136, 229), (16, 18), 2)
    return s


def zanahoria():
    s = _nueva(32, 32)
    pygame.draw.polygon(s, (251, 140, 0), [(9, 9), (23, 9), (16, 31)])
    for x in (12, 16, 20):
        pygame.draw.line(s, (67, 160, 71), (16, 9), (x, 1), 3)
    pygame.draw.line(s, (230, 81, 0), (12, 15), (16, 16), 1)
    return s


def huevo():
    s = _nueva(32, 32)
    pygame.draw.ellipse(s, (250, 250, 250), (8, 4, 16, 24))
    pygame.draw.ellipse(s, (189, 189, 189), (8, 4, 16, 24), 1)
    return s


def pescado():
    s = _nueva(32, 32)
    pygame.draw.ellipse(s, (79, 195, 247), (3, 10, 22, 13))
    pygame.draw.polygon(s, (41, 182, 246), [(23, 16), (31, 9), (31, 23)])
    pygame.draw.circle(s, (30, 30, 30), (9, 15), 2)
    return s


def pan():
    s = _nueva(32, 32)
    pygame.draw.rect(s, (161, 110, 60), (4, 10, 24, 16), border_radius=8)
    for x in (10, 16, 22):
        pygame.draw.line(s, (121, 85, 72), (x - 2, 13), (x + 2, 19), 2)
    return s


def arroz():
    s = _nueva(32, 32)
    pygame.draw.ellipse(s, (250, 250, 250), (5, 6, 22, 14))
    pygame.draw.polygon(s, (66, 165, 245), [(4, 14), (28, 14), (23, 27), (9, 27)])
    return s


# ----------------------------------------------------------------- enemigos
def hamburguesa(tam=32):
    s = _nueva(32, 32)
    pygame.draw.ellipse(s, (230, 150, 60), (2, 3, 28, 14))
    pygame.draw.rect(s, (102, 187, 106), (2, 14, 28, 4))
    pygame.draw.rect(s, (109, 76, 65), (3, 17, 26, 6), border_radius=2)
    pygame.draw.rect(s, (255, 213, 79), (2, 22, 28, 3))
    pygame.draw.rect(s, (230, 150, 60), (3, 24, 26, 6), border_radius=3)
    _cara(s, 16, 9, enojado=True)
    return pygame.transform.smoothscale(s, (tam, tam)) if tam != 32 else s


def pizza():
    s = _nueva(32, 32)
    pygame.draw.polygon(s, (255, 213, 79), [(2, 4), (30, 4), (16, 31)])
    pygame.draw.rect(s, (215, 155, 80), (1, 2, 30, 5), border_radius=2)
    for x, y in [(10, 10), (21, 11), (16, 19)]:
        pygame.draw.circle(s, (198, 40, 40), (x, y), 3)
    _cara(s, 16, 13, enojado=True)
    return s


def gaseosa():
    s = _nueva(32, 32)
    pygame.draw.rect(s, (211, 47, 47), (8, 4, 16, 26), border_radius=4)
    pygame.draw.rect(s, (189, 189, 189), (9, 2, 14, 4), border_radius=2)
    pygame.draw.rect(s, (255, 255, 255), (8, 20, 16, 4))
    _cara(s, 16, 12, enojado=True)
    return s


def papas():
    s = _nueva(32, 32)
    for x in range(7, 26, 4):
        pygame.draw.rect(s, (255, 213, 79), (x, 2, 3, 14))
    pygame.draw.polygon(s, (229, 57, 53), [(5, 12), (27, 12), (24, 30), (8, 30)])
    _cara(s, 16, 20, enojado=True, color=(255, 255, 255))
    return s


# ----------------------------------------------------------------- obstáculos
def carro(direccion, color):
    s = _nueva(56, 24)
    pygame.draw.rect(s, color, (0, 4, 56, 16), border_radius=6)
    pygame.draw.rect(s, color, (12, 0, 30, 10), border_radius=4)
    pygame.draw.rect(s, (187, 222, 251), (16, 2, 10, 6))
    pygame.draw.rect(s, (187, 222, 251), (29, 2, 10, 6))
    pygame.draw.circle(s, (33, 33, 33), (12, 21), 4)
    pygame.draw.circle(s, (33, 33, 33), (44, 21), 4)
    pygame.draw.rect(s, (255, 241, 118), (52, 8, 4, 5))
    return s if direccion > 0 else pygame.transform.flip(s, True, False)


def carrito():
    s = _nueva(32, 32)
    pygame.draw.rect(s, (158, 158, 158), (4, 6, 24, 16), 3)
    for x in range(10, 26, 5):
        pygame.draw.line(s, (158, 158, 158), (x, 6), (x, 22), 1)
    pygame.draw.line(s, (97, 97, 97), (2, 2), (6, 6), 3)
    pygame.draw.circle(s, (33, 33, 33), (9, 27), 3)
    pygame.draw.circle(s, (33, 33, 33), (24, 27), 3)
    return s


def caja():
    s = _nueva(32, 32)
    pygame.draw.rect(s, (161, 110, 60), (3, 6, 26, 22), border_radius=3)
    pygame.draw.rect(s, (121, 85, 72), (3, 6, 26, 22), 2, border_radius=3)
    f = pygame.font.SysFont("arial", 18, bold=True)
    t = f.render("?", True, (255, 235, 59))
    s.blit(t, t.get_rect(center=(16, 17)))
    return s


def charco(w, h):
    s = _nueva(w, h)
    pygame.draw.ellipse(s, (50, 40, 30, 200), (2, 6, w - 4, h - 12))
    pygame.draw.ellipse(s, (110, 90, 60, 160), (8, 10, w // 3, h // 5))
    return s


def piso_mojado(w, h):
    s = _nueva(w, h)
    pygame.draw.rect(s, (129, 212, 250, 130), (0, 0, w, h), border_radius=10)
    for i in range(3):
        pygame.draw.ellipse(s, (255, 255, 255, 140), (8 + i * 16, 10 + i * 12, 16, 6))
    pygame.draw.polygon(s, (255, 214, 0), [(w - 18, 4), (w - 4, 4), (w - 11, 20)])
    return s


IMAGENES_ALIMENTOS = {
    "Manzanita": manzanita, "Brócoli": brocoli, "Banano": banano, "Gota de Agua": agua,
    "Zanahoria": zanahoria, "Huevo": huevo, "Pescado": pescado, "Pan integral": pan, "Arroz": arroz,
}
IMAGENES_ENEMIGOS = {
    "Hamburguesón": hamburguesa, "Pizza Loca": pizza, "Gaseosín": gaseosa, "Papas Fritas": papas,
}


CARPETA_IMAGENES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "imagenes")


def imagen(ruta, alto=None, ancho=None):
    """Carga una imagen .png de la carpeta imagenes/ escalada a un alto (o ancho) y la guarda en memoria."""
    clave = ("archivo", ruta, alto, ancho)
    if clave not in _cache:
        img = pygame.image.load(os.path.join(CARPETA_IMAGENES, ruta)).convert_alpha()
        w, h = img.get_size()
        if alto:
            img = pygame.transform.smoothscale(img, (max(1, round(w * alto / h)), alto))
        elif ancho:
            img = pygame.transform.smoothscale(img, (ancho, max(1, round(h * ancho / w))))
        _cache[clave] = img
    return _cache[clave]


def obtener(nombre, *args):
    """Devuelve el dibujo de un personaje guardándolo en memoria para no redibujarlo."""
    clave = (nombre,) + args
    if clave not in _cache:
        if nombre in IMAGENES_ALIMENTOS:
            _cache[clave] = IMAGENES_ALIMENTOS[nombre]()
        elif nombre in IMAGENES_ENEMIGOS:
            _cache[clave] = IMAGENES_ENEMIGOS[nombre]()
        else:
            _cache[clave] = globals()[nombre](*args)
    return _cache[clave]
