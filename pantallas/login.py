"""Pantallas de inicio de sesión y registro de usuario."""
import math

import pygame

import persistencia
import sprites
import ui
from config import ANCHO, ALTO, FPS, ROJO, VERDE, VERDE_OSCURO, AZUL, GRIS, NEGRO

MAX_INTENTOS = 3
SEGUNDOS_BLOQUEO = 30
TARJETA_X = 520
TARJETA_ANCHO = 400
CENTRO_TARJETA = TARJETA_X + TARJETA_ANCHO // 2


def _iniciar_sesion(sesion, usuario):
    sesion["usuario"] = usuario.strip()
    sesion["config"] = persistencia.cargar_config(sesion["usuario"])
    audio = ui.obtener_audio()
    audio.configurar(sesion["config"])
    audio.iniciar_musica()
    if ui.es_pantalla_completa():          # si ya puso pantalla completa en el login, se respeta
        sesion["config"]["pantalla_completa"] = "Sí"
        persistencia.guardar_config(sesion["usuario"], sesion["config"])
    else:
        ui.aplicar_pantalla(sesion["config"])


def dibujar_presentacion(ventana):
    """Lado izquierdo: título, personajes y lo que trae el juego."""
    t = pygame.time.get_ticks() / 1000
    ui.texto_sombra(ventana, "NUTRÁBITOS", 62, VERDE_OSCURO, (255, 95))
    ui.texto(ventana, "Come sano, gana energía", 22, VERDE, (255, 145))
    # personajes sobre una sombra
    sombra = pygame.Surface((360, 40), pygame.SRCALPHA)
    pygame.draw.ellipse(sombra, (30, 80, 40, 60), sombra.get_rect())
    ventana.blit(sombra, (75, 392))
    ventana.blit(sprites.obtener("nutri", 128), (90, 280 + 6 * math.sin(t * 3)))
    ventana.blit(sprites.dona_fruta(130), (200, 285 + 5 * math.sin(t * 3 + 1)))
    princesa = sprites.imagen("princesa/reposo.png", alto=150)
    ventana.blit(princesa, (330, 262 + 5 * math.sin(t * 3 + 2)))
    # tres características del juego
    items = [("Manzanita", "2 niveles llenos de retos"),
             ("Brócoli", "Rescata a la Princesa Nutri"),
             ("Gota de Agua", "Aprende a comer sano jugando")]
    for i, (icono, txt) in enumerate(items):
        y = 465 + i * 42
        caja = pygame.Rect(70, y - 17, 370, 34)
        s = pygame.Surface(caja.size, pygame.SRCALPHA)
        pygame.draw.rect(s, (255, 255, 255, 150), s.get_rect(), border_radius=17)
        ventana.blit(s, caja.topleft)
        ventana.blit(pygame.transform.smoothscale(sprites.obtener(icono), (26, 26)), (82, y - 13))
        ui.texto(ventana, txt, 18, (40, 70, 45), (118, y - 12), centro=False)


