"""Dibuja a Mateo (personaje principal del Nivel 2) en pixel art.

Crea nivel2_taller2/imagenes/mateo/ con el mismo formato que el sprite de Junko:
  - spritesheet_nutrabitos.png: 4 filas x 4 cuadros de 32x40
    (fila 0: derecha, fila 1: izquierda, fila 2: de frente/bajando, fila 3: de espaldas/subiendo)
  - esperando/  (quieto de frente)   y   esperando2/ (quieto de espaldas)
Ejecutar:  python herramientas/generar_mateo.py
"""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame

BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "nivel2_taller2", "imagenes", "mateo")
W, H = 32, 40

PIEL = (247, 205, 165)
PIEL_SOMBRA = (222, 170, 130)
PELO = (52, 36, 30)
PELO_LUZ = (88, 62, 48)
BUZO = (38, 40, 50)
BUZO_LUZ = (66, 70, 84)
CORDON = (235, 235, 235)
JEAN = (52, 86, 150)
JEAN_SOMBRA = (38, 62, 112)
TENIS = (245, 245, 245)
SUELA = (200, 50, 50)
OJO = (25, 25, 30)
CONTORNO = (20, 20, 26)


def nueva():
    return pygame.Surface((W, H), pygame.SRCALPHA)


def r(s, x, y, w, h, c):
    pygame.draw.rect(s, c, (x, y, w, h))


def piernas_frente(s, paso):
    # paso: -1, 0, 1 (qué pierna va adelante)
    izq = 1 if paso == -1 else 0
    der = 1 if paso == 1 else 0
    r(s, 11, 27, 4, 8 - izq, JEAN); r(s, 17, 27, 4, 8 - der, JEAN)
    r(s, 11, 27, 1, 8 - izq, JEAN_SOMBRA); r(s, 20, 27, 1, 8 - der, JEAN_SOMBRA)
    r(s, 10, 35 - izq, 5, 3, TENIS); r(s, 17, 35 - der, 5, 3, TENIS)
    r(s, 10, 37 - izq, 5, 1, SUELA); r(s, 17, 37 - der, 5, 1, SUELA)


def frente(paso=0, espalda=False):
    s = nueva()
    piernas_frente(s, paso)
    # brazos (se balancean al caminar)
    bi, bd = (1, -1) if paso == 1 else (-1, 1) if paso == -1 else (0, 0)
    r(s, 7, 17 + bi, 3, 9, BUZO); r(s, 22, 17 + bd, 3, 9, BUZO)
    r(s, 7, 26 + bi, 3, 2, PIEL if not espalda else PIEL_SOMBRA)
    r(s, 22, 26 + bd, 3, 2, PIEL if not espalda else PIEL_SOMBRA)
    # buzo (torso)
    r(s, 10, 16, 12, 12, BUZO)
    r(s, 10, 16, 12, 1, BUZO_LUZ)
    if not espalda:
        r(s, 13, 17, 1, 4, CORDON); r(s, 18, 17, 1, 4, CORDON)        # cordones
        r(s, 12, 23, 8, 3, BUZO_LUZ)                                     # bolsillo
    else:
        r(s, 11, 15, 10, 4, BUZO_LUZ)                                    # capucha
    # cuello y cabeza
    r(s, 14, 14, 4, 2, PIEL_SOMBRA)
    if not espalda:
        r(s, 10, 5, 12, 10, PIEL)
        r(s, 10, 13, 12, 2, PIEL_SOMBRA)
        r(s, 12, 9, 2, 2, OJO); r(s, 18, 9, 2, 2, OJO)                   # ojos
        r(s, 12, 9, 1, 1, (255, 255, 255)); r(s, 18, 9, 1, 1, (255, 255, 255))
        r(s, 14, 12, 4, 1, (170, 90, 70))                                # sonrisa
        # pelo desordenado
        r(s, 9, 2, 14, 5, PELO)
        for x, h in ((9, 3), (12, 2), (15, 3), (19, 2), (22, 3)):
            r(s, x, 6, 2, h, PELO)
        r(s, 11, 1, 3, 2, PELO); r(s, 17, 0, 3, 3, PELO); r(s, 14, 1, 2, 2, PELO_LUZ)
        r(s, 9, 6, 1, 5, PELO); r(s, 22, 6, 1, 5, PELO)
    else:
        r(s, 9, 1, 14, 13, PELO)
        r(s, 11, 0, 3, 2, PELO); r(s, 17, 0, 3, 2, PELO)
        r(s, 12, 4, 6, 2, PELO_LUZ)
        r(s, 9, 11, 1, 2, PIEL_SOMBRA); r(s, 22, 11, 1, 2, PIEL_SOMBRA)  # orejas
    return s


