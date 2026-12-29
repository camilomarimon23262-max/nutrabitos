import math
import random

import pygame

from ayudas import ANCHO, ALTO, Ayudas, ventana, arial, blanco
from modulo_audio_nueva import audio


_escenas = (
    (
        "MATEO",
        "¿Un videojuego sobre alimentación? Suena interesante... veamos qué aventura esconde.",
        "EL DESCUBRIMIENTO",
    ),
    (
        "MATEO",
        "¡Espera! La pantalla está parpadeando... ese robot tiene un mensaje urgente.",
        "UNA SEÑAL EXTRAÑA",
    ),
    (
        "NUTRÁBITOS",
        "¡Mateo, escucha! La princesa Nutri, reina de las comidas saludables, fue secuestrada por el Mega-Combo. Sin ella, el reino pierde su luz. ¡Ayúdame a rescatarla!",
        "LA REINA ESTÁ EN PELIGRO",
    ),
    (
        "MATEO",
        "¡No dejaré que el reino pierda su luz! Cruzaré la ciudad, superaré todos los obstáculos y traeré a la reina Nutri de vuelta.",
        "LA PROMESA DE MATEO",
    ),
)
_indice_escena = 0
_inicio_escena = 0
_bloqueo_entrada_hasta = 0
_ultimo_indice_tecla = 0
_ultimo_tick = 0
_revelar_texto = False
_particulas = []
_margen_x = max(8, round(ANCHO * 0.045))
_margen_y = max(8, round(ALTO * 0.045))
_tamano_fondo = (ANCHO + _margen_x * 2, ALTO + _margen_y * 2)


def _preparar_fondos():
    fondos = []
    for indice in range(1, len(_escenas) + 1):
        imagen = pygame.image.load(
            f"./imagenes/historia/introduccion_{indice}.png"
        ).convert()
        ancho, alto = imagen.get_size()
        zona_ilustrada = imagen.subsurface(
            pygame.Rect(4, 4, ancho - 8, round(alto * 0.78) - 4)
        )
        escala = max(
            _tamano_fondo[0] / zona_ilustrada.get_width(),
            _tamano_fondo[1] / zona_ilustrada.get_height(),
        )
        tamano = (
            math.ceil(zona_ilustrada.get_width() * escala),
            math.ceil(zona_ilustrada.get_height() * escala),
        )
        fondos.append(pygame.transform.smoothscale(zona_ilustrada, tamano))
    return fondos


_fondos = _preparar_fondos()
_fuente_titulo = pygame.font.SysFont(arial, max(24, round(30 * ANCHO / 1280)), bold=True)
_fuente_etiqueta = pygame.font.SysFont(arial, max(14, round(17 * ANCHO / 1280)), bold=True)
_fuente_dialogo = pygame.font.SysFont(arial, max(18, round(27 * ANCHO / 1280)))
_fuente_pista = pygame.font.SysFont(arial, max(13, round(16 * ANCHO / 1280)), bold=True)
_capa_particulas = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)


def _crear_sombra():
    sombra = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    degradado = pygame.Surface((1, ALTO), pygame.SRCALPHA)
    for fila in range(ALTO):
        opacidad = round(8 + 105 * (fila / max(1, ALTO - 1)) ** 2)
        pygame.draw.line(degradado, (4, 16, 29, opacidad), (0, fila), (1, fila))
    sombra.blit(pygame.transform.scale(degradado, (ANCHO, ALTO)), (0, 0))
    pygame.draw.rect(sombra, (5, 15, 27, 38), (0, 0, ANCHO, ALTO))
    return sombra


_capa_sombra = _crear_sombra()


def _preparar_particulas():
    generador = random.Random(23)
    return [
        [
            generador.randrange(ANCHO),
            generador.randrange(ALTO),
            generador.uniform(0.7, 2.2),
            generador.uniform(7, 22),
            generador.uniform(0, math.tau),
        ]
        for _ in range(34)
    ]


def iniciar_historia():
    global _indice_escena, _inicio_escena, _bloqueo_entrada_hasta
    global _ultimo_indice_tecla, _ultimo_tick, _particulas, _revelar_texto
    _indice_escena = 0
    _inicio_escena = pygame.time.get_ticks()
    _bloqueo_entrada_hasta = _inicio_escena + 250
    _ultimo_indice_tecla = 0
    _ultimo_tick = _inicio_escena
    _revelar_texto = False
    _particulas = _preparar_particulas()
    audio.cambiar_musica("./sonidos/nutrabitos/suspense_opengameart.mp3")
    Ayudas.actual = "historia_nueva"


