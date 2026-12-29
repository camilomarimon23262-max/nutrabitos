import math
import random

import pygame

from ayudas import ANCHO, ALTO, ventana


_textos = []
_particulas = []
_temblor_hasta = 0
_destello_hasta = 0


def reiniciar_efectos():
    global _temblor_hasta, _destello_hasta
    _textos.clear()
    _particulas.clear()
    _temblor_hasta = 0
    _destello_hasta = 0


def mostrar_recompensa(posicion, texto, color):
    ahora = pygame.time.get_ticks()
    _textos.append({"pos": posicion, "texto": texto, "color": color, "inicio": ahora})
    for _ in range(12):
        angulo = random.random() * math.tau
        velocidad = random.uniform(1.2, 3.2)
        _particulas.append({
            "x": float(posicion[0]),
            "y": float(posicion[1]),
            "vx": math.cos(angulo) * velocidad,
            "vy": math.sin(angulo) * velocidad,
            "color": color,
            "inicio": ahora,
        })


def notificar_dano():
    global _temblor_hasta, _destello_hasta
    ahora = pygame.time.get_ticks()
    _temblor_hasta = ahora + 200
    _destello_hasta = ahora + 230


def dibujar_efectos(aplicar_temblor=False):
    ahora = pygame.time.get_ticks()
    fuente = pygame.font.SysFont("arial", 25, bold=True)
    activos = []
    for efecto in _textos:
        edad = ahora - efecto["inicio"]
        if edad >= 850:
            continue
        imagen = fuente.render(efecto["texto"], True, efecto["color"])
        imagen.set_alpha(max(0, 255 - round(edad * 255 / 850)))
        ventana.blit(imagen, (round(efecto["pos"][0]), round(efecto["pos"][1] - edad * 0.045)))
        activos.append(efecto)
    _textos[:] = activos

    particulas_activas = []
    escala = min(ANCHO / 800, ALTO / 608)
    for particula in _particulas:
        edad = ahora - particula["inicio"]
        if edad >= 450:
            continue
        particula["x"] += particula["vx"]
        particula["y"] += particula["vy"]
        radio = max(1, round(4 * escala * (1 - edad / 450)))
        pygame.draw.circle(
            ventana, particula["color"], (round(particula["x"]), round(particula["y"])), radio
        )
        particulas_activas.append(particula)
    _particulas[:] = particulas_activas

    if ahora < _destello_hasta:
        borde = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        pygame.draw.rect(borde, (245, 35, 40, 100), borde.get_rect(), max(8, ANCHO // 100))
        ventana.blit(borde, (0, 0))

    if aplicar_temblor and ahora < _temblor_hasta:
        marco = ventana.copy()
        ventana.fill((12, 12, 16))
        escala = min(ANCHO / 800, ALTO / 608)
        ventana.blit(
            marco,
            (round(random.randint(-6, 6) * escala), round(random.randint(-5, 5) * escala))
        )
