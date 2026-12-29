from types import SimpleNamespace

from ayudas import *
from boton import boton as dibujar_boton, click as boton_presionado


fondo_menu = pygame.transform.scale(
    pygame.image.load('./imagenes/fondos/forest2.jpg').convert(),
    (ANCHO, ALTO)
)
posicion_fondo = 0
particulas = [
    pygame.Rect((i * 173) % ANCHO, 110 + (i * 83) % max(200, ALTO - 220), 6 + i % 4, 6 + i % 4)
    for i in range(18)
]

botones_menu = {}


def crear_boton(texto, x, y, ancho, alto, color, activo):
    return SimpleNamespace(
        click=False,
        texto=texto,
        font=arial,
        fontSize=22,
        colorInactivo=color,
        colorActivo=activo,
        colorTexto=blanco,
        coord=VECTOR(x, y),
        size=VECTOR(ancho, alto),
        borde=True,
        tipo="system"
    )


boton_jugar = crear_boton("INICIAR PARTIDA", MEDIO_ANCHO - 285, ALTO - 270, 270, 70,
                           (55, 145, 95), (80, 185, 125))
boton_manual = crear_boton("MANUAL", MEDIO_ANCHO + 15, ALTO - 270, 270, 70,
                           (215, 135, 55), (240, 165, 75))
boton_ajustes = crear_boton("AJUSTES", MEDIO_ANCHO - 285, ALTO - 185, 270, 70,
                            (95, 95, 175), (125, 125, 205))
boton_historial = crear_boton("HISTORIAL", MEDIO_ANCHO + 15, ALTO - 185, 270, 70,
                              (175, 75, 145), (205, 105, 175))
boton_salir = crear_boton("SALIR", MEDIO_ANCHO - 90, ALTO - 100, 180, 48,
                          (125, 60, 60), (170, 80, 80))

titulo_menu = SimpleNamespace(
    texto="NUTRABITOS",
    size=64,
    color=blanco,
    font=arial,
    coord=VECTOR(0, 150)
)

nombre_jugador = ""
nombre_activo = True
mensaje_nombre = ""


def reiniciar_campos():
    global nombre_jugador, nombre_activo, mensaje_nombre
    nombre_jugador = ""
    nombre_activo = True
    mensaje_nombre = ""


def iniciar_historia_juego():
    pygame.mixer.stop()
    import historia_nueva

    historia_nueva.iniciar_historia()


def menu_nuevo():
    global nombre_jugador, nombre_activo, mensaje_nombre, posicion_fondo

    ventana.blit(fondo_menu, (0, 0))
    posicion_fondo = (posicion_fondo + 1) % ANCHO

    capa = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    capa.fill((12, 55, 48, 95))
    for i, particula in enumerate(particulas):
        particula.x = (particula.x - (1 + i % 3)) % ANCHO
        particula.y = (particula.y + (i % 2 + 1)) % ALTO
        pygame.draw.ellipse(capa, (255, 240, 170, 130), particula)
    ventana.blit(capa, (0, 0))

    titulo = pygame.font.SysFont(arial, 58).render("NUTRABITOS", True, blanco)
    subtitulo = pygame.font.SysFont(arial, 26).render("NUTRE TUS HÁBITOS", True, (255, 215, 120))
    ventana.blit(titulo, (MEDIO_ANCHO - titulo.get_width() // 2, 25))
    ventana.blit(subtitulo, (MEDIO_ANCHO - subtitulo.get_width() // 2, 115))

    font_input = pygame.font.SysFont(arial, 28)
    etiqueta = font_input.render("INGRESA TU NOMBRE", True, blanco)
    ancho_campo = min(460, ANCHO - 40)
    campo = pygame.Rect(
        MEDIO_ANCHO - ancho_campo // 2,
        round(ALTO * 0.35),
        ancho_campo,
        58
    )
    pygame.draw.rect(ventana, blanco, campo, 4 if nombre_activo else 2, border_radius=8)

    ventana.blit(etiqueta, (campo.left, campo.top - 42))
    nombre_visible = nombre_jugador + ("|" if nombre_activo else "")
    texto = font_input.render(nombre_visible, True, (25, 30, 70))
    ventana.blit(texto, (campo.left + 12, campo.top + 12))

    mensaje = font_input.render(mensaje_nombre, True, (255, 190, 180))
    ventana.blit(mensaje, (MEDIO_ANCHO - mensaje.get_width() // 2, campo.bottom + 12))

    dibujar_boton(boton_jugar)
    dibujar_boton(boton_manual)
    dibujar_boton(boton_ajustes)
    dibujar_boton(boton_historial)
    dibujar_boton(boton_salir)

    for evento in Ayudas.EVENTOS:
        if evento.type == pygame.MOUSEBUTTONDOWN:
            nombre_activo = campo.collidepoint(evento.pos)
        elif evento.type == pygame.KEYDOWN and nombre_activo:
            if evento.key == pygame.K_BACKSPACE:
                nombre_jugador = nombre_jugador[:-1]
            elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                nombre_limpio = nombre_jugador.strip()
                if nombre_limpio:
                    Ayudas.usuario = nombre_limpio[:15]
                    mensaje_nombre = ""
                    boton_jugar.click = False
                    iniciar_historia_juego()
                else:
                    mensaje_nombre = "Ingresa un nombre valido"
            elif evento.key == pygame.K_TAB:
                Ayudas.actual = "historial_nuevo"
            elif len(nombre_jugador) < 15 and evento.unicode.isprintable():
                nombre_jugador += evento.unicode

    if boton_presionado(boton_jugar):
        nombre_limpio = nombre_jugador.strip()
        if nombre_limpio:
            Ayudas.usuario = nombre_limpio[:15]
            boton_jugar.click = False
            iniciar_historia_juego()
        else:
            mensaje_nombre = "Ingresa un nombre valido"

    if boton_presionado(boton_historial):
        boton_historial.click = False
        Ayudas.actual = "historial_nuevo"

    if boton_presionado(boton_manual):
        boton_manual.click = False
        Ayudas.actual = "manual_nuevo"

    if boton_presionado(boton_ajustes):
        boton_ajustes.click = False
        Ayudas.actual = "ajustes_nuevo"

    if boton_presionado(boton_salir):
        boton_salir.click = False
        pygame.quit()
        raise SystemExit
