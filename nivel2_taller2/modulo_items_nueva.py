import pygame

from ayudas import *
from mapa_urbano_nueva import obtener_recompensas_mapa, obtener_recompensas_jefe
from modulo_audio_nueva import audio


sprites_comida = {}


def cargar_sprites_comida():
    archivos = (
        "apple", "apple2", "apple3",
        "donut", "donut2",
        "burger", "burger2", "burger3",
        "broccoli", "broccoli2",
        "water", "soda",
    )
    for archivo in archivos:
        if archivo not in sprites_comida:
            ruta = (
                f"./imagenes/iconos/{archivo}.png"
                if archivo in ("water", "soda")
                else f"./imagenes/mapa_comida/{archivo}.png"
            )
            sprites_comida[archivo] = pygame.image.load(
                ruta
            ).convert_alpha()


def generar_items_nueva(nivel):
    cargar_sprites_comida()
    return [
        {
            "rect": item["rect"],
            "tipo": item["tipo"],
            "vel_x": 0,
            "sprite": item["sprite"],
            "poder": item["poder"],
        }
        for item in obtener_recompensas_mapa(nivel)
    ]


def generar_recompensas_jefe():
    cargar_sprites_comida()
    return [
        {
            "rect": item["rect"],
            "tipo": item["tipo"],
            "vel_x": 0,
            "sprite": item["sprite"],
            "poder": item["poder"],
        }
        for item in obtener_recompensas_jefe()
    ]


def calcular_impacto_nutricional(
    tipo,
    salud,
    puntaje,
    velocidad,
    tamano,
    multiplicador_puntaje=1,
):
    if tipo in ("SALUDABLE", "AGUA"):
        salud = min(100, salud + 10)
        puntaje += 20 * multiplicador_puntaje
        velocidad = min(8, velocidad + 1)
        tamano = max(30, tamano - 2)
        audio.reproducir_sfx("saludable")
    else:
        salud = max(0, salud - 15)
        puntaje = max(0, puntaje - 10)
        velocidad = max(2, velocidad - 1)
        tamano = min(64, tamano + 4)
        audio.reproducir_sfx("chatarra")

    return salud, puntaje, velocidad, tamano


def dibujar_items_nueva(items):
    cargar_sprites_comida()
    for item in items:
        item["rect"].x += item["vel_x"]
        sprite = pygame.transform.scale(
            sprites_comida[item["sprite"]],
            (item["rect"].width + 6, item["rect"].height + 6)
        )
        ventana.blit(sprite, sprite.get_rect(center=item["rect"].center))
