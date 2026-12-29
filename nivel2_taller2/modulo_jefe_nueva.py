import math
import random

import pygame

from ayudas import ANCHO, ALTO, Ayudas, ventana, arial, blanco


VIDA_JEFE = 5
# milisegundos entre lanzamientos, velocidad de lo que lanza y daño que hace, según la dificultad
RITMO = {"Fácil": (3200, 2.2, 4), "Normal": (2700, 2.6, 6), "Difícil": (1800, 3.4, 12)}
ESPERA_INICIAL = 2500          # al aparecer, el jefe espera antes de su primer ataque

_activo = False
_derrotado = False
_proyectiles = []
_ultimo_lanzamiento = 0
_ataque_hasta = 0
_herido_hasta = 0
_ultimo_progreso_saludable = 0
_salud_jefe = VIDA_JEFE
_sprites_proyectiles = {}
_sprites_jefe = {}
_aparecio_en = 0


def _ritmo():
    return RITMO.get(Ayudas.dificultad, RITMO["Normal"])


def dano_ataque_jefe():
    """Salud que quita cada dona o gaseosa que lanza el jefe."""
    return _ritmo()[2]


def reiniciar_jefe():
    global _activo, _derrotado, _proyectiles, _ultimo_lanzamiento
    global _ataque_hasta, _herido_hasta, _ultimo_progreso_saludable, _salud_jefe
    _activo = False
    _derrotado = False
    _proyectiles = []
    _ultimo_lanzamiento = 0
    _ataque_hasta = 0
    _herido_hasta = 0
    _ultimo_progreso_saludable = 0
    _salud_jefe = VIDA_JEFE


def activar_jefe():
    global _activo, _derrotado, _ultimo_lanzamiento, _aparecio_en
    global _ataque_hasta, _herido_hasta, _ultimo_progreso_saludable, _salud_jefe
    _activo = True
    _derrotado = False
    _aparecio_en = pygame.time.get_ticks()
    _ultimo_lanzamiento = _aparecio_en + ESPERA_INICIAL
    _ataque_hasta = 0
    _herido_hasta = 0
    _ultimo_progreso_saludable = 0
    _salud_jefe = VIDA_JEFE


def jefe_derrotado():
    return _derrotado


def jefe_furioso():
    return _activo and not _derrotado and _salud_jefe <= 2


def _centro_jefe():
    """El jefe flota de arriba a abajo para que el combate sea más vivo."""
    x = round(ANCHO * 0.72)
    if _derrotado or not _activo:
        return x, round(ALTO * 0.5)
    t = (pygame.time.get_ticks() - _aparecio_en) / 1000
    velocidad = 1.7 if jefe_furioso() else 1.1
    return x, round(ALTO * 0.5 + math.sin(t * velocidad) * ALTO * 0.15)


def jefe_rect():
    imagen = _sprite_jefe("reposo")
    escala = min(ANCHO / 800, ALTO / 608)
    ancho = round(136 * escala)
    alto = round(ancho * imagen.get_height() / imagen.get_width())
    rect = pygame.Rect(0, 0, ancho, alto)
    rect.center = _centro_jefe()
    return rect


def golpear_jefe():
    global _derrotado, _proyectiles, _herido_hasta, _salud_jefe
    if not _activo or _derrotado:
        return False
    _salud_jefe = max(0, _salud_jefe - 1)
    _herido_hasta = pygame.time.get_ticks() + 500
    if _salud_jefe == 0:
        _derrotado = True
        _proyectiles.clear()
    return True


def salud_jefe():
    return _salud_jefe


def _sprite_proyectil(nombre):
    if nombre not in _sprites_proyectiles:
        _sprites_proyectiles[nombre] = pygame.image.load(
            f"./imagenes/iconos/{nombre}.png"
        ).convert_alpha()
    return _sprites_proyectiles[nombre]


def _sprite_jefe(nombre):
    if nombre not in _sprites_jefe:
        _sprites_jefe[nombre] = pygame.image.load(
            f"./imagenes/jefe/{nombre}.png"
        ).convert_alpha()
    return _sprites_jefe[nombre]


