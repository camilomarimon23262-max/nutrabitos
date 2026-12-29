"""Menú principal."""
import math

import pygame

import sprites
import ui
from config import ANCHO, FPS, VERDE, VERDE_OSCURO, AZUL, NARANJA, GRIS, ROJO

OPCIONES = {
    "Iniciar partida": "NIVELES",
    "Historia": "HISTORIA",
    "Opciones": "OPCIONES",
    "Manual": "MANUAL",
    "Historial": "HISTORIAL",
    "Cerrar sesión": "LOGIN",
    "Salir": "SALIR",
}


def ejecutar(ventana, reloj, sesion):
    if sesion.pop("mostrar_manual", False):
        return "MANUAL"
    colores = [VERDE, (0, 137, 123), AZUL, NARANJA, (123, 31, 162), GRIS, ROJO]
    botones = [ui.Boton(t, (ANCHO // 2, 200 + i * 60), alto=48, color=c) for i, (t, c) in enumerate(zip(OPCIONES, colores))]
    menu = ui.MenuBotones(botones)

    while True:
        for evento in ui.eventos():
            if ui.evento_salir(evento):
                return "SALIR"
            ui.tecla_silencio(evento)
            elegido = menu.manejar(evento)
            if elegido:
                ui.obtener_audio().efecto("boton")
                if elegido == "Cerrar sesión":
                    sesion["usuario"] = None
                    sesion.pop("historia_vista", None)
                if elegido == "Iniciar partida" and not sesion.get("historia_vista"):
                    sesion["despues_historia"] = "NIVELES"      # la primera vez se cuenta la historia
                    return "HISTORIA"
                return OPCIONES[elegido]

        t = pygame.time.get_ticks() / 1000
        ui.fondo(ventana)
        ui.texto_sombra(ventana, "NUTRÁBITOS", 60, VERDE_OSCURO, (ANCHO // 2, 80))
        ui.texto(ventana, f"¡Hola, {sesion['usuario']}! ¿Listo para recuperar Bitópolis?", 22, VERDE, (ANCHO // 2, 140))
        menu.dibujar(ventana)
        # personajes decorativos que flotan
        ventana.blit(sprites.obtener("nutri", 128), (90, 250 + 10 * math.sin(t * 2)))
        ventana.blit(sprites.dona_fruta(120), (80, 420))
        for i, nombre in enumerate(["Hamburguesón", "Pizza Loca", "Gaseosín", "Papas Fritas"]):
            img = pygame.transform.scale(sprites.obtener(nombre), (64, 64))
            ventana.blit(img, (760 + (i % 2) * 80, 230 + (i // 2) * 110 + 8 * math.sin(t * 3 + i)))
        for i, nombre in enumerate(["Manzanita", "Brócoli", "Banano", "Gota de Agua"]):
            img = pygame.transform.scale(sprites.obtener(nombre), (48, 48))
            ventana.blit(img, (760 + (i % 2) * 80, 470 + (i // 2) * 60))
        ui.texto(ventana, "M: silenciar", 14, GRIS, (ANCHO - 60, 620))
        pygame.display.flip()
        reloj.tick(FPS)