def lado(paso=0):
    """Mirando a la derecha."""
    s = nueva()
    # piernas: una adelante y otra atrás
    adelante = {0: 0, 1: 2, 2: 0, 3: -2}[paso]
    r(s, 14 + adelante, 27, 4, 8, JEAN)
    r(s, 14 - adelante, 27, 4, 8, JEAN_SOMBRA)
    r(s, 14 - adelante, 35, 5, 3, (220, 220, 220)); r(s, 14 - adelante, 37, 5, 1, SUELA)
    r(s, 14 + adelante, 35, 6, 3, TENIS); r(s, 14 + adelante, 37, 6, 1, SUELA)
    # brazo de atrás
    r(s, 14 - adelante // 2, 17, 3, 9, BUZO_LUZ)
    # torso
    r(s, 11, 16, 10, 12, BUZO)
    r(s, 11, 15, 4, 5, BUZO_LUZ)                                         # capucha atrás
    # brazo de adelante
    r(s, 15 + adelante // 2, 17, 3, 9, BUZO)
    r(s, 15 + adelante // 2, 26, 3, 2, PIEL)
    # cabeza de perfil
    r(s, 14, 14, 4, 2, PIEL_SOMBRA)
    r(s, 11, 5, 11, 10, PIEL)
    r(s, 22, 9, 1, 2, PIEL)                                               # nariz
    r(s, 18, 9, 2, 2, OJO); r(s, 19, 9, 1, 1, (255, 255, 255))
    r(s, 18, 12, 3, 1, (170, 90, 70))
    r(s, 10, 2, 12, 5, PELO)
    r(s, 9, 4, 4, 9, PELO)                                                # pelo atrás
    r(s, 8, 5, 2, 3, PELO); r(s, 12, 0, 3, 3, PELO); r(s, 16, 1, 4, 2, PELO)
    r(s, 20, 5, 3, 2, PELO)                                               # flequillo
    r(s, 13, 9, 2, 2, PIEL_SOMBRA)                                        # oreja
    r(s, 14, 2, 3, 1, PELO_LUZ)
    return s


def guardar():
    pygame.init()
    pygame.display.set_mode((1, 1))
    os.makedirs(os.path.join(BASE, "esperando"), exist_ok=True)
    os.makedirs(os.path.join(BASE, "esperando2"), exist_ok=True)
    filas = [
        [lado(i) for i in range(4)],                                          # derecha
        [pygame.transform.flip(lado(i), True, False) for i in range(4)],      # izquierda
        [frente(p) for p in (0, 1, 0, -1)],                                   # bajando (de frente)
        [frente(p, espalda=True) for p in (0, 1, 0, -1)],                     # subiendo (de espaldas)
    ]
    hoja = pygame.Surface((W * 4, H * 4), pygame.SRCALPHA)
    for f, fila in enumerate(filas):
        for c, cuadro in enumerate(fila):
            hoja.blit(cuadro, (c * W, f * H))
    pygame.image.save(hoja, os.path.join(BASE, "spritesheet_nutrabitos.png"))
    # quieto: respira subiendo y bajando un pixel
    for carpeta, espalda in (("esperando", False), ("esperando2", True)):
        for i in range(4):
            cuadro = nueva()
            cuadro.blit(frente(0, espalda), (0, 1 if i in (1, 2) else 0))
            recorte = cuadro.subsurface(cuadro.get_bounding_rect()).copy()
            pygame.image.save(recorte, os.path.join(BASE, carpeta, f"{i + 1}.png"))
    grande = pygame.transform.scale(hoja, (W * 4 * 4, H * 4 * 4))
    return grande


if __name__ == "__main__":
    vista = guardar()
    pygame.image.save(vista, os.path.join(BASE, "vista_previa.png"))
    print("Mateo listo en", BASE)
