"""
NUTRÁBITOS - Videojuego educativo sobre hábitos de alimentación saludable.

Mapas diseñados en Tiled (carpeta mapas/) y lógica programada en Python con Pygame.
Ejecutar desde Visual Studio Code:   python main.py
"""
import pygame

import juego
import ui
from config import ANCHO, ALTO, TITULO
from pantallas import login, menu, opciones, manual, historial, niveles_menu, fin


def main():
    pygame.init()
    pygame.display.set_mode((ANCHO, ALTO), pygame.SCALED)
    pygame.display.set_caption(TITULO)
    pygame.key.start_text_input()
    reloj = pygame.time.Clock()
    ui.obtener_audio()
    sesion = {"usuario": None, "nivel": 1, "config": None, "resultado": None}
    ui.sesion_actual = sesion               # para guardar la pantalla completa (F11) del usuario
    estado = "LOGIN"

    while estado != "SALIR":                 # ciclo de la aplicación (máquina de estados)
        ventana = pygame.display.get_surface()
        if estado == "LOGIN":
            estado = login.ejecutar(ventana, reloj, sesion)
        elif estado == "REGISTRO":
            estado = login.ejecutar_registro(ventana, reloj, sesion)
        elif estado == "MENU":
            estado = menu.ejecutar(ventana, reloj, sesion)
        elif estado == "OPCIONES":
            estado = opciones.ejecutar(ventana, reloj, sesion)
        elif estado == "MANUAL":
            estado = manual.ejecutar(ventana, reloj, sesion)
        elif estado == "HISTORIAL":
            estado = historial.ejecutar(ventana, reloj, sesion)
        elif estado == "NIVELES":
            estado = niveles_menu.ejecutar(ventana, reloj, sesion)
        elif estado == "HISTORIA":
            import nivel_taller2
            estado = nivel_taller2.ver_historia(ventana, reloj, sesion)
        elif estado == "JUEGO":
            estado = juego.ejecutar(ventana, reloj, sesion)
        elif estado in ("VICTORIA", "DERROTA"):
            estado = fin.ejecutar(ventana, reloj, sesion, estado)
        else:
            estado = "MENU"

    pygame.quit()


if __name__ == "__main__":
    main()
