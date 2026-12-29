import xml.etree.ElementTree as ET

import pygame

from ayudas import ANCHO, ALTO, ventana


RUTA_MAPA = "./mapas/nutrabitos/ciudad.tmx"
MAPA_XML = ET.parse(RUTA_MAPA).getroot()
MAPA_MERCADO_XML = ET.parse("./mapas/nutrabitos/mercado.tmx").getroot()
MAPAS_XML = {1: MAPA_XML, 2: MAPA_MERCADO_XML}
MAPA_BASE = pygame.image.load("./imagenes/mapa_urbano_base.png").convert()
MAPA_ANCHO = 800
MAPA_ALTO = 608
MAPA_RENDER = pygame.transform.scale(MAPA_BASE, (ANCHO, ALTO))
MERCADO_RENDER = None


def leer_objetos(nombre_capa, nivel=1):
    mapa = MAPAS_XML.get(nivel)
    if mapa is None:
        raise ValueError(f"No existe el mapa para el nivel {nivel}.")
    capa = mapa.find(f"./objectgroup[@name='{nombre_capa}']")
    if capa is None:
        raise ValueError(f"El mapa Tiled no contiene la capa '{nombre_capa}'.")
    return list(capa.findall("object"))


def escalar_rect_mapa(rect):
    x, y, ancho, alto = rect
    sx = ANCHO / MAPA_ANCHO
    sy = ALTO / MAPA_ALTO
    return pygame.Rect(round(x * sx), round(y * sy),
                       max(1, round(ancho * sx)), max(1, round(alto * sy)))


