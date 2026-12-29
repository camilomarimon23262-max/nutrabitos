"""Carga los mapas hechos en Tiled (.tmx) con pytmx y los convierte en elementos del juego.

Capas que debe tener cada mapa en Tiled:
  Suelo, Decoracion            -> capas de patrones (solo se dibujan)
  Colisiones                   -> rectángulos que Nutri no puede atravesar
  Alimentos                    -> objetos con el nombre del alimento (propiedad opcional: grupo)
  Enemigos                     -> objetos con el nombre del enemigo
  Obstaculos                   -> objetos con el nombre del obstáculo
  Puntos                       -> objetos llamados Inicio y Meta
"""
import pygame
import pytmx
from pytmx.util_pygame import load_pygame

from personajes import Alimento, crear_enemigo
from obstaculos import crear_obstaculo


def cargar_mapa(ruta, mult=1.0):
    mapa = load_pygame(ruta)                     # lee el archivo .tmx de Tiled
    datos = {"muros": [], "alimentos": [], "enemigos": [],
             "obstaculos": [], "inicio": (64, 64), "meta": None}

    for capa in mapa.visible_layers:
        if not isinstance(capa, pytmx.TiledObjectGroup):
            continue                             # las capas de patrones solo se dibujan
        for obj in capa:
            rect = pygame.Rect(int(obj.x), int(obj.y), int(obj.width or 32), int(obj.height or 32))
            props = dict(obj.properties)
            if capa.name == "Colisiones":
                datos["muros"].append(rect)
            elif capa.name == "Alimentos":
                datos["alimentos"].append(Alimento(obj.name, rect, props.get("grupo")))
            elif capa.name == "Enemigos":
                enemigo = crear_enemigo(obj.name, rect, props, mult)
                if enemigo:
                    datos["enemigos"].append(enemigo)
            elif capa.name == "Obstaculos":
                obstaculo = crear_obstaculo(obj.name, rect, props, mult)
                if obstaculo:
                    datos["obstaculos"].append(obstaculo)
            elif obj.name == "Inicio":
                datos["inicio"] = (rect.x + 3, rect.y + 3)
            elif obj.name == "Meta":
                datos["meta"] = rect
    return mapa, datos


def crear_fondo(mapa):
    """Dibuja todas las capas de patrones del mapa una sola vez en una imagen."""
    fondo = pygame.Surface((mapa.width * mapa.tilewidth, mapa.height * mapa.tileheight))
    for capa in mapa.visible_layers:
        if isinstance(capa, pytmx.TiledTileLayer):
            for x, y, imagen in capa.tiles():
                fondo.blit(imagen, (x * mapa.tilewidth, y * mapa.tileheight))
    return fondo
