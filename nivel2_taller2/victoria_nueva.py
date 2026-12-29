from ayudas import *
from persistencia_nueva import calcular_porcentaje_saludable
from modulo_fondos_nueva import fondo_nuevo
from modulo_audio_nueva import audio
from modulo_princesa_nueva import dibujar_princesa_rescatada


def victoria_nueva():
    audio.reproducir_una_vez("victoria", "pantalla_victoria")
    fondo_nuevo((28, 92, 68), (48, 145, 95), "corona")
    pygame.draw.ellipse(ventana, (48, 145, 95), (MEDIO_ANCHO - 280, 20, 560, 560))
    pygame.draw.ellipse(ventana, (40, 125, 85), (MEDIO_ANCHO - 220, 80, 440, 440))

    titulo = pygame.font.SysFont(arial, 52)
    subtitulo = pygame.font.SysFont(arial, 26)
    normal = pygame.font.SysFont(arial, 22)

    texto = titulo.render("¡VICTORIA!", True, (255, 230, 120))
    ventana.blit(texto, (MEDIO_ANCHO - texto.get_width() // 2, 105))
    subtitulo_texto = subtitulo.render("¡PRINCESA NUTRI RESCATADA!", True, blanco)
    ventana.blit(subtitulo_texto, (MEDIO_ANCHO - subtitulo_texto.get_width() // 2, 180))
    dibujar_princesa_rescatada((MEDIO_ANCHO, 244), 54)

    porcentaje = calcular_porcentaje_saludable(
        Ayudas.comidas_saludables,
        Ayudas.comidas_chatarra
    )
    etiqueta = normal.render("ALIMENTACIÓN SALUDABLE", True, blanco)
    ventana.blit(etiqueta, (MEDIO_ANCHO - etiqueta.get_width() // 2, 285))
    porcentaje_texto = pygame.font.SysFont(arial, 76, bold=True).render(
        f"{porcentaje}%",
        True,
        (255, 230, 120)
    )
    ventana.blit(
        porcentaje_texto,
        (MEDIO_ANCHO - porcentaje_texto.get_width() // 2, 320)
    )
    detalle = normal.render(
        f"{Ayudas.comidas_saludables} saludables  |  {Ayudas.comidas_chatarra} chatarra",
        True,
        blanco
    )
    ventana.blit(detalle, (MEDIO_ANCHO - detalle.get_width() // 2, 410))

    resumen = subtitulo.render(
        f"{Ayudas.usuario} completó el Mercado Saludable",
        True,
        (255, 230, 150)
    )
    ventana.blit(resumen, (MEDIO_ANCHO - resumen.get_width() // 2, 465))

    mensaje = normal.render("Presiona M para volver al menú", True, blanco)
    ventana.blit(mensaje, (MEDIO_ANCHO - mensaje.get_width() // 2, ALTO - 140))

    for evento in Ayudas.EVENTOS:
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_m:
            Ayudas.actual = "menu_nuevo"
            import menu_nuevo
            menu_nuevo.reiniciar_campos()