def _envolver_texto(texto, fuente, ancho_maximo):
    lineas = []
    linea = ""
    for palabra in texto.split():
        candidata = f"{linea} {palabra}".strip()
        if linea and fuente.size(candidata)[0] > ancho_maximo:
            lineas.append(linea)
            linea = palabra
        else:
            linea = candidata
    if linea:
        lineas.append(linea)
    return lineas


def _comenzar_partida():
    audio.detener_musica()
    pygame.mixer.stop()
    import arena_nueva
    import pantalla_carga_nueva

    arena_nueva.iniciar_partida()
    pantalla_carga_nueva.iniciar_carga("arena_nueva", "CIUDAD SALUDABLE")


def _avanzar_escena():
    global _indice_escena, _inicio_escena, _ultimo_indice_tecla, _revelar_texto
    if _indice_escena < len(_escenas) - 1:
        audio.reproducir_sfx("click")
        _indice_escena += 1
        _inicio_escena = pygame.time.get_ticks()
        _ultimo_indice_tecla = 0
        _revelar_texto = False
        if _indice_escena == 2:
            audio.reproducir_sfx("semaforo")
        elif _indice_escena == 3:
            audio.cambiar_musica("./sonidos/nutrabitos/musica_fondo_loop.wav")
    else:
        _comenzar_partida()


def _dibujar_fondo(tiempo):
    fondo = _fondos[_indice_escena]
    ancho_fondo, alto_fondo = fondo.get_size()
    max_x = max(0, ancho_fondo - ANCHO)
    max_y = max(0, alto_fondo - ALTO)
    fase = tiempo / 6500 + _indice_escena * 1.15
    x = round(max_x * (0.5 + 0.42 * math.sin(fase)))
    y = round(max_y * (0.5 + 0.35 * math.sin(fase * 0.72 + 1)))
    ventana.blit(fondo, (-x, -y))

    ventana.blit(_capa_sombra, (0, 0))


def _dibujar_particulas(delta, tiempo):
    _capa_particulas.fill((0, 0, 0, 0))
    for particula in _particulas:
        particula[1] = (particula[1] - particula[3] * delta / 1000) % ALTO
        x = (particula[0] + math.sin(tiempo / 1100 + particula[4]) * 0.18) % ANCHO
        pygame.draw.circle(
            _capa_particulas,
            (226, 255, 215, 72),
            (round(x), round(particula[1])),
            max(1, round(particula[2])),
        )
    ventana.blit(_capa_particulas, (0, 0))


