"""Selección de nivel (el Nivel 2 se desbloquea al ganar el Nivel 1)."""
import pygame

import persistencia
import sprites
import ui
from config import ANCHO, FPS, VERDE, VERDE_OSCURO, NEGRO, GRIS, AZUL, TIEMPO_NIVEL, DIFICULTADES

NIVELES = [
    (1, "Calles de Bitópolis", "Recoge 7 alimentos sanos y llega al colegio. Cuidado con los carros y los semáforos.", "Manzanita"),
    (2, "Rescate de la princesa", "Junta 60 puntos, vence al Mega-Combo con 5 frutas (F o clic) y rescata a la Princesa Nutri.", "Brócoli"),
]


def ejecutar(ventana, reloj, sesion):
    maximo = persistencia.nivel_desbloqueado(sesion["usuario"])
    _, extra = DIFICULTADES[sesion["config"]["dificultad"]]
    tarjetas = [pygame.Rect(110 + i * 380, 125, 360, 390) for i in range(2)]
    botones = [ui.Boton(f"Jugar nivel {n}", (r.centerx, r.bottom - 40), ancho=240, activo=(n <= maximo))
               for (n, *_), r in zip(NIVELES, tarjetas)]
    b_volver = ui.Boton("Volver", (ANCHO // 2, 570), color=GRIS)
    menu = ui.MenuBotones(botones + [b_volver])

    while True:
        for evento in ui.eventos():
            if ui.evento_salir(evento):
                return "SALIR"
            ui.tecla_silencio(evento)
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                return "MENU"
            elegido = menu.manejar(evento)
            if elegido == "Volver":
                return "MENU"
            if elegido:
                ui.obtener_audio().efecto("boton")
                sesion["nivel"] = int(elegido[-1])
                return "JUEGO"

        ui.fondo(ventana, "Elige un nivel")
        for (n, nombre, desc, icono), r, b in zip(NIVELES, tarjetas, botones):
            bloqueado = n > maximo
            ui.panel(ventana, r, (245, 245, 245) if bloqueado else (255, 255, 255))
            ui.texto(ventana, f"Nivel {n}", 30, GRIS if bloqueado else VERDE_OSCURO, (r.centerx, r.y + 35), negrita=True)
            ui.texto(ventana, nombre, 22, GRIS if bloqueado else VERDE, (r.centerx, r.y + 72))
            img = pygame.transform.scale(sprites.obtener(icono), (64, 64))
            if bloqueado:
                img.set_alpha(80)
            ventana.blit(img, (r.centerx - 32, r.y + 95))
            ui.texto_parrafo(ventana, desc, 17, GRIS if bloqueado else NEGRO, pygame.Rect(r.x + 25, r.y + 170, r.width - 50, 80))
            tiempo = TIEMPO_NIVEL[n] + extra
            ui.texto(ventana, f"Tiempo: {tiempo} s  ·  {sesion['config']['dificultad']}", 16, AZUL, (r.centerx, r.y + 275))
            if bloqueado:
                ui.texto(ventana, "Bloqueado: gana el Nivel 1", 18, GRIS, (r.centerx, r.y + 308), negrita=True)
        menu.dibujar(ventana)
        pygame.display.flip()
        reloj.tick(FPS)