def _crear_fondo_mercado():
    fondo = pygame.Surface((MAPA_ANCHO, MAPA_ALTO))
    capa_suelo = MAPA_MERCADO_XML.find("./layer[@name='Suelo y pasillos']/data")
    if capa_suelo is None or capa_suelo.text is None:
        raise ValueError("El mapa del mercado no contiene datos para la capa de suelo.")

    tiles = [
        int(valor.strip())
        for valor in capa_suelo.text.split(",")
        if valor.strip()
    ]
    ancho_mapa = int(MAPA_MERCADO_XML.get("width", "0"))
    alto_mapa = int(MAPA_MERCADO_XML.get("height", "0"))
    tamano_tile = int(MAPA_MERCADO_XML.get("tilewidth", "16"))
    if len(tiles) != ancho_mapa * alto_mapa:
        raise ValueError("La capa de suelo del mercado no coincide con el tamaño del mapa.")

    tileset = pygame.image.load(
        "./mapas/nutrabitos/mercado_tiles.png"
    ).convert_alpha()
    columnas = tileset.get_width() // tamano_tile
    for indice, gid in enumerate(tiles):
        if gid == 0:
            continue
        indice_tile = gid - 1
        origen = pygame.Rect(
            indice_tile % columnas * tamano_tile,
            indice_tile // columnas * tamano_tile,
            tamano_tile,
            tamano_tile,
        )
        destino = (
            (indice % ancho_mapa) * tamano_tile,
            (indice // ancho_mapa) * tamano_tile,
        )
        fondo.blit(tileset, destino, origen)

    pygame.draw.rect(fondo, (42, 116, 76), (0, 0, MAPA_ANCHO, 72))
    pygame.draw.rect(fondo, (22, 79, 58), (0, 68, MAPA_ANCHO, 8))
    titulo = pygame.font.SysFont("arial", 26, bold=True).render(
        "MERCADO SALUDABLE", True, (255, 245, 200)
    )
    fondo.blit(titulo, (MAPA_ANCHO // 2 - titulo.get_width() // 2, 20))

    for objeto in leer_objetos("Obstaculos", 2):
        if objeto.get("type") == "CAJA":
            continue
        rect = pygame.Rect(
            round(float(objeto.get("x", 0))),
            round(float(objeto.get("y", 0))),
            round(float(objeto.get("width", 0))),
            round(float(objeto.get("height", 0))),
        )
        pygame.draw.rect(fondo, (90, 62, 42), rect.inflate(8, 8), border_radius=8)
        color = (72, 143, 88) if rect.width > rect.height else (100, 177, 205)
        pygame.draw.rect(fondo, color, rect, border_radius=6)
        pygame.draw.rect(fondo, (245, 232, 190), rect, 3, border_radius=6)
        if rect.width > rect.height:
            for x in range(rect.left + 18, rect.right - 8, 28):
                pygame.draw.circle(fondo, (255, 197, 72), (x, rect.centery), 7)
                pygame.draw.circle(fondo, (225, 75, 58), (x + 10, rect.centery + 9), 6)
        else:
            for y in range(rect.top + 16, rect.bottom - 8, 28):
                pygame.draw.line(fondo, (225, 248, 255), (rect.left + 8, y), (rect.right - 8, y), 3)

    for objeto in leer_objetos("Cajas registradoras", 2):
        rect = pygame.Rect(
            round(float(objeto.get("x", 0))),
            round(float(objeto.get("y", 0))),
            round(float(objeto.get("width", 0))),
            round(float(objeto.get("height", 0))),
        )
        pygame.draw.rect(fondo, (91, 56, 38), rect.inflate(6, 6), border_radius=6)
        pygame.draw.rect(fondo, (190, 119, 65), rect, border_radius=5)
        pygame.draw.rect(fondo, (245, 212, 157), rect.inflate(-8, -8), 2, border_radius=3)
        pantalla = pygame.Rect(rect.right - 15, rect.top + 5, 10, 8)
        pygame.draw.rect(fondo, (32, 77, 80), pantalla, border_radius=2)
        pygame.draw.line(
            fondo, (176, 230, 190),
            (pantalla.left + 2, pantalla.top + 2),
            (pantalla.right - 2, pantalla.top + 2), 1
        )
    return pygame.transform.scale(fondo, (ANCHO, ALTO))


def dibujar_mapa_urbano(nivel=1):
    global MERCADO_RENDER
    if nivel == 1:
        ventana.blit(MAPA_RENDER, (0, 0))
        return
    if MERCADO_RENDER is None:
        MERCADO_RENDER = _crear_fondo_mercado()
    ventana.blit(MERCADO_RENDER, (0, 0))


def obtener_obstaculos_mapa(nivel):
    return [
        escalar_rect_mapa((
            float(objeto.get("x", 0)),
            float(objeto.get("y", 0)),
            float(objeto.get("width", 0)),
            float(objeto.get("height", 0)),
        ))
        for objeto in leer_objetos("Obstaculos", nivel)
    ]


def obtener_limites_calle(nivel=1):
    if nivel == 2:
        return escalar_rect_mapa((0, 80, 768, 448))
    return escalar_rect_mapa((0, 96, 768, 416))


def obtener_meta_mapa(nivel=1):
    meta = leer_objetos("Meta", nivel)[0]
    return escalar_rect_mapa((
        float(meta.get("x", 0)),
        float(meta.get("y", 0)),
        float(meta.get("width", 0)),
        float(meta.get("height", 0)),
    ))


def obtener_inicio_jugador(ancho_jugador, alto_jugador, nivel=1):
    sx = ANCHO / MAPA_ANCHO
    sy = ALTO / MAPA_ALTO
    inicio = leer_objetos("Inicio", nivel)[0]
    return pygame.Vector2(
        round(float(inicio.get("x", 0)) * sx),
        round(float(inicio.get("y", 0)) * sy)
    )


def _obtener_recompensas_capa(nombre_capa, nivel):
    return [
        {
            "sprite": objeto.get("name", ""),
            "tipo": objeto.get("type", ""),
            "poder": objeto.get("class", ""),
            "rect": escalar_rect_mapa((
                float(objeto.get("x", 0)),
                float(objeto.get("y", 0)),
                float(objeto.get("width", 0)),
                float(objeto.get("height", 0)),
            )),
        }
        for objeto in leer_objetos(nombre_capa, nivel)
    ]


def obtener_recompensas_mapa(nivel=1):
    return _obtener_recompensas_capa("Recompensas", nivel)


def obtener_recompensas_jefe():
    return _obtener_recompensas_capa("Recompensas jefe", 2)


def obtener_semaforos_mapa():
    return [
        escalar_rect_mapa((
            float(objeto.get("x", 0)),
            float(objeto.get("y", 0)),
            float(objeto.get("width", 0)),
            float(objeto.get("height", 0)),
        ))
        for objeto in leer_objetos("Semaforos", 1)
    ]
