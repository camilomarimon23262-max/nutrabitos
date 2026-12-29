import math

import pygame

from ayudas import ANCHO, ALTO, ventana, arial, blanco
from modulo_audio_nueva import audio


_racha = 0
_energia_hasta = 0
_escudo_hasta = 0
_mensaje_hasta = 0
_mensaje = ""


def reiniciar_combos():
    global _racha, _energia_hasta, _escudo_hasta, _mensaje_hasta, _mensaje
    _racha = 0
    _energia_hasta = 0
    _escudo_hasta = 0
    _mensaje_hasta = 0
    _mensaje = ""


def registrar_consumo(tipo):
    global _racha, _energia_hasta, _mensaje_hasta, _mensaje
    ahora = pygame.time.get_ticks()
    if tipo == "AGUA":
        return
    if tipo != "SALUDABLE":
        _racha = 0
        return

    _racha += 1
    if _racha >= 3:
        _racha = 0
        _energia_hasta = ahora + 10000
        _mensaje = "¡RACHA SALUDABLE! PUNTAJE DOBLE"
        _mensaje_hasta = ahora + 3000
        audio.reproducir_sfx("powerup")


def recoger_agua():
    global _escudo_hasta, _mensaje_hasta, _mensaje
    ahora = pygame.time.get_ticks()
    _escudo_hasta = ahora + 5000
    _mensaje = "¡ESCUDO DE AGUA ACTIVADO!"
    _mensaje_hasta = ahora + 2500
    audio.reproducir_sfx("powerup")


def multiplicador_puntaje():
    return 2 if pygame.time.get_ticks() < _energia_hasta else 1


def tiene_escudo():
    return pygame.time.get_ticks() < _escudo_hasta


def dibujar_efectos_combos(jugador_rect):
    ahora = pygame.time.get_ticks()
    if multiplicador_puntaje() == 2:
        radio = max(jugador_rect.width, jugador_rect.height) // 2 + 11
        pulso = 1 + math.sin(ahora / 100) * 0.1
        pygame.draw.circle(
            ventana,
            (100, 255, 130),
            jugador_rect.center,
            round(radio * pulso),
            max(2, round(3 * min(ANCHO / 800, ALTO / 608)))
        )
    elif tiene_escudo():
        radio = max(jugador_rect.width, jugador_rect.height) // 2 + 14
        pygame.draw.circle(ventana, (105, 220, 255), jugador_rect.center, radio, 3)

    if ahora < _mensaje_hasta:
        texto = pygame.font.SysFont(arial, 24, bold=True).render(_mensaje, True, blanco)
        panel = pygame.Rect(
            ANCHO // 2 - texto.get_width() // 2 - 18,
            round(ALTO * 0.24),
            texto.get_width() + 36,
            texto.get_height() + 18
        )
        pygame.draw.rect(ventana, (25, 100, 65), panel, border_radius=12)
        pygame.draw.rect(ventana, (150, 255, 170), panel, 2, border_radius=12)
        ventana.blit(texto, (panel.left + 18, panel.top + 9))

    restante_combo = max(0, math.ceil((_energia_hasta - ahora) / 1000))
    restante_escudo = max(0, math.ceil((_escudo_hasta - ahora) / 1000))
    if restante_combo or restante_escudo:
        estado = (
            f"ENERGÍA X2: {restante_combo}s"
            if restante_combo else f"ESCUDO: {restante_escudo}s"
        )
        indicador = pygame.font.SysFont(arial, 18, bold=True).render(
            estado, True, (170, 255, 180) if restante_combo else (150, 230, 255)
        )
        ventana.blit(indicador, (ANCHO - indicador.get_width() - 34, 145))
