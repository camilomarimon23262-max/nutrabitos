import random

import pygame

from ayudas import ANCHO, ALTO, Ayudas, ventana
from mapa_urbano_nueva import obtener_semaforos_mapa
from modulo_audio_nueva import audio


DURACION_VERDE = 9000
DURACION_AMARILLA = 2500
DURACION_ROJA = 8000
_inicio_ciclo = 0
_ultimo_estado = None
_ultimo_objeto = 0
_oleada = []
_sprites = {}


def reiniciar_semaforos():
    global _inicio_ciclo, _ultimo_estado, _ultimo_objeto, _oleada
    _inicio_ciclo = pygame.time.get_ticks()
    _ultimo_estado = None
    _ultimo_objeto = _inicio_ciclo
    _oleada = []


def _estado_actual(ahora):
    transcurrido = (ahora - _inicio_ciclo) % (
        DURACION_VERDE + DURACION_AMARILLA + DURACION_ROJA
    )
    if transcurrido < DURACION_VERDE:
        return "verde"
    if transcurrido < DURACION_VERDE + DURACION_AMARILLA:
        return "amarillo"
    return "rojo"


def _cargar_sprite(nombre):
    if nombre not in _sprites:
        ruta = f"./imagenes/iconos/{nombre}.png"
        _sprites[nombre] = pygame.image.load(ruta).convert_alpha()
    return _sprites[nombre]


def _dibujar_semaforos(estado):
    posiciones = {
        "rojo": 0,
        "amarillo": 1,
        "verde": 2,
    }
    colores = ((245, 55, 55), (255, 215, 50), (70, 235, 90))
    escala = min(ANCHO / 800, ALTO / 608)
    for rect in obtener_semaforos_mapa():
        caja = rect.inflate(round(5 * escala), round(5 * escala))
        pygame.draw.rect(ventana, (25, 30, 30), caja, border_radius=5)
        centros = (
            (caja.centerx, caja.top + round(5 * escala)),
            (caja.centerx, caja.centery),
            (caja.centerx, caja.bottom - round(5 * escala)),
        )
        for indice, centro in enumerate(centros):
            color = colores[indice] if indice == posiciones[estado] else (55, 65, 65)
            pygame.draw.circle(ventana, color, centro, max(3, round(4 * escala)))


def _crear_objeto_oleada(ahora):
    nombre = random.choice(("donut", "burger", "soda"))
    lado_derecho = random.choice((True, False))
    escala = min(ANCHO / 800, ALTO / 608)
    tamano = max(26, round(32 * escala))
    carril = random.choice((208, 400))
    x = ANCHO + tamano if lado_derecho else -tamano
    velocidad = random.uniform(5.5, 8.5) * escala
    if lado_derecho:
        velocidad *= -1
    _oleada.append({
        "rect": pygame.Rect(x, round(carril * ALTO / 608), tamano, tamano),
        "sprite": nombre,
        "velocidad": velocidad,
        "creado": ahora,
    })


def actualizar_semaforos(jugador_rect, obstaculos):
    global _ultimo_estado, _ultimo_objeto, _oleada
    ahora = pygame.time.get_ticks()
    estado = _estado_actual(ahora)
    if estado != _ultimo_estado:
        if estado == "amarillo":
            audio.reproducir_sfx("semaforo")
        _ultimo_estado = estado

    _dibujar_semaforos(estado)
    impactos = 0
    if estado == "rojo" and ahora - _ultimo_objeto >= 500:
        _crear_objeto_oleada(ahora)
        _ultimo_objeto = ahora

    dt = max(0.5, Ayudas.DT / 16.67)
    margen_refugio = round(50 * min(ANCHO / 800, ALTO / 608))
    protegido = any(
        obstaculo.inflate(margen_refugio, margen_refugio).colliderect(jugador_rect)
        for obstaculo in obstaculos
    )
    quedan = []
    for objeto in _oleada:
        objeto["rect"].x += round(objeto["velocidad"] * dt)
        sprite = pygame.transform.scale(_cargar_sprite(objeto["sprite"]), objeto["rect"].size)
        ventana.blit(sprite, objeto["rect"])
        if objeto["rect"].colliderect(jugador_rect):
            if not protegido:
                impactos += 1
        elif -objeto["rect"].width <= objeto["rect"].left <= ANCHO + objeto["rect"].width:
            quedan.append(objeto)
    _oleada = quedan

    texto_estado = (
        "ROJO: ¡REFÚGIATE EN LAS CAJAS!"
        if estado == "rojo" else f"SEMÁFORO: {estado.upper()}"
    )
    etiqueta = pygame.font.SysFont("arial", 20, bold=True).render(
        texto_estado, True,
        {"verde": (130, 255, 150), "amarillo": (255, 230, 100), "rojo": (255, 130, 130)}[estado]
    )
    ventana.blit(
        etiqueta,
        (ANCHO // 2 - etiqueta.get_width() // 2, ALTO - etiqueta.get_height() - 12)
    )
    return impactos
