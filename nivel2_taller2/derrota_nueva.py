from ayudas import *
from persistencia_nueva import calcular_porcentaje_saludable
from modulo_fondos_nueva import fondo_nuevo
from modulo_audio_nueva import audio


def derrota_nueva():
    audio.reproducir_una_vez("derrota", "pantalla_derrota")
    fondo_nuevo((72, 42, 58), (115, 58, 72), "corazon")
    panel = pygame.Rect(MEDIO_ANCHO - 330, 90, 660, ALTO - 180)
    pygame.draw.rect(ventana, (115, 58, 72), panel, border_radius=24)
    pygame.draw.rect(ventana, (245, 175, 175), panel, 3, border_radius=24)

    titulo = pygame.font.SysFont(arial, 52)
    subtitulo = pygame.font.SysFont(arial, 24)

    texto = titulo.render("¡PARTIDA PERDIDA!", True, (255, 205, 205))
    ventana.blit(texto, (MEDIO_ANCHO - texto.get_width() // 2, 130))

    mensaje = subtitulo.render(
        "Desequilibrio nutricional: el exceso de ultraprocesados afectó al avatar",
        True,
        (255, 220, 180)
    )
    ventana.blit(mensaje, (MEDIO_ANCHO - mensaje.get_width() // 2, 230))

    porcentaje = calcular_porcentaje_saludable(
        Ayudas.comidas_saludables,
        Ayudas.comidas_chatarra
    )
    detalle = subtitulo.render(
        f"Alimentación saludable: {porcentaje}%",
        True,
        (255, 230, 150)
    )
    ventana.blit(detalle, (MEDIO_ANCHO - detalle.get_width() // 2, 330))
    conteo = pygame.font.SysFont(arial, 22).render(
        f"{Ayudas.comidas_saludables} saludables  |  {Ayudas.comidas_chatarra} chatarra",
        True,
        blanco
    )
    ventana.blit(conteo, (MEDIO_ANCHO - conteo.get_width() // 2, 375))

    volver = subtitulo.render("Presiona M para volver al menú", True, blanco)
    ventana.blit(volver, (MEDIO_ANCHO - volver.get_width() // 2, ALTO - 140))

    for evento in Ayudas.EVENTOS:
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_m:
            Ayudas.actual = "menu_nuevo"
            import menu_nuevo
            menu_nuevo.reiniciar_campos()
