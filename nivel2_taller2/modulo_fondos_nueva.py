import pygame

from ayudas import *


def fondo_nuevo(color_base, color_panel, decoracion="hojas"):
    ventana.fill(color_base)

    capa = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    for i in range(12):
        x = (i * 197 + 80) % ANCHO
        y = (i * 113 + 55) % ALTO
        radio = 18 + (i % 4) * 8

        if decoracion == "hojas":
            pygame.draw.circle(capa, (90, 175, 125, 38), (x, y), radio)
            pygame.draw.circle(capa, (180, 220, 150, 30), (x + 18, y - 12), radio // 2)
        elif decoracion == "ajustes":
            pygame.draw.rect(capa, (130, 160, 210, 28), (x - 35, y - 35, 70, 70), border_radius=14)
        elif decoracion == "corona":
            pygame.draw.polygon(capa, (255, 225, 120, 25), [
                (x - 30, y + 18),
                (x - 18, y - 25),
                (x, y + 8),
                (x + 18, y - 25),
                (x + 30, y + 18),
            ])
        elif decoracion == "corazon":
            pygame.draw.circle(capa, (255, 170, 180, 20), (x - 12, y), 18)
            pygame.draw.circle(capa, (255, 170, 180, 20), (x + 12, y), 18)
            pygame.draw.polygon(capa, (255, 170, 180, 20), [
                (x - 28, y),
                (x + 28, y),
                (x, y + 38),
            ])
        else:
            pygame.draw.circle(capa, (170, 210, 205, 28), (x, y), radio)

    ventana.blit(capa, (0, 0))
