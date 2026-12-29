"""Nivel 2 de Nutrábitos: el Mercado Saludable del proyecto taller2, tal cual.

El código original está en la carpeta nivel2_taller2/ (mapa del mercado en Tiled,
Junko, el Mega-Combo, la princesa, HUD, diálogos, pausa y pantallas de victoria y
derrota). Este archivo solo lo arranca directamente en su nivel 2, le pasa los
datos del jugador de Nutrábitos y, al terminar, guarda la partida en el historial.
"""
import math
import os
import sys
from types import SimpleNamespace

import pygame

import persistencia
import ui
from logica import diagnostico

CARPETA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nivel2_taller2")
_m = None


def _cargar_modulos():
    """Importa los módulos de taller2 (una sola vez). Debe llamarse con cwd = CARPETA."""
    global _m
    if _m is None:
        if CARPETA not in sys.path:
            sys.path.insert(0, CARPETA)
        import ayudas
        import arena_nueva
        import pantalla_carga_nueva
        import victoria_nueva
        import derrota_nueva
        import ajustes_nuevo
        _m = SimpleNamespace(ayudas=ayudas, arena=arena_nueva, carga=pantalla_carga_nueva,
                             victoria=victoria_nueva, derrota=derrota_nueva, ajustes=ajustes_nuevo)
    return _m


def _preparar_nivel_2(m, sesion):
    """Igual que en taller2 cuando el jugador pasa del nivel 1 al mercado."""
    Ayudas = m.ayudas.Ayudas
    config = sesion["config"]
    audio_nb = ui.obtener_audio()
    Ayudas.usuario = sesion["usuario"] or ""
    Ayudas.controles = config.get("controles", "Flechas")
    Ayudas.dificultad = config.get("dificultad", "Normal")      # Fácil, Normal o Difícil
    Ayudas.volumen_musica = config.get("volumen_musica", 5) / 10
    Ayudas.musica_activa = config.get("volumen_musica", 5) > 0 and not audio_nb.silencio
    Ayudas.sfx_activo = config.get("volumen_efectos", 7) > 0 and not audio_nb.silencio
    Ayudas.ACCION = "ninguna"

    a = m.arena
    a.iniciar_partida()
    a.nivel_actual = 2
    a.items = a.generar_items(2)
    a.obstaculos = a.generar_obstaculos(2)
    a.meta_rect = a.obtener_meta_mapa(2)
    a.nivel2_saludables = 0
    a.jefe_activado = False
    a.reiniciar_jefe()
    a.musica_arena_cargada = False
    a.personaje_arena.coord = a.obtener_inicio_jugador(a.tamano, a.tamano, 2)
    a.jugador2(a.personaje_arena)
    a.jugador_creado = True
    a.mostrar_dialogo_personaje(
        "La princesa Nutri está cautiva en el mercado. ¡Vamos por ella!",
        "NUTRABITOS", 4800, forzar=True,
    )
    m.carga.iniciar_carga("instrucciones", "MERCADO SALUDABLE")   # al terminar la carga: cómo ganar


# ------------------------------------------------------------------ pantalla "¿Cómo ganar?"
_img_cache = {}


def _img(ruta, alto):
    clave = (ruta, alto)
    if clave not in _img_cache:
        imagen = pygame.image.load(ruta).convert_alpha()
        ancho = round(alto * imagen.get_width() / imagen.get_height())
        _img_cache[clave] = pygame.transform.smoothscale(imagen, (ancho, alto))
    return _img_cache[clave]


def _texto(v, txt, tam, color, pos, negrita=False, centro=False):
    img = pygame.font.SysFont("arial", tam, bold=negrita).render(txt, True, color)
    r = img.get_rect(center=pos) if centro else img.get_rect(topleft=pos)
    v.blit(img, r)
    return r


PASOS = [
    ("./imagenes/iconos/apple.png", "1. Come frutas y verduras",
     ["Cada fruta da +20 puntos y 1 manzana para lanzar.",
      "Junta 60 puntos. Evita las donas y gaseosas (-15)."]),
    ("./imagenes/jefe/reposo.png", "2. Ve a la META y vence al Mega-Combo",
     ["La META es la franja amarilla de la derecha.",
      "Presiona F y la manzana va sola al jefe. 5 golpes y cae."]),
    ("./imagenes/princesa/celebrar.png", "3. Rescata a la Princesa Nutri",
     ["Cuando el jefe caiga, vuelve a la META.",
      "¡Así ganas el nivel!"]),
]


