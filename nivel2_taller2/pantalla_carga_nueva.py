from array import array
import math
import random

import pygame

from ayudas import ANCHO, ALTO, MEDIO_ANCHO, Ayudas, ventana, arial, blanco
from modulo_audio_nueva import audio


_destino = "arena_nueva"
_titulo = "PREPARANDO NIVEL"
_inicio = 0
_duracion = 1400
_canal_musica = None
_sonido_musica = None
_ultimo_indice_tecla = 0
_consejos = (
    "Las frutas y verduras ayudan a mantener tu energía.",
    "Tomar agua durante el día ayuda a hidratar tu cuerpo.",
    "Una comida variada aporta nutrientes diferentes.",
    "Moverte un poco cada día también es un hábito saludable.",
)
_consejo = _consejos[0]


def _crear_melodia():
    global _sonido_musica
    if _sonido_musica is not None or not pygame.mixer.get_init():
        return _sonido_musica
    frecuencia, formato, canales = pygame.mixer.get_init()
    if abs(formato) != 16:
        return None

    notas = (392, 523, 659, 784)
    muestras = array("h")
    duracion_nota = frecuencia // 4
    for nota in notas:
        for indice in range(duracion_nota):
            envolvente = min(1.0, indice / 250, (duracion_nota - indice) / 250)
            valor = round(4200 * envolvente) * (
                1 if math.sin(2 * math.pi * nota * indice / frecuencia) >= 0 else -1
            )
            for _ in range(canales):
                muestras.append(valor)
    _sonido_musica = pygame.mixer.Sound(buffer=muestras.tobytes())
    return _sonido_musica


def iniciar_carga(destino, titulo="PREPARANDO NIVEL"):
    global _destino, _titulo, _inicio, _canal_musica, _ultimo_indice_tecla, _consejo
    _destino = destino
    _titulo = titulo
    _inicio = pygame.time.get_ticks()
    _ultimo_indice_tecla = 0
    _consejo = random.choice(_consejos)
    Ayudas.actual = "pantalla_carga_nueva"
    if Ayudas.musica_activa:
        melodia = _crear_melodia()
        if melodia is not None:
            _canal_musica = pygame.mixer.Channel(7)
            _canal_musica.set_volume(min(1.0, Ayudas.volumen_musica * 0.35))
            _canal_musica.play(melodia, loops=-1)


def pantalla_carga_nueva():
    global _ultimo_indice_tecla
    transcurrido = pygame.time.get_ticks() - _inicio
    progreso = min(1.0, transcurrido / _duracion)
    ventana.fill((20, 67, 55))

    titulo = pygame.font.SysFont(arial, 48, bold=True).render(_titulo, True, (255, 230, 135))
    ventana.blit(titulo, (MEDIO_ANCHO - titulo.get_width() // 2, round(ALTO * 0.28)))

    consejo_visible = _consejo[:min(len(_consejo), transcurrido // 32)]
    indice_tecla = len(consejo_visible)
    if indice_tecla // 3 > _ultimo_indice_tecla // 3:
        audio.reproducir_sfx("tecla")
    _ultimo_indice_tecla = indice_tecla
    consejo = pygame.font.SysFont(arial, 24).render(consejo_visible, True, blanco)
    ventana.blit(consejo, (MEDIO_ANCHO - consejo.get_width() // 2, round(ALTO * 0.43)))

    barra = pygame.Rect(MEDIO_ANCHO - min(ANCHO - 80, 520) // 2, round(ALTO * 0.56), min(ANCHO - 80, 520), 28)
    pygame.draw.rect(ventana, (12, 38, 36), barra, border_radius=14)
    relleno = barra.copy()
    relleno.width = round(barra.width * progreso)
    if relleno.width:
        pygame.draw.rect(ventana, (95, 220, 130), relleno, border_radius=14)
    pygame.draw.rect(ventana, (225, 245, 220), barra, 2, border_radius=14)

    porcentaje = pygame.font.SysFont(arial, 20, bold=True).render(
        f"{round(progreso * 100)}%", True, blanco
    )
    ventana.blit(porcentaje, (MEDIO_ANCHO - porcentaje.get_width() // 2, barra.bottom + 14))

    if progreso >= 1:
        if _canal_musica is not None:
            _canal_musica.stop()
        Ayudas.actual = _destino
