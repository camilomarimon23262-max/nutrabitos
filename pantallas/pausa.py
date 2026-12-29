"""Menú de pausa que se dibuja encima del juego."""
import math

import pygame

import ui
from config import ANCHO, ALTO, FPS, VERDE, VERDE_OSCURO, AZUL, GRIS


def ejecutar(ventana, reloj):
    """Devuelve 'CONTINUAR', 'REINICIAR', 'MENU' o 'SALIR'."""
    fondo_juego = ventana.copy()
    velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    velo.fill((10, 30, 15, 160))
    caja = pygame.Rect(ANCHO // 2 - 200, 130, 400, 380)
    menu = ui.MenuBotones([
        ui.Boton("Continuar", (ANCHO // 2, 300), ancho=300, color=VERDE),
        ui.Boton("Reiniciar nivel", (ANCHO // 2, 370), ancho=300, color=AZUL),
        ui.Boton("Volver al menú", (ANCHO // 2, 440), ancho=300, color=GRIS),
    ])
    while True:
        for evento in ui.eventos():
            if ui.evento_salir(evento):
                return "SALIR"
            ui.tecla_silencio(evento)
            if evento.type == pygame.KEYDOWN and evento.key in (pygame.K_ESCAPE, pygame.K_p):
                return "CONTINUAR"
            elegido = menu.manejar(evento)
            if elegido == "Continuar":
                return "CONTINUAR"
            if elegido == "Reiniciar nivel":
                return "REINICIAR"
            if elegido == "Volver al menú":
                return "MENU"
        t = pygame.time.get_ticks() / 1000
        ventana.blit(fondo_juego, (0, 0))
        ventana.blit(velo, (0, 0))
        ui.tarjeta(ventana, caja)
        # ícono de pausa animado
        cy = 190 + 3 * math.sin(t * 3)
        pygame.draw.circle(ventana, (232, 245, 233), (ANCHO // 2, int(cy)), 34)
        pygame.draw.rect(ventana, VERDE_OSCURO, (ANCHO // 2 - 13, cy - 15, 9, 30), border_radius=3)
        pygame.draw.rect(ventana, VERDE_OSCURO, (ANCHO // 2 + 4, cy - 15, 9, 30), border_radius=3)
        ui.texto(ventana, "Juego en pausa", 28, VERDE_OSCURO, (ANCHO // 2, 245), negrita=True)
        menu.dibujar(ventana)
        ui.texto(ventana, "Presiona P o ESC para continuar  ·  F11: pantalla completa", 15, (230, 240, 232), (ANCHO // 2, 545))
        pygame.display.flip()
        reloj.tick(FPS)