def _dibujar_jefe(estado="reposo"):
    imagen = _sprite_jefe(estado)
    escala = min(ANCHO / 800, ALTO / 608)
    ancho = round(136 * escala)
    alto = round(ancho * imagen.get_height() / imagen.get_width())
    centro = _centro_jefe()
    sprite = pygame.transform.scale(imagen, (ancho, alto))
    rect = sprite.get_rect(center=centro)
    if jefe_furioso():                       # brillo rojo cuando está furioso
        brillo = pygame.Surface((ancho + 40, alto + 40), pygame.SRCALPHA)
        pulso = 70 + round(50 * math.sin(pygame.time.get_ticks() / 90))
        pygame.draw.ellipse(brillo, (255, 60, 40, max(0, pulso)), brillo.get_rect())
        ventana.blit(brillo, brillo.get_rect(center=centro))
    ventana.blit(sprite, rect)
    etiqueta_txt = "MEGA-COMBO ¡FURIOSO!" if jefe_furioso() else "MEGA-COMBO"
    nombre = pygame.font.SysFont(arial, 17, bold=True).render(
        etiqueta_txt, True, (255, 230, 150)
    )
    etiqueta = nombre.get_rect(center=(centro[0], rect.bottom + 15))
    fondo_etiqueta = etiqueta.inflate(16, 8)
    pygame.draw.rect(ventana, (75, 35, 40), fondo_etiqueta, border_radius=7)
    pygame.draw.rect(ventana, (255, 195, 90), fondo_etiqueta, 2, border_radius=7)
    ventana.blit(nombre, etiqueta)
    # aviso de que va a atacar (para poder esquivar)
    ahora = pygame.time.get_ticks()
    if not _derrotado and 0 < _ultimo_lanzamiento + _intervalo() - ahora < 450:
        aviso = pygame.font.SysFont(arial, 26, bold=True).render("!", True, (255, 80, 60))
        ventana.blit(aviso, aviso.get_rect(center=(centro[0], rect.top - 10)))
    return centro


def _intervalo():
    intervalo = _ritmo()[0]
    return round(intervalo * 0.9) if jefe_furioso() else intervalo


def actualizar_jefe(jugador_rect, progreso_saludable):
    global _derrotado, _ultimo_lanzamiento, _proyectiles
    global _ataque_hasta, _herido_hasta, _ultimo_progreso_saludable
    if not _activo:
        return 0
    ahora = pygame.time.get_ticks()
    if _derrotado:
        _dibujar_jefe("derrotado")
        return 0

    estado = (
        "herido" if ahora < _herido_hasta
        else "ataque" if ahora < _ataque_hasta
        else "reposo"
    )
    centro = _dibujar_jefe(estado)
    if ahora - _ultimo_lanzamiento >= _intervalo():
        nombre = random.choice(("donut", "soda"))
        tamano = max(24, round(30 * min(ANCHO / 800, ALTO / 608)))
        rect = pygame.Rect(0, 0, tamano, tamano)
        rect.center = centro
        direccion = pygame.Vector2(jugador_rect.center) - pygame.Vector2(centro)
        if direccion.length_squared():
            direccion = direccion.normalize()
        velocidad = direccion * (_ritmo()[1] * min(ANCHO / 800, ALTO / 608))
        _proyectiles.append({"rect": rect, "sprite": nombre, "vel": velocidad,
                             "x": float(rect.x), "y": float(rect.y)})
        _ultimo_lanzamiento = ahora
        _ataque_hasta = ahora + 350

    impactos = 0
    dt = max(0.5, Ayudas.DT / 16.67)
    quedan = []
    for proyectil in _proyectiles:
        proyectil["x"] += proyectil["vel"].x * dt
        proyectil["y"] += proyectil["vel"].y * dt
        proyectil["rect"].topleft = (round(proyectil["x"]), round(proyectil["y"]))
        imagen = pygame.transform.scale(_sprite_proyectil(proyectil["sprite"]), proyectil["rect"].size)
        ventana.blit(imagen, proyectil["rect"])
        if proyectil["rect"].colliderect(jugador_rect.inflate(-8, -8)):
            impactos += 1
        elif ventana.get_rect().colliderect(proyectil["rect"]):
            quedan.append(proyectil)
    _proyectiles = quedan

    texto = pygame.font.SysFont(arial, 20, bold=True).render(
        f"Vida del jefe: {_salud_jefe}/{VIDA_JEFE}", True, blanco
    )
    panel = pygame.Rect(ANCHO // 2 - texto.get_width() // 2 - 14, ALTO - 74, texto.get_width() + 28, 42)
    pygame.draw.rect(ventana, (90, 38, 42), panel, border_radius=10)
    # barra de vida del jefe
    barra = pygame.Rect(panel.left + 10, panel.bottom - 9, panel.width - 20, 5)
    pygame.draw.rect(ventana, (60, 20, 25), barra, border_radius=3)
    pygame.draw.rect(ventana, (255, 90, 70), (barra.left, barra.top, barra.width * _salud_jefe // VIDA_JEFE, 5), border_radius=3)
    ventana.blit(texto, (panel.centerx - texto.get_width() // 2, panel.top + 6))
    return impactos


def dibujar_victoria_jefe():
    if not _derrotado:
        return
    fuente = pygame.font.SysFont(arial, max(17, min(26, round(ANCHO / 42))), bold=True)
    texto = fuente.render(
        "¡MONSTRUO DERROTADO! RESCATA A LA PRINCESA", True, (190, 255, 185)
    )
    panel = pygame.Rect(0, 0, texto.get_width() + 36, 48)
    panel.midbottom = (min(ANCHO - panel.width // 2 - 6, ANCHO // 2 + 150), ALTO - 40)
    pygame.draw.rect(ventana, (25, 100, 65), panel, border_radius=12)
    ventana.blit(texto, (panel.centerx - texto.get_width() // 2, panel.centery - texto.get_height() // 2))
