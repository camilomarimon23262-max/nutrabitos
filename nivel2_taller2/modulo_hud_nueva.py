import pygame

from ayudas import *


sprite_corazon = pygame.image.load("./imagenes/iconos/heart_full.png").convert_alpha()
sprite_corazon_vacio = pygame.image.load("./imagenes/iconos/heart_empty.png").convert_alpha()
sprite_pausa = pygame.image.load("./imagenes/iconos/pause.png").convert_alpha()


def dibujar_hud_nueva(nombre, nivel, puntaje, salud, segundos_habilidad=0, municion=0):
    panel = pygame.Rect(20, 20, min(420, ANCHO - 40), 88)
    pygame.draw.rect(ventana, (10, 35, 40), panel, border_radius=12)
    pygame.draw.rect(ventana, (210, 230, 220), panel, 2, border_radius=12)

    fuente = pygame.font.SysFont(arial, 21)
    ventana.blit(fuente.render(f"Jugador: {nombre}", True, blanco), (36, 30))
    ventana.blit(fuente.render(f"Nivel {nivel}", True, blanco), (36, 58))
    ventana.blit(fuente.render(f"Puntos: {puntaje}", True, (255, 220, 100)), (36, 82))
    if municion:
        ventana.blit(
            fuente.render(f"F - Comida: {municion}", True, (150, 255, 150)),
            (36, 110),
        )

    barra_fondo = pygame.Rect(ANCHO - 330, 25, 290, 26)
    pygame.draw.rect(ventana, (80, 60, 60), barra_fondo, border_radius=8)
    barra_salud = pygame.Rect(ANCHO - 330, 25, 290 * salud // 100, 26)
    pygame.draw.rect(ventana, (80, 190, 100), barra_salud, border_radius=8)
    ventana.blit(fuente.render(f"Salud: {salud}%", True, blanco), (ANCHO - 330, 58))

    llenos = max(0, min(5, round(salud / 20)))
    for i in range(5):
        icono = sprite_corazon if i < llenos else sprite_corazon_vacio
        ventana.blit(
            pygame.transform.scale(icono, (32, 32)),
            (ANCHO - 330 + i * 38, 84)
        )

    if segundos_habilidad:
        habilidad = pygame.font.SysFont(arial, 19).render(
            f"VELOCIDAD EXTRA: {segundos_habilidad}s",
            True,
            (255, 230, 100)
        )
        ventana.blit(habilidad, (ANCHO - habilidad.get_width() - 34, 122))

    boton_pausa = pygame.Rect(ANCHO - 72, 14, 52, 52)
    hover = boton_pausa.collidepoint(pygame.mouse.get_pos())
    pygame.draw.circle(
        ventana,
        (65, 120, 180) if hover else (45, 85, 125),
        boton_pausa.center,
        30
    )
    ventana.blit(
        pygame.transform.scale(sprite_pausa, (44, 44)),
        sprite_pausa.get_rect(center=boton_pausa.center)
    )
    return boton_pausa
