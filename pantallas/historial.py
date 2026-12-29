"""Historial de partidas del usuario (leído de datos/partidas.txt)."""
import pygame

import persistencia
import ui
from config import ANCHO, FPS, VERDE, VERDE_OSCURO, NEGRO, GRIS, ROJO, BLANCO

COLUMNAS = [("Fecha", 150), ("Nivel", 80), ("Puntaje", 100), ("Salud", 80), ("Resultado", 130), ("Diagnóstico", 220)]


def ejecutar(ventana, reloj, sesion):
    partidas = persistencia.leer_historial(sesion["usuario"])
    b_volver = ui.Boton("Volver", (ANCHO // 2, 580), color=GRIS)
    ancho_tabla = sum(a for _, a in COLUMNAS)
    x0 = (ANCHO - ancho_tabla) // 2

    while True:
        for evento in ui.eventos():
            if ui.evento_salir(evento):
                return "SALIR"
            if b_volver.clic(evento) or (evento.type == pygame.KEYDOWN and evento.key in (pygame.K_ESCAPE, pygame.K_RETURN)):
                return "MENU"

        ui.fondo(ventana, "Historial de partidas")
        ui.texto(ventana, f"Jugador: {sesion['usuario']}  ·  últimas {len(partidas)} partidas", 18, VERDE, (ANCHO // 2, 115))
        y = 145
        x = x0
        pygame.draw.rect(ventana, VERDE, (x0, y, ancho_tabla, 34), border_radius=6)
        for nombre, ancho in COLUMNAS:
            ui.texto(ventana, nombre, 17, BLANCO, (x + ancho // 2, y + 17), negrita=True)
            x += ancho
        if not partidas:
            ui.texto(ventana, "Todavía no has jugado. ¡Inicia una partida!", 22, GRIS, (ANCHO // 2, 300))
        for i, (fecha, _, nivel, puntaje, salud, resultado, diag) in enumerate(partidas):
            y = 179 + i * 34
            pygame.draw.rect(ventana, (255, 255, 255) if i % 2 == 0 else (232, 245, 233), (x0, y, ancho_tabla, 34))
            x = x0
            for (_, ancho), valor in zip(COLUMNAS, [fecha, nivel, puntaje, salud, resultado, diag]):
                color = NEGRO
                if valor == "VICTORIA":
                    color = VERDE_OSCURO
                elif valor == "DERROTA":
                    color = ROJO
                ui.texto(ventana, valor, 16, color, (x + ancho // 2, y + 17))
                x += ancho
        b_volver.dibujar(ventana)
        pygame.display.flip()
        reloj.tick(FPS)