def instrucciones(m, salir_juego):
    """Dibuja la explicación del nivel. Devuelve True cuando el jugador quiere empezar."""
    a = m.ayudas
    v = a.ventana
    ancho, alto = a.ANCHO, a.ALTO
    m.arena.dibujar_mapa_urbano(2)
    velo = pygame.Surface((ancho, alto), pygame.SRCALPHA)
    velo.fill((8, 30, 24, 185))
    v.blit(velo, (0, 0))
    tarjeta = pygame.Rect(0, 0, 760, 560)
    tarjeta.center = (ancho // 2, alto // 2)
    pygame.draw.rect(v, (248, 252, 246), tarjeta, border_radius=18)
    pygame.draw.rect(v, (46, 125, 50), (tarjeta.left, tarjeta.top, tarjeta.width, 10), border_top_left_radius=18,
                     border_top_right_radius=18)
    _texto(v, "¿Cómo ganar el Mercado Saludable?", 32, (27, 94, 32), (ancho // 2, tarjeta.top + 46), True, True)
    _texto(v, "El Mega-Combo tiene encerrada a la Princesa Nutri. ¡Tú puedes salvarla!", 18, (90, 100, 95),
           (ancho // 2, tarjeta.top + 82), centro=True)
    t = pygame.time.get_ticks() / 1000
    for i, (ruta, titulo, lineas) in enumerate(PASOS):
        y = tarjeta.top + 112 + i * 116
        caja = pygame.Rect(tarjeta.left + 30, y, tarjeta.width - 60, 104)
        pygame.draw.rect(v, (232, 245, 233), caja, border_radius=14)
        icono = _img(ruta, 78 if i else 58)
        v.blit(icono, icono.get_rect(center=(caja.left + 62, caja.centery + round(4 * math.sin(t * 3 + i)))))
        _texto(v, titulo, 22, (27, 94, 32), (caja.left + 124, caja.top + 14), True)
        for j, linea in enumerate(lineas):
            _texto(v, linea, 18, (45, 55, 50), (caja.left + 124, caja.top + 46 + j * 25))
    _texto(v, "Consejos: el agua te da un escudo · cuando el jefe muestra \"!\" va a lanzar: ¡muévete!",
           16, (110, 90, 30), (ancho // 2, tarjeta.bottom - 82), centro=True)
    _texto(v, "Flechas o WASD: mover   ·   F o clic: lanzar manzana   ·   P o ESC: pausa",
           16, (90, 100, 95), (ancho // 2, tarjeta.bottom - 60), centro=True)
    boton = pygame.Rect(0, 0, 260, 44)
    boton.center = (ancho // 2, tarjeta.bottom - 26)
    encima = boton.collidepoint(pygame.mouse.get_pos())
    pygame.draw.rect(v, (56, 142, 60) if encima else (46, 125, 50), boton, border_radius=12)
    _texto(v, "¡A jugar!  (Enter)", 21, (255, 255, 255), boton.center, True, True)
    for evento in a.Ayudas.EVENTOS:
        if evento.type == pygame.KEYDOWN and evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            return True
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1 and boton.collidepoint(evento.pos):
            return True
    return False


def _guardar_resultado(m, sesion, estado):
    a = m.arena
    diag = diagnostico(a.puntaje)
    persistencia.guardar_partida(sesion["usuario"], 2, a.puntaje, a.salud, estado, diag)
    sesion["resultado"] = {"nivel": 2, "puntaje": a.puntaje, "salud": a.salud,
                           "tiempo": 0, "diagnostico": diag,
                           "causa": "Rescataste a la princesa" if estado == "VICTORIA" else "Te quedaste sin salud"}


def ejecutar(ventana, reloj, sesion):
    """Juega el nivel 2 de taller2. Devuelve 'MENU' o 'SALIR'."""
    carpeta_antes = os.getcwd()
    audio_nb = ui.obtener_audio()
    if audio_nb.ok and audio_nb.musica:
        audio_nb.musica.stop()                     # taller2 trae su propia música
    os.chdir(CARPETA)                              # taller2 usa rutas como ./imagenes/...
    try:
        m = _cargar_modulos()
        _preparar_nivel_2(m, sesion)
        return _ciclo(m, sesion, reloj)
    finally:
        pygame.mixer.music.stop()
        if pygame.mixer.get_init():
            pygame.mixer.Channel(7).stop()
        os.chdir(carpeta_antes)
        audio_nb.iniciar_musica()


def _pantalla_instrucciones(m):
    if instrucciones(m, None):
        m.ayudas.Ayudas.actual = "arena_nueva"
        m.arena.mostrar_dialogo_personaje(
            "¡Vamos! Primero come frutas y verduras hasta tener 60 puntos.", "NUTRABITOS", 4500, forzar=True)


def _ciclo(m, sesion, reloj):
    Ayudas = m.ayudas.Ayudas
    pantallas = {
        "arena_nueva": m.arena.arena_nueva,
        "pantalla_carga_nueva": m.carga.pantalla_carga_nueva,
        "victoria_nueva": m.victoria.victoria_nueva,
        "derrota_nueva": m.derrota.derrota_nueva,
        "ajustes_nuevo": m.ajustes.ajustes_nuevo,
        "instrucciones": lambda: _pantalla_instrucciones(m),
    }
    anterior = Ayudas.actual
    resultado_guardado = False

    while True:                                    # mismo ciclo que main.py de taller2
        Ayudas.EVENTOS = ui.eventos()              # ui.eventos() también maneja F11
        for evento in Ayudas.EVENTOS:
            if ui.evento_salir(evento):
                return "SALIR"
            en_arena = Ayudas.actual == "arena_nueva"
            if en_arena and evento.type == pygame.KEYDOWN and evento.key in (pygame.K_ESCAPE, pygame.K_p):
                m.arena.pausar_despausar()
            if (en_arena and evento.type == pygame.WINDOWFOCUSLOST
                    and pygame.time.get_ticks() - ui.ultimo_cambio_pantalla > 1500):
                m.arena.pausado = True
            if (Ayudas.actual in ("victoria_nueva", "derrota_nueva")
                    and evento.type == pygame.KEYDOWN and evento.key == pygame.K_m):
                return "MENU"                      # "Presiona M para volver al menú"
            if evento.type == pygame.KEYUP:
                if evento.key == pygame.K_RIGHT:
                    Ayudas.ACCION = "pausado_derecha"
                if evento.key == pygame.K_LEFT:
                    Ayudas.ACCION = "pausado_izquierda"
                if evento.key == pygame.K_DOWN:
                    Ayudas.ACCION = "pausado_bajando"
                if evento.key == pygame.K_UP:
                    Ayudas.ACCION = "pausado_subiendo"

        # "VOLVER AL MENÚ" de la pausa -> menú de Nutrábitos.
        # "VOLVER" de los ajustes de sonido -> regresa a la partida pausada.
        if Ayudas.actual == "menu_nuevo":
            if anterior == "ajustes_nuevo":
                Ayudas.actual = "arena_nueva"
            else:
                return "MENU"

        if Ayudas.actual in ("victoria_nueva", "derrota_nueva") and not resultado_guardado:
            resultado_guardado = True
            _guardar_resultado(m, sesion, "VICTORIA" if Ayudas.actual == "victoria_nueva" else "DERROTA")

        m.ayudas.ventana.fill(m.ayudas.verdeGris)
        anterior = Ayudas.actual
        pantalla = pantallas.get(Ayudas.actual)
        if pantalla is None:
            return "MENU"
        pantalla()
        pygame.display.update()
        Ayudas.DT = reloj.tick(m.ayudas.FPS)


# ------------------------------------------------------------------ la historia (4 capítulos de taller2)
def ver_historia(ventana, reloj, sesion):
    """Muestra la historia de Mateo (CAPÍTULO 01 a 04) de taller2.

    Enter / clic avanza, S o el botón SALTAR la terminan. Devuelve el siguiente estado."""
    siguiente = sesion.pop("despues_historia", "MENU")
    carpeta_antes = os.getcwd()
    audio_nb = ui.obtener_audio()
    if audio_nb.ok and audio_nb.musica:
        audio_nb.musica.stop()
    os.chdir(CARPETA)
    try:
        m = _cargar_modulos()
        import historia_nueva
        Ayudas = m.ayudas.Ayudas
        config = sesion["config"] or {}
        Ayudas.musica_activa = config.get("volumen_musica", 5) > 0 and not audio_nb.silencio
        Ayudas.sfx_activo = config.get("volumen_efectos", 7) > 0 and not audio_nb.silencio
        Ayudas.volumen_musica = config.get("volumen_musica", 5) / 10
        terminada = {"si": False}
        historia_nueva._comenzar_partida = lambda: terminada.update(si=True)   # al final vuelve a Nutrábitos
        historia_nueva.iniciar_historia()
        while not terminada["si"]:
            Ayudas.EVENTOS = ui.eventos()
            for evento in Ayudas.EVENTOS:
                if ui.evento_salir(evento):
                    return "SALIR"
                if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                    terminada["si"] = True
            if terminada["si"]:
                break
            m.ayudas.ventana.fill((0, 0, 0))
            historia_nueva.historia_nueva()
            pygame.display.update()
            Ayudas.DT = reloj.tick(m.ayudas.FPS)
        sesion["historia_vista"] = True
        return siguiente
    finally:
        m_audio = sys.modules.get("modulo_audio_nueva")
        if m_audio:
            m_audio.audio.detener_musica()
        if pygame.mixer.get_init():
            pygame.mixer.stop()
        os.chdir(carpeta_antes)
        audio_nb.iniciar_musica()
