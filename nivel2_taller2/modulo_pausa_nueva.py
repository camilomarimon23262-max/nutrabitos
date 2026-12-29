import pygame

from ayudas import *


def dibujar_menu_pausa_nueva(eventos):
    oscurecer = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    oscurecer.fill((10, 20, 25, 180))
    ventana.blit(oscurecer, (0, 0))

    fuente = pygame.font.SysFont(arial, 64)
    titulo = fuente.render("PARTIDA PAUSADA", True, blanco)
    ventana.blit(titulo, (MEDIO_ANCHO - titulo.get_width() // 2, MEDIO_ALTO - 120))

    botones = [
        ("REANUDAR", pygame.Rect(MEDIO_ANCHO - 130, MEDIO_ALTO - 20, 260, 58)),
        ("AJUSTES DE SONIDO", pygame.Rect(MEDIO_ANCHO - 130, MEDIO_ALTO + 52, 260, 58)),
        ("VOLVER AL MENÚ", pygame.Rect(MEDIO_ANCHO - 130, MEDIO_ALTO + 124, 260, 58)),
    ]

    accion = None
    for etiqueta, rect in botones:
        hover = rect.collidepoint(pygame.mouse.get_pos())
        color = (75, 150, 105) if hover else (45, 95, 75)
        pygame.draw.rect(ventana, color, rect.inflate(8, 4) if hover else rect, border_radius=10)
        texto = pygame.font.SysFont(arial, 24).render(etiqueta, True, blanco)
        ventana.blit(texto, (
            rect.centerx - texto.get_width() // 2,
            rect.centery - texto.get_height() // 2
        ))

        for evento in eventos:
            if evento.type == pygame.MOUSEBUTTONDOWN and rect.collidepoint(evento.pos):
                accion = etiqueta

    if accion == "REANUDAR":
        return "reanudar"
    if accion == "AJUSTES DE SONIDO":
        Ayudas.actual = "ajustes_nuevo"
    elif accion == "VOLVER AL MENÚ":
        Ayudas.actual = "menu_nuevo"
    return None
