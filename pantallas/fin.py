"""Pantallas de VICTORIA y DERROTA."""
import math
import random

import pygame

import sprites
import ui
from config import ANCHO, FPS, VERDE, VERDE_OSCURO, ROJO, NEGRO, GRIS, AZUL, AMARILLO

CONSEJOS = [
    "Desayunar te da energía para toda la mañana.",
    "Lleva una fruta en el morral para los ratos entre clases.",
    "El agua es mejor que la gaseosa para calmar la sed.",
    "Un plato balanceado tiene fruta, verdura, proteína y cereal.",
    "Las papas fritas y las hamburguesas son para ocasiones especiales, no para todos los días.",
    "Comer a tiempo te ayuda a concentrarte mejor en clase.",
]


def ejecutar(ventana, reloj, sesion, estado):
    r = sesion["resultado"]
    gano = estado == "VICTORIA"
    final_del_juego = gano and r["nivel"] == 2
    consejo = random.choice(CONSEJOS)
    textos = []
    if gano and r["nivel"] == 1:
        textos.append(("Siguiente nivel", VERDE))
    textos.append(("Jugar de nuevo" if gano else "Reintentar", AZUL))
    textos.append(("Menú principal", GRIS))
    menu = ui.MenuBotones([ui.Boton(t, (ANCHO // 2 + (i - (len(textos) - 1) / 2) * 260, 570), ancho=240, color=c)
                           for i, (t, c) in enumerate(textos)])
    confeti = [(random.randint(0, ANCHO), random.randint(-640, 0), random.choice([VERDE, AMARILLO, ROJO, AZUL]),
                random.uniform(60, 140)) for _ in range(80)]

    while True:
        for evento in ui.eventos():
            if ui.evento_salir(evento):
                return "SALIR"
            ui.tecla_silencio(evento)
            elegido = menu.manejar(evento)
            if elegido == "Siguiente nivel":
                sesion["nivel"] = 2
                return "JUEGO"
            if elegido in ("Jugar de nuevo", "Reintentar"):
                return "JUEGO"
            if elegido == "Menú principal":
                return "MENU"

        t = pygame.time.get_ticks() / 1000
        ui.fondo(ventana)
        if gano:
            for x, y0, c, vel in confeti:
                y = (y0 + t * vel) % 700 - 30
                pygame.draw.rect(ventana, c, (x + 10 * math.sin(t * 2 + x), y, 8, 12))
            titulo = "¡Rescataste a la Princesa Nutri!" if final_del_juego else "¡Ganaste el Nivel 1!"
            ui.texto(ventana, titulo, 40, VERDE_OSCURO, (ANCHO // 2, 80), negrita=True)
            if final_del_juego:
                ventana.blit(sprites.obtener("nutri", 130), (ANCHO // 2 - 140, 125 + 6 * math.sin(t * 4)))
                princesa = sprites.imagen("princesa/celebrar.png", alto=150)
                ventana.blit(princesa, (ANCHO // 2 + 20, 115 + 6 * math.sin(t * 4 + 1)))
            else:
                ventana.blit(sprites.obtener("nutri", 140), (ANCHO // 2 - 70, 110 + 6 * math.sin(t * 4)))
        else:
            ui.texto(ventana, "Perdiste", 52, ROJO, (ANCHO // 2, 75), negrita=True)
            ui.texto(ventana, r["causa"], 26, NEGRO, (ANCHO // 2, 125))
            img = sprites.imagen("jefe/ataque.png", alto=130)
            ventana.blit(img, img.get_rect(midtop=(ANCHO // 2, 145)))

        panel = pygame.Rect(ANCHO // 2 - 300, 280, 600, 230)
        ui.panel(ventana, panel)
        datos = [("Nivel", r["nivel"]), ("Puntaje", r["puntaje"]), ("Salud final", int(r["salud"])),
                 ("Tiempo usado", f"{int(r['tiempo'])} s"), ("Diagnóstico", r["diagnostico"])]
        for i, (k, v) in enumerate(datos):
            y = 305 + i * 32
            ui.texto(ventana, k + ":", 20, VERDE_OSCURO, (panel.x + 60, y - 12), centro=False, negrita=True)
            ui.texto(ventana, v, 20, NEGRO, (panel.x + 260, y - 12), centro=False)
        ui.texto(ventana, "Consejo de Doña Fruta: " + consejo, 16, GRIS, (ANCHO // 2, 485))
        ui.texto(ventana, "Partida guardada en datos/partidas.txt", 14, GRIS, (ANCHO // 2, 620))
        menu.dibujar(ventana)
        pygame.display.flip()
        reloj.tick(FPS)
