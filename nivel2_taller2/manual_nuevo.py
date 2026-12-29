from ayudas import *
from modulo_fondos_nueva import fondo_nuevo


def manual_nuevo():
    fondo_nuevo((24, 58, 62), (45, 95, 100), "hojas")

    titulo = pygame.font.SysFont(arial, 48)
    texto = pygame.font.SysFont(arial, 24)

    render = titulo.render("MANUAL DE USUARIO", True, blanco)
    ventana.blit(render, (MEDIO_ANCHO - render.get_width() // 2, 55))

    ancho_tarjeta = min(420, (ANCHO - 80) // 3)
    alto_tarjeta = min(390, ALTO - 230)
    y_tarjeta = 150
    posiciones = [
        MEDIO_ANCHO - ancho_tarjeta * 1.5 - 12,
        MEDIO_ANCHO - ancho_tarjeta * 0.5,
        MEDIO_ANCHO + ancho_tarjeta * 0.5 + 12,
    ]

    pygame.draw.rect(ventana, (45, 95, 100), (posiciones[0], y_tarjeta, ancho_tarjeta, alto_tarjeta), border_radius=18)
    pygame.draw.rect(ventana, (55, 125, 95), (posiciones[1], y_tarjeta, ancho_tarjeta, alto_tarjeta), border_radius=18)
    pygame.draw.rect(ventana, (110, 70, 95), (posiciones[2], y_tarjeta, ancho_tarjeta, alto_tarjeta), border_radius=18)

    etiqueta = pygame.font.SysFont(arial, 27)
    for x, titulo_bloque in zip(posiciones, ("CONTROLES", "OBJETIVO", "VICTORIA / DERROTA")):
        render = etiqueta.render(titulo_bloque, True, blanco)
        ventana.blit(render, (x + ancho_tarjeta // 2 - render.get_width() // 2, y_tarjeta + 22))

    pequeño = pygame.font.SysFont(arial, 20)
    def mostrar_lista(x, y, lineas):
        for linea in lineas:
            render = pequeño.render(linea, True, blanco)
            ventana.blit(render, (x + 22, y))
            y += 30

    mostrar_lista(posiciones[0], y_tarjeta + 82, [
        "Flechas o W A S D:",
        "Mover al avatar.",
        "",
        "P o ESC: pausar.",
        "",
        "Semáforo verde:",
        "Avanza normal.",
        "Amarillo: alerta.",
        "Rojo: refúgiate en cajas.",
    ])
    mostrar_lista(posiciones[1], y_tarjeta + 82, [
        "Frutas y verduras:",
        "+ salud y puntos.",
        "",
        "3 saludables seguidas:",
        "Activa puntaje doble.",
        "",
        "Agua: escudo por 5 s.",
        "Chatarra: resta salud.",
        "",
        "Nivel 2: jefe final.",
        "Las frutas dan municion.",
        "F o clic dispara contra el jefe.",
    ])
    mostrar_lista(posiciones[2], y_tarjeta + 82, [
        "VICTORIA:",
        "Nivel 1: llega a la meta.",
        "Nivel 2: vence al jefe.",
        "Dispara frutas para",
        "debilitar al Mega-Combo.",
        "",
        "DERROTA:",
        "La salud llega a 0%.",
        "",
        "Presiona M:",
        "Volver al menu.",
    ])

    volver = texto.render("Presiona M para volver al menú", True, (255, 220, 120))
    ventana.blit(volver, (MEDIO_ANCHO - volver.get_width() // 2, ALTO - 75))

    for evento in Ayudas.EVENTOS:
        if evento.type == pygame.KEYDOWN and evento.key in (pygame.K_m, pygame.K_ESCAPE):
            Ayudas.actual = "menu_nuevo"
