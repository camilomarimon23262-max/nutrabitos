"""Pantalla de opciones: dificultad, volumen, controles y pantalla completa."""
import pygame

import persistencia
import ui
from config import ANCHO, FPS, VERDE, VERDE_OSCURO, NEGRO, GRIS, AMARILLO, DIFICULTADES

FILAS = [
    ("Dificultad", "dificultad", list(DIFICULTADES)),
    ("Volumen de música", "volumen_musica", list(range(11))),
    ("Volumen de efectos", "volumen_efectos", list(range(11))),
    ("Controles", "controles", ["Flechas", "WASD"]),
    ("Pantalla completa", "pantalla_completa", ["No", "Sí"]),
]


def ejecutar(ventana, reloj, sesion):
    config = dict(sesion["config"])
    seleccion = 0
    b_guardar = ui.Boton("Guardar", (ANCHO // 2 - 150, 560), ancho=260)
    b_volver = ui.Boton("Volver", (ANCHO // 2 + 150, 560), ancho=260, color=GRIS)
    flechas = []                       # (rect, fila, paso)
    mensaje = ""
    audio = ui.obtener_audio()

    def cambiar(fila, paso):
        _, clave, valores = FILAS[fila]
        i = valores.index(config[clave]) if config[clave] in valores else 0
        config[clave] = valores[(i + paso) % len(valores)]
        audio.configurar(config)
        audio.efecto("boton")
        if clave == "pantalla_completa":
            ui.aplicar_pantalla(config)                 # se ve el cambio de inmediato

    while True:
        for evento in ui.eventos():
            if ui.evento_salir(evento):
                return "SALIR"
            if b_volver.clic(evento) or (evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE):
                audio.configurar(sesion["config"])        # descarta cambios
                ui.aplicar_pantalla(sesion["config"])
                return "MENU"
            if b_guardar.clic(evento) or (evento.type == pygame.KEYDOWN and evento.key == pygame.K_RETURN):
                sesion["config"] = config
                persistencia.guardar_config(sesion["usuario"], config)
                ui.aplicar_pantalla(config)
                return "MENU"
            if evento.type == pygame.KEYDOWN:
                if evento.key in (pygame.K_DOWN, pygame.K_s):
                    seleccion = (seleccion + 1) % len(FILAS)
                elif evento.key in (pygame.K_UP, pygame.K_w):
                    seleccion = (seleccion - 1) % len(FILAS)
                elif evento.key in (pygame.K_RIGHT, pygame.K_d):
                    cambiar(seleccion, 1)
                elif evento.key in (pygame.K_LEFT, pygame.K_a):
                    cambiar(seleccion, -1)
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                for rect, fila, paso in flechas:
                    if rect.collidepoint(evento.pos):
                        seleccion = fila
                        cambiar(fila, paso)
        # si se usó F11 o el botón de la esquina, la opción se actualiza sola
        config["pantalla_completa"] = "Sí" if ui.es_pantalla_completa() else "No"

        ui.fondo(ventana, "Opciones")
        ui.panel(ventana, pygame.Rect(150, 120, ANCHO - 300, 390))
        flechas = []
        for i, (etiqueta, clave, _) in enumerate(FILAS):
            y = 165 + i * 70
            if i == seleccion:
                pygame.draw.rect(ventana, (232, 245, 233), (170, y - 26, ANCHO - 340, 52), border_radius=10)
                pygame.draw.rect(ventana, AMARILLO, (170, y - 26, ANCHO - 340, 52), 2, border_radius=10)
            ui.texto(ventana, etiqueta, 24, VERDE_OSCURO, (200, y - 15), centro=False, negrita=True)
            izq = pygame.Rect(560, y - 18, 36, 36)
            der = pygame.Rect(750, y - 18, 36, 36)
            for r, s, paso in [(izq, "<", -1), (der, ">", 1)]:
                pygame.draw.rect(ventana, VERDE, r, border_radius=8)
                ui.texto(ventana, s, 24, (255, 255, 255), r.center, negrita=True)
                flechas.append((r, i, paso))
            valor = config[clave]
            if isinstance(valor, int):
                pygame.draw.rect(ventana, (220, 220, 220), (608, y - 6, 130, 12), border_radius=6)
                pygame.draw.rect(ventana, VERDE, (608, y - 6, 13 * valor, 12), border_radius=6)
            else:
                ui.texto(ventana, valor, 22, NEGRO, (673, y))
        ui.texto(ventana, "Flechas: elegir y cambiar · Enter: guardar · Esc: volver", 16, GRIS, (ANCHO // 2, 490))
        b_guardar.dibujar(ventana)
        b_volver.dibujar(ventana)
        if mensaje:
            ui.texto(ventana, mensaje, 18, VERDE, (ANCHO // 2, 610))
        pygame.display.flip()
        reloj.tick(FPS)
