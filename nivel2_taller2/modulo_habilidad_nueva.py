import math
import random

import pygame

from ayudas import ANCHO, ALTO, MEDIO_ANCHO, ventana, arial, blanco
from mapa_urbano_nueva import escalar_rect_mapa, MAPA_ANCHO, MAPA_ALTO
from modulo_audio_nueva import audio


_sprite = pygame.image.load("./imagenes/mapa_comida/apple.png").convert_alpha()
_visible = False
_rect = None
_manzanas_recogidas = 0
_aparicion_pendiente = False
_fin_habilidad = 0
_fin_mensaje = 0


def reiniciar_habilidad():
    global _visible, _rect, _manzanas_recogidas, _aparicion_pendiente
    global _fin_habilidad, _fin_mensaje
    _visible = False
    _rect = None
    _manzanas_recogidas = 0
    _aparicion_pendiente = False
    _fin_habilidad = 0
    _fin_mensaje = 0


def registrar_manzana_recogida(sprite):
    global _manzanas_recogidas, _aparicion_pendiente
    if sprite not in ("apple", "apple2", "apple3") or _aparicion_pendiente or _visible:
        return

    _manzanas_recogidas += 1
    if _manzanas_recogidas >= 3:
        _manzanas_recogidas = 0
        _aparicion_pendiente = True


def multiplicador_velocidad():
    if pygame.time.get_ticks() < _fin_habilidad:
        return 1.7
    return 1.0


def _crear_aparicion(obstaculos, items):
    global _rect
    for _ in range(80):
        x = random.randint(40, 700)
        y = random.randint(110, 475)
        candidato = escalar_rect_mapa((x, y, 34, 34))
        ocupado = any(candidato.colliderect(rect) for rect in obstaculos)
        ocupado = ocupado or any(candidato.colliderect(item["rect"]) for item in items)
        if not ocupado:
            _rect = candidato
            return
    _rect = escalar_rect_mapa((60, 120, 34, 34))


def actualizar_y_dibujar_habilidad(jugador_rect, obstaculos, items):
    global _visible, _rect, _aparicion_pendiente, _fin_habilidad, _fin_mensaje

    ahora = pygame.time.get_ticks()
    if _aparicion_pendiente and not _visible and ahora >= _fin_habilidad:
        _crear_aparicion(obstaculos, items)
        _visible = True
        _aparicion_pendiente = False

    if _visible and _rect is not None:
        if jugador_rect.colliderect(_rect):
            _visible = False
            _rect = None
            _fin_habilidad = ahora + 10000
            _fin_mensaje = ahora + 3000
            audio.reproducir_sfx("powerup")
        else:
            centro = _rect.center
            pulso = 1 + math.sin(ahora / 120) * 0.12
            radio = round(34 * pulso * min(ANCHO / 800, ALTO / 608))
            radio = max(18, radio)

            resplandor = pygame.Surface((radio * 4, radio * 4), pygame.SRCALPHA)
            centro_resplandor = (resplandor.get_width() // 2, resplandor.get_height() // 2)
            pygame.draw.circle(resplandor, (255, 215, 50, 35), centro_resplandor, radio * 2)
            pygame.draw.circle(resplandor, (255, 230, 85, 75), centro_resplandor, round(radio * 1.4))
            ventana.blit(resplandor, resplandor.get_rect(center=centro))
            pygame.draw.circle(ventana, (255, 240, 120), centro, radio, 3)

            tamano = max(28, round(38 * min(ANCHO / 800, ALTO / 608)))
            fruta = pygame.transform.scale(_sprite, (tamano, tamano))
            ventana.blit(fruta, fruta.get_rect(center=centro))

    segundos_restantes = max(0, math.ceil((_fin_habilidad - ahora) / 1000))
    if segundos_restantes:
        jugador_centro = jugador_rect.center
        radio = max(jugador_rect.width, jugador_rect.height) // 2 + 12
        pygame.draw.circle(ventana, (255, 223, 80), jugador_centro, radio, 3)

    if ahora < _fin_mensaje:
        texto = pygame.font.SysFont(arial, 25).render(
            "¡MANZANA ESPECIAL! VELOCIDAD EXTRA: 10 SEGUNDOS",
            True,
            blanco
        )
        panel = pygame.Rect(
            MEDIO_ANCHO - texto.get_width() // 2 - 18,
            round(ALTO * 0.18),
            texto.get_width() + 36,
            texto.get_height() + 18
        )
        pygame.draw.rect(ventana, (30, 95, 55), panel, border_radius=12)
        pygame.draw.rect(ventana, (255, 220, 80), panel, 3, border_radius=12)
        ventana.blit(texto, (panel.left + 18, panel.top + 9))

    return segundos_restantes
