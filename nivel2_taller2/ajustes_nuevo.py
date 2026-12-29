from types import SimpleNamespace

from ayudas import *
from boton import boton as dibujar_boton, click as boton_presionado
from modulo_fondos_nueva import fondo_nuevo
from modulo_audio_nueva import audio


boton_musica = SimpleNamespace(
    click=False, texto="MÚSICA: SI", font=arial, fontSize=24,
    colorInactivo=(70, 120, 100), colorActivo=(95, 155, 125),
    colorTexto=blanco, coord=VECTOR(MEDIO_ANCHO - 130, 0),
    size=VECTOR(260, 60), borde=True, tipo="system"
)

boton_flechas = SimpleNamespace(
    click=False, texto="CONTROLES: FLECHAS", font=arial, fontSize=24,
    colorInactivo=(100, 95, 170), colorActivo=(130, 125, 205),
    colorTexto=blanco, coord=VECTOR(MEDIO_ANCHO - 180, 0),
    size=VECTOR(360, 64), borde=True, tipo="system"
)

boton_volver = SimpleNamespace(
    click=False, texto="VOLVER", font=arial, fontSize=22,
    colorInactivo=(125, 75, 75), colorActivo=(165, 95, 95),
    colorTexto=blanco, coord=VECTOR(MEDIO_ANCHO - 120, 0),
    size=VECTOR(240, 58), borde=True, tipo="system"
)

boton_sfx = SimpleNamespace(
    click=False, texto="SFX: SI", font=arial, fontSize=24,
    colorInactivo=(85, 140, 150), colorActivo=(115, 170, 180),
    colorTexto=blanco, coord=VECTOR(MEDIO_ANCHO - 180, 0),
    size=VECTOR(360, 64), borde=True, tipo="system"
)

boton_dificultad = SimpleNamespace(
    click=False, texto="DIFICULTAD: NORMAL", font=arial, fontSize=22,
    colorInactivo=(155, 105, 65), colorActivo=(195, 135, 85),
    colorTexto=blanco, coord=VECTOR(MEDIO_ANCHO - 180, 0),
    size=VECTOR(360, 64), borde=True, tipo="system"
)

boton_menos_volumen = SimpleNamespace(
    click=False, texto="-", font=arial, fontSize=28,
    colorInactivo=(70, 95, 120), colorActivo=(100, 125, 150),
    colorTexto=blanco, coord=VECTOR(MEDIO_ANCHO - 190, 0),
    size=VECTOR(55, 55), borde=True, tipo="system"
)

boton_mas_volumen = SimpleNamespace(
    click=False, texto="+", font=arial, fontSize=28,
    colorInactivo=(70, 95, 120), colorActivo=(100, 125, 150),
    colorTexto=blanco, coord=VECTOR(MEDIO_ANCHO + 135, 0),
    size=VECTOR(55, 55), borde=True, tipo="system"
)


def ajustes_nuevo():
    fondo_nuevo((35, 48, 78), (70, 95, 130), "ajustes")
    escala_y = ALTO / 768

    boton_musica.coord.y = round(145 * escala_y)
    boton_menos_volumen.coord.y = round(225 * escala_y)
    boton_mas_volumen.coord.y = round(225 * escala_y)
    boton_flechas.coord.y = round(325 * escala_y)
    boton_sfx.coord.y = round(405 * escala_y)
    boton_dificultad.coord.y = round(485 * escala_y)
    boton_volver.coord.y = round(575 * escala_y)

    titulo = pygame.font.SysFont(arial, 48)
    render = titulo.render("AJUSTES", True, blanco)
    ventana.blit(render, (MEDIO_ANCHO - render.get_width() // 2, round(65 * escala_y)))

    boton_musica.texto = "MÚSICA: " + ("SI" if Ayudas.musica_activa else "NO")
    boton_flechas.texto = "CONTROLES: " + Ayudas.controles.upper()
    boton_sfx.texto = "SFX: " + ("SI" if Ayudas.sfx_activo else "NO")
    boton_dificultad.texto = "DIFICULTAD: " + Ayudas.dificultad.upper()

    dibujar_boton(boton_musica)
    dibujar_boton(boton_menos_volumen)
    dibujar_boton(boton_mas_volumen)
    dibujar_boton(boton_flechas)
    dibujar_boton(boton_sfx)
    dibujar_boton(boton_dificultad)
    dibujar_boton(boton_volver)

    barra_y = round(244 * escala_y)
    barra = pygame.Rect(MEDIO_ANCHO - 110, barra_y, 220, 18)
    pygame.draw.rect(ventana, (90, 90, 100), barra, border_radius=9)
    nivel = pygame.Rect(MEDIO_ANCHO - 110, barra_y, int(220 * Ayudas.volumen_musica), 18)
    pygame.draw.rect(ventana, (95, 190, 130), nivel, border_radius=9)
    porcentaje = pygame.font.SysFont(arial, 18).render(
        f"VOLUMEN: {int(Ayudas.volumen_musica * 100)}%", True, blanco
    )
    ventana.blit(porcentaje, (
        MEDIO_ANCHO - porcentaje.get_width() // 2,
        round(268 * escala_y)
    ))

    if boton_presionado(boton_musica):
        boton_musica.click = False
        Ayudas.musica_activa = not Ayudas.musica_activa
        audio.aplicar_musica()

    if boton_presionado(boton_flechas):
        boton_flechas.click = False
        Ayudas.controles = "WASD" if Ayudas.controles == "Flechas" else "Flechas"

    if boton_presionado(boton_sfx):
        boton_sfx.click = False
        Ayudas.sfx_activo = not Ayudas.sfx_activo

    if boton_presionado(boton_dificultad):
        boton_dificultad.click = False
        Ayudas.dificultad = "Difícil" if Ayudas.dificultad == "Normal" else "Normal"

    if boton_presionado(boton_menos_volumen):
        boton_menos_volumen.click = False
        Ayudas.volumen_musica = max(0.0, Ayudas.volumen_musica - 0.1)
        audio.aplicar_musica()

    if boton_presionado(boton_mas_volumen):
        boton_mas_volumen.click = False
        Ayudas.volumen_musica = min(1.0, Ayudas.volumen_musica + 0.1)
        audio.aplicar_musica()

    if boton_presionado(boton_volver):
        boton_volver.click = False
        Ayudas.actual = "menu_nuevo"