def _pie(ventana):
    ui.texto(ventana, "F11: pantalla completa   ·   Tab: cambiar de campo   ·   Enter: continuar",
             14, (60, 100, 70), (ANCHO // 2, ALTO - 14))


def ejecutar(ventana, reloj, sesion):
    campos = [ui.CampoTexto("Usuario", (CENTRO_TARJETA, 285), ancho=330, icono="usuario"),
              ui.CampoTexto("Contraseña", (CENTRO_TARJETA, 370), ancho=330, oculto=True, icono="candado")]
    ui.enfocar(campos, 0)
    b_ingresar = ui.Boton("Ingresar", (CENTRO_TARJETA, 455), ancho=330, alto=52)
    b_registro = ui.Boton("Crear cuenta nueva", (CENTRO_TARJETA, 545), ancho=330, alto=46, color=AZUL, estilo="contorno", tam_texto=19)
    b_salir = ui.Boton("Salir", (60, 32), ancho=90, alto=36, color=GRIS, estilo="contorno", tam_texto=16)
    mensaje, color_msg = "", ROJO
    intentos = sesion.get("intentos_fallidos", 0)
    bloqueado_hasta = sesion.get("bloqueado_hasta", 0)

    while True:
        ahora = pygame.time.get_ticks()
        bloqueado = ahora < bloqueado_hasta
        intentar = False
        for evento in ui.eventos():
            if ui.evento_salir(evento) or b_salir.clic(evento):
                return "SALIR"
            if b_registro.clic(evento):
                return "REGISTRO"
            for c in campos:
                c.manejar(evento)
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_TAB:
                    ui.enfocar(campos, 1 if campos[0].activo else 0)
                elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    intentar = True
            if b_ingresar.clic(evento):
                intentar = True

        if intentar and not bloqueado:
            usuario, clave = campos[0].valor, campos[1].valor
            if usuario.strip() == "" or clave == "":
                mensaje, color_msg = "Escribe tu usuario y tu contraseña", ROJO
            elif persistencia.validar_login(usuario, clave):
                sesion["intentos_fallidos"] = 0
                _iniciar_sesion(sesion, usuario)
                ui.obtener_audio().efecto("ganar")
                return "MENU"
            else:
                intentos += 1
                campos[1].valor = ""
                ui.obtener_audio().efecto("dano")
                if intentos >= MAX_INTENTOS:
                    bloqueado_hasta = ahora + SEGUNDOS_BLOQUEO * 1000
                    intentos = 0
                    mensaje = ""
                else:
                    mensaje, color_msg = f"Datos incorrectos · te quedan {MAX_INTENTOS - intentos} intentos", ROJO
                sesion["intentos_fallidos"] = intentos
                sesion["bloqueado_hasta"] = bloqueado_hasta

        # ---- dibujo
        ui.fondo(ventana)
        dibujar_presentacion(ventana)
        tarjeta = pygame.Rect(TARJETA_X, 70, TARJETA_ANCHO, 520)
        ui.tarjeta(ventana, tarjeta)
        pygame.draw.circle(ventana, (232, 245, 233), (CENTRO_TARJETA, 128), 36)
        ventana.blit(pygame.transform.smoothscale(sprites.obtener("Manzanita"), (44, 44)), (CENTRO_TARJETA - 22, 104))
        ui.texto(ventana, "¡Hola de nuevo!", 30, VERDE_OSCURO, (CENTRO_TARJETA, 192), negrita=True)
        ui.texto(ventana, "Inicia sesión para seguir jugando", 17, GRIS, (CENTRO_TARJETA, 222))
        for c in campos:
            c.dibujar(ventana)
        b_ingresar.activo = not bloqueado
        b_ingresar.dibujar(ventana)
        if bloqueado:
            seg = (bloqueado_hasta - ahora) // 1000 + 1
            ui.texto(ventana, f"Demasiados intentos. Espera {seg} s", 16, ROJO, (CENTRO_TARJETA, 412), negrita=True)
        elif mensaje:
            ui.texto(ventana, mensaje, 16, color_msg, (CENTRO_TARJETA, 412), negrita=True)
        pygame.draw.line(ventana, (225, 232, 227), (TARJETA_X + 40, 500), (TARJETA_X + TARJETA_ANCHO - 40, 500))
        ui.texto(ventana, "¿Primera vez aquí?", 15, GRIS, (CENTRO_TARJETA, 512))
        b_registro.dibujar(ventana)
        b_salir.dibujar(ventana)
        _pie(ventana)
        pygame.display.flip()
        reloj.tick(FPS)


def _requisito(ventana, cumple, txt, pos):
    x, y = pos
    color = VERDE if cumple else (170, 175, 172)
    pygame.draw.circle(ventana, color, (x + 8, y), 8)
    if cumple:
        pygame.draw.lines(ventana, (255, 255, 255), False, [(x + 4, y), (x + 7, y + 3), (x + 12, y - 3)], 2)
    ui.texto(ventana, txt, 15, (60, 90, 65) if cumple else GRIS, (x + 22, y - 10), centro=False)


def ejecutar_registro(ventana, reloj, sesion):
    campos = [ui.CampoTexto("Usuario (máx. 15 letras)", (CENTRO_TARJETA, 245), ancho=330, maximo=15, icono="usuario"),
              ui.CampoTexto("Contraseña", (CENTRO_TARJETA, 322), ancho=330, oculto=True, icono="candado"),
              ui.CampoTexto("Confirmar contraseña", (CENTRO_TARJETA, 399), ancho=330, oculto=True, icono="candado")]
    ui.enfocar(campos, 0)
    b_crear = ui.Boton("Crear cuenta", (CENTRO_TARJETA, 515), ancho=330, alto=52)
    b_volver = ui.Boton("Ya tengo cuenta: iniciar sesión", (CENTRO_TARJETA, 568), ancho=330, alto=30,
                        color=AZUL, estilo="enlace", tam_texto=16)
    mensaje = ""

    while True:
        crear = False
        for evento in ui.eventos():
            if ui.evento_salir(evento):
                return "SALIR"
            if b_volver.clic(evento) or (evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE):
                return "LOGIN"
            for c in campos:
                c.manejar(evento)
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_TAB:
                    actual = next((i for i, c in enumerate(campos) if c.activo), -1)
                    ui.enfocar(campos, (actual + 1) % len(campos))
                elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    crear = True
            if b_crear.clic(evento):
                crear = True

        if crear:
            resultado = persistencia.registrar_usuario(campos[0].valor, campos[1].valor, campos[2].valor)
            if resultado == "OK":
                _iniciar_sesion(sesion, campos[0].valor)
                ui.obtener_audio().efecto("ganar")
                sesion["mostrar_manual"] = True       # a un jugador nuevo le mostramos el manual
                return "MENU"
            mensaje = resultado
            ui.obtener_audio().efecto("dano")

        ui.fondo(ventana)
        dibujar_presentacion(ventana)
        tarjeta = pygame.Rect(TARJETA_X, 50, TARJETA_ANCHO, 550)
        ui.tarjeta(ventana, tarjeta)
        ui.texto(ventana, "Crea tu cuenta", 30, VERDE_OSCURO, (CENTRO_TARJETA, 105), negrita=True)
        ui.texto(ventana, "Es rápido y tu progreso queda guardado", 16, GRIS, (CENTRO_TARJETA, 138))
        for c in campos:
            c.dibujar(ventana)
        clave, confirma = campos[1].valor, campos[2].valor
        _requisito(ventana, len(clave) >= 4, "Mínimo 4 caracteres", (TARJETA_X + 34, 446))
        _requisito(ventana, clave != "" and clave == confirma, "Las contraseñas coinciden", (TARJETA_X + 192, 446))
        if mensaje:
            ui.texto(ventana, mensaje, 16, ROJO, (CENTRO_TARJETA, 476), negrita=True)
        b_crear.dibujar(ventana)
        b_volver.dibujar(ventana)
        _pie(ventana)
        pygame.display.flip()
        reloj.tick(FPS)
