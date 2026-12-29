from ayudas import *
from persistencia_nueva import leer_ultimas_partidas
from modulo_fondos_nueva import fondo_nuevo


def historial_nuevo():
    fondo_nuevo((18, 50, 68), (28, 72, 82), "hojas")
    pygame.draw.rect(ventana, (28, 72, 82), (40, 120, ANCHO - 80, ALTO - 220), border_radius=18)
    pygame.draw.rect(ventana, (150, 210, 185), (40, 120, ANCHO - 80, ALTO - 220), 3, border_radius=18)

    titulo = pygame.font.SysFont(arial, 44)
    linea = pygame.font.SysFont(arial, 20)

    texto = titulo.render("HISTORIAL DE PARTIDAS", True, blanco)
    ventana.blit(texto, (MEDIO_ANCHO - texto.get_width() // 2, 70))

    y = 150
    for partida in leer_ultimas_partidas():
        if len(partida) > 100:
            partida = partida[:97] + "..."
        render = linea.render(partida, True, blanco)
        ventana.blit(render, (70, y))
        y += 44

    volver = linea.render("Presiona M para volver al menú", True, (255, 220, 150))
    ventana.blit(volver, (MEDIO_ANCHO - volver.get_width() // 2, ALTO - 80))

    for evento in Ayudas.EVENTOS:
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_m:
            Ayudas.actual = "menu_nuevo"
