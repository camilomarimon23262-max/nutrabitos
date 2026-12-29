"""Constantes generales del juego Nutrábitos."""
import os

ANCHO, ALTO = 960, 640
FPS = 60
TILE = 32
TITULO = "Nutrábitos"

BASE = os.path.dirname(os.path.abspath(__file__))
CARPETA_MAPAS = os.path.join(BASE, "mapas")
CARPETA_DATOS = os.path.join(BASE, "datos")

# Colores
BLANCO = (255, 255, 255)
NEGRO = (20, 20, 20)
VERDE = (46, 125, 50)
VERDE_CLARO = (129, 199, 132)
VERDE_OSCURO = (27, 94, 32)
ROJO = (211, 47, 47)
AMARILLO = (251, 192, 45)
NARANJA = (245, 124, 0)
AZUL = (30, 136, 229)
GRIS = (120, 120, 120)
GRIS_CLARO = (220, 220, 220)
CREMA = (255, 248, 225)
FONDO_MENU = (232, 245, 233)

# Reglas del juego
SALUD_MAX = 100
VELOCIDAD_BASE = 170          # píxeles por segundo
SANOS_NIVEL_1 = 7             # alimentos sanos para ganar el nivel 1
MUNICION_MAX = 10             # frutas que Nutri puede cargar para lanzarle al jefe (nivel 2)
GRUPOS_PLATO = ["fruta", "verdura", "proteina", "cereal", "agua"]

TIEMPO_NIVEL = {1: 150, 2: 180}
DIFICULTADES = {
    # nombre: (multiplicador de velocidad de enemigos, segundos extra)
    "Fácil": (0.6, 45),
    "Normal": (0.8, 20),
    "Difícil": (1.1, -15),
}

CONFIG_POR_DEFECTO = {
    "dificultad": "Normal",
    "volumen_musica": 5,
    "volumen_efectos": 7,
    "controles": "Flechas",
    "pantalla_completa": "No",
}