def _dibujar_retrato(rect, hablante):
    color = (255, 210, 115) if hablante == "MATEO" else (104, 224, 180)
    pygame.draw.circle(ventana, (12, 34, 45), rect.center, rect.width // 2)
    pygame.draw.circle(ventana, color, rect.center, rect.width // 2, 3)
    if hablante == "MATEO":
        cabeza = pygame.Rect(0, 0, rect.width // 3, rect.width // 3)
        cabeza.center = (rect.centerx, rect.centery - rect.height // 8)
        pygame.draw.circle(ventana, (255, 218, 180), cabeza.center, cabeza.width // 2)
        pygame.draw.arc(
            ventana,
            (74, 47, 42),
            pygame.Rect(
                cabeza.left - 2,
                cabeza.top - 3,
                cabeza.width + 4,
                cabeza.height,
            ),
            math.pi,
            math.tau,
            4,
        )
        hombros = pygame.Rect(
            rect.left + rect.width // 4,
            rect.centery + rect.height // 7,
            rect.width // 2,
            rect.height // 3,
        )
        pygame.draw.ellipse(ventana, (69, 115, 145), hombros)
    else:
        pantalla = pygame.Rect(
            rect.centerx - rect.width // 3,
            rect.centery - rect.height // 4,
            2 * rect.width // 3,
            rect.height // 2,
        )
        pygame.draw.rect(ventana, (214, 247, 235), pantalla, border_radius=10)
        ojo_y = pantalla.centery
        for ojo_x in (pantalla.left + pantalla.width // 3, pantalla.right - pantalla.width // 3):
            pygame.draw.circle(ventana, (34, 133, 190), (ojo_x, ojo_y), max(2, rect.width // 15))


def _dibujar_dialogo(hablante, texto, tiempo):
    escala = max(0.75, min(1.35, ANCHO / 1280))
    posiciones = (0.50, 0.58, 0.30, 0.49)
    izquierda = round(ANCHO * posiciones[_indice_escena])
    ancho_panel = ANCHO - izquierda - round(ANCHO * 0.008)
    retrato_lado = round(62 * escala)
    ancho_texto = ancho_panel - retrato_lado - round(72 * escala)
    lineas_completas = _envolver_texto(texto, _fuente_dialogo, ancho_texto)
    alto_panel = max(
        round(ALTO * (0.39 if _indice_escena == 2 else 0.34)),
        round((76 + len(lineas_completas) * _fuente_dialogo.get_linesize() / escala + 36) * escala),
    )
    panel = pygame.Rect(
        izquierda,
        round(ALTO * 0.155),
        ancho_panel,
        alto_panel,
    )
    if _indice_escena == 2:
        punta = (round(ANCHO * 0.78), round(ALTO * 0.61))
        cola = (
            (panel.left + round(panel.width * 0.56), panel.bottom - 5),
            (panel.left + round(panel.width * 0.94), panel.bottom - 5),
            punta,
        )
        pygame.draw.polygon(ventana, (7, 24, 35), cola)
        pygame.draw.lines(ventana, (115, 222, 177), True, cola, 2)

    capa = pygame.Surface(panel.size, pygame.SRCALPHA)
    pygame.draw.rect(capa, (7, 24, 35, 255), capa.get_rect(), border_radius=22)
    pygame.draw.rect(capa, (115, 222, 177, 255), capa.get_rect(), 2, border_radius=22)
    ventana.blit(capa, panel.topleft)

    retrato = pygame.Rect(
        panel.left + round(22 * escala),
        panel.top + round(21 * escala),
        retrato_lado,
        retrato_lado,
    )
    _dibujar_retrato(retrato, hablante)

    nombre_color = (255, 214, 127) if hablante == "MATEO" else (118, 237, 177)
    nombre = _fuente_etiqueta.render(hablante, True, nombre_color)
    ventana.blit(nombre, (retrato.right + round(16 * escala), panel.top + round(18 * escala)))

    caracteres = len(texto) if _revelar_texto else min(len(texto), max(0, int(tiempo / 30)))
    texto_visible = texto[:caracteres]
    lineas = _envolver_texto(texto_visible, _fuente_dialogo, ancho_texto)
    x_texto = panel.left + round(22 * escala)
    y_texto = retrato.bottom + round(13 * escala)
    for linea in lineas:
        render = _fuente_dialogo.render(linea, True, blanco)
        ventana.blit(render, (x_texto, y_texto))
        y_texto += _fuente_dialogo.get_linesize()

    if _indice_escena == 2:
        objetivo = _fuente_pista.render(
            "MISIÓN  ·  RESCATAR A LA PRINCESA NUTRI",
            True,
            (164, 246, 190),
        )
        objetivo_rect = pygame.Rect(
            panel.left + round(22 * escala),
            y_texto + round(12 * escala),
            objetivo.get_width() + round(28 * escala),
            objetivo.get_height() + round(16 * escala),
        )
        pygame.draw.rect(ventana, (30, 92, 70), objetivo_rect, border_radius=10)
        pygame.draw.rect(ventana, (112, 218, 172), objetivo_rect, 1, border_radius=10)
        ventana.blit(
            objetivo,
            (
                objetivo_rect.left + round(14 * escala),
                objetivo_rect.centery - objetivo.get_height() // 2,
            ),
        )

    if caracteres < len(texto):
        if caracteres // 5 > _ultimo_indice_tecla // 5:
            audio.reproducir_sfx("tecla")
    else:
        pista = "ENTER  ·  CONTINUAR"
        if (pygame.time.get_ticks() // 450) % 2:
            pista = "ENTER  ·  CONTINUAR   ›"
        ayuda = _fuente_pista.render(pista, True, (167, 224, 196))
        ventana.blit(
            ayuda,
            (
                panel.right - ayuda.get_width() - round(24 * escala),
                panel.bottom - ayuda.get_height() - round(15 * escala),
            ),
        )
    return caracteres


def _dibujar_cabecera():
    _, _, titulo = _escenas[_indice_escena]
    margen = round(ANCHO * 0.075)
    alto_barra = max(72, round(ALTO * 0.16))
    barra = pygame.Surface((ANCHO, alto_barra), pygame.SRCALPHA)
    barra.fill((7, 24, 35, 255))
    ventana.blit(barra, (0, 0))
    if _indice_escena == 2:
        pulso = 0.5 + 0.5 * math.sin(pygame.time.get_ticks() / 190)
        color_borde = (round(188 + 45 * pulso), round(72 + 22 * pulso), 75)
    else:
        color_borde = (112, 218, 172)
    pygame.draw.line(ventana, color_borde, (0, alto_barra), (ANCHO, alto_barra), 3)

    insignia = pygame.Rect(margen, round(ALTO * 0.035), round(ANCHO * 0.55), round(82 * ALTO / 768))
    capa = pygame.Surface(insignia.size, pygame.SRCALPHA)
    pygame.draw.rect(capa, (7, 24, 35, 185), capa.get_rect(), border_radius=18)
    pygame.draw.rect(capa, (255, 218, 132, 205), capa.get_rect(), 1, border_radius=18)
    ventana.blit(capa, insignia.topleft)
    etiqueta = _fuente_etiqueta.render(f"CAPÍTULO 0{_indice_escena + 1}", True, (255, 218, 132))
    ventana.blit(etiqueta, (insignia.left + 16, insignia.top + round(11 * ALTO / 768)))
    titulo_render = _fuente_titulo.render(titulo, True, blanco)
    ventana.blit(
        titulo_render,
        (
            insignia.left + 16,
            insignia.bottom - titulo_render.get_height() - round(8 * ALTO / 768),
        ),
    )

    paso_ancho = round(20 * max(0.8, ANCHO / 1280))
    separacion = round(12 * max(0.8, ANCHO / 1280))
    inicio_x = ANCHO - margen - (4 * paso_ancho + 3 * separacion)
    y = round(ALTO * 0.075)
    for indice in range(4):
        color = (255, 220, 130) if indice == _indice_escena else (238, 247, 235, 150)
        pygame.draw.circle(ventana, color[:3], (inicio_x + indice * (paso_ancho + separacion), y), paso_ancho // 2)

    boton_saltar = pygame.Rect(
        ANCHO - margen - round(136 * ANCHO / 1280),
        round(ALTO * 0.095),
        round(136 * ANCHO / 1280),
        round(42 * ALTO / 768),
    )
    boton_capa = pygame.Surface(boton_saltar.size, pygame.SRCALPHA)
    pygame.draw.rect(boton_capa, (8, 24, 35, 190), boton_capa.get_rect(), border_radius=14)
    pygame.draw.rect(boton_capa, (230, 242, 235, 190), boton_capa.get_rect(), 1, border_radius=14)
    ventana.blit(boton_capa, boton_saltar.topleft)
    saltar = _fuente_pista.render("SALTAR  »", True, blanco)
    ventana.blit(saltar, saltar.get_rect(center=boton_saltar.center))
    return boton_saltar


def historia_nueva():
    global _ultimo_indice_tecla, _ultimo_tick, _revelar_texto
    ahora = pygame.time.get_ticks()
    delta = min(50, max(0, ahora - _ultimo_tick))
    _ultimo_tick = ahora
    tiempo = ahora - _inicio_escena
    _dibujar_fondo(tiempo)
    _dibujar_particulas(delta, tiempo)
    boton_saltar = _dibujar_cabecera()
    hablante, texto, _ = _escenas[_indice_escena]
    _ultimo_indice_tecla = _dibujar_dialogo(hablante, texto, tiempo)

    transcurrido = ahora - _inicio_escena
    if transcurrido < 480:
        entrada = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        pygame.draw.rect(entrada, (0, 0, 0, round(210 * (1 - transcurrido / 480))), entrada.get_rect())
        ventana.blit(entrada, (0, 0))

    audio.aplicar_musica()
    if ahora < _bloqueo_entrada_hasta:
        return
    for evento in Ayudas.EVENTOS:
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_s:
                _comenzar_partida()
                return
            if evento.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_RIGHT):
                if _ultimo_indice_tecla < len(texto):
                    _revelar_texto = True
                else:
                    _avanzar_escena()
                return
        elif evento.type == pygame.MOUSEBUTTONDOWN:
            if boton_saltar.collidepoint(evento.pos):
                audio.reproducir_sfx("click")
                _comenzar_partida()
                return
            if _ultimo_indice_tecla < len(texto):
                _revelar_texto = True
            else:
                _avanzar_escena()
            return
