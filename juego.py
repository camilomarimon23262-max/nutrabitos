"""Ciclo principal del juego: eventos, movimiento, colisiones, victoria/derrota y dibujo."""
import random

import pygame

import niveles
import persistencia
import sprites
import ui
from config import ANCHO, FPS, BLANCO, ROJO, VERDE, AMARILLO, SANOS_NIVEL_1, MUNICION_MAX, TILE
from logica import aplicar_alimento, verificar_victoria, verificar_derrota, diagnostico, dar_municion
from pantallas import pausa
from personajes import Jugador, Alimento, FrutaDisparada

COLUMNA_ARENA_JEFE = 19          # al pasar esta columna el Mega-Combo se despierta
BOTON_PAUSA = pygame.Rect(ANCHO - 112, 4, 104, 26)
FRUTAS_REPUESTO = ["Manzanita", "Banano", "Brócoli", "Zanahoria"]


def ejecutar(ventana, reloj, sesion):
    if sesion["nivel"] == 2:                       # el Nivel 2 es el Mercado de taller2, tal cual
        import nivel_taller2
        return nivel_taller2.ejecutar(ventana, reloj, sesion)
    while True:
        resultado = jugar_nivel(ventana, reloj, sesion)
        if resultado != "REINICIAR":
            return resultado


def jugar_nivel(ventana, reloj, sesion):
    config = sesion["config"]
    nivel = niveles.cargar(sesion["nivel"], config["dificultad"])
    jugador = Jugador(nivel.inicio, config["controles"])
    tiempo_restante = float(nivel.tiempo_limite)
    estaba_en_meta = False
    espera_disparo = 0.0

    if not intro(ventana, reloj, nivel):
        return "SALIR"
    reloj.tick(FPS)

    while True:
        dt = min(reloj.tick(FPS) / 1000, 0.05)
        tiempo_restante -= dt
        espera_disparo = max(0.0, espera_disparo - dt)
        t = pygame.time.get_ticks() / 1000

        # ---------------------------------------------------------- eventos
        for evento in ui.eventos():
            if ui.evento_salir(evento):
                return "SALIR"
            ui.tecla_silencio(evento)
            # pausa: ESC, P, el botón ⏸ de la barra o si el jugador cambia de ventana
            pedir_pausa = (
                (evento.type == pygame.KEYDOWN and evento.key in (pygame.K_ESCAPE, pygame.K_p))
                or (evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1 and BOTON_PAUSA.collidepoint(evento.pos))
                or (evento.type == pygame.WINDOWFOCUSLOST
                    and pygame.time.get_ticks() - ui.ultimo_cambio_pantalla > 1500)
            )
            if pedir_pausa:
                opcion = pausa.ejecutar(ventana, reloj)
                if opcion in ("MENU", "SALIR", "REINICIAR"):
                    return opcion
                reloj.tick(FPS)
                continue
            # disparar frutas al jefe (solo Nivel 2)
            direccion = None
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_f:
                direccion = jugador.direccion
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                direccion = (evento.pos[0] - jugador.rect.centerx, evento.pos[1] - jugador.rect.centery)
            if direccion is not None and nivel.jefe and espera_disparo <= 0:
                if disparar(nivel, jugador, direccion):
                    espera_disparo = 0.28

        # ---------------------------------------------------------- movimiento
        muros = nivel.muros_actuales()
        jugador.mojado = False
        jugador.mover(pygame.key.get_pressed(), muros, dt)
        if not any(s.rect.colliderect(jugador.rect) for s in nivel.semaforos):
            jugador.pos_antes_cruce = (jugador.x, jugador.y)

        # ---------------------------------------------------------- obstáculos
        for obstaculo in nivel.obstaculos:
            obstaculo.actualizar(dt, nivel)
            obstaculo.revisar(jugador, nivel)

        # ---------------------------------------------------------- enemigos
        muros_enemigos = nivel.muros + [nivel.meta]           # los enemigos nunca entran a la meta
        for enemigo in nivel.enemigos:
            enemigo.actualizar(jugador, muros_enemigos, dt)
            if enemigo.visible and enemigo.activo and enemigo.rect.colliderect(jugador.rect):
                if aplicar_alimento(jugador, enemigo, muros):
                    nivel.flotar(f"-{enemigo.dano}", ROJO, jugador.rect.center)
                    nivel.sonido("dano")
                    if enemigo.nombre == "Mega-Combo":
                        jugador.empujar(-60, 0, muros)
                    else:
                        enemigo.reaparecer()
            for comida in getattr(enemigo, "proyectiles", []):
                if comida.rect.colliderect(jugador.rect) and aplicar_alimento(jugador, comida, muros):
                    comida.visible = False
                    nivel.flotar("-10", ROJO, jugador.rect.center)
                    nivel.sonido("dano")

        # ---------------------------------------------------------- alimentos sanos
        for alimento in nivel.alimentos[:]:
            if alimento.rect.colliderect(jugador.rect):
                aplicar_alimento(jugador, alimento, muros)
                nivel.alimentos.remove(alimento)
                texto = f"+{alimento.salud} {alimento.nombre}"
                if nivel.jefe:
                    antes = jugador.municion
                    dar_municion(jugador, alimento)
                    if jugador.municion > antes:
                        texto += "  +1 fruta"
                nivel.flotar(texto, VERDE, alimento.rect.center)
                nivel.sonido("comer")

        # ---------------------------------------------------------- jefe del Nivel 2
        if nivel.jefe:
            actualizar_jefe(nivel, jugador, dt)

        # ---------------------------------------------------------- meta
        cerca_meta = jugador.rect.colliderect(nivel.meta.inflate(8, 8))
        jugador.en_meta = nivel.puerta_abierta and cerca_meta
        if cerca_meta and not estaba_en_meta:
            if nivel.numero == 1 and jugador.sanos_recolectados < SANOS_NIVEL_1:
                falta = SANOS_NIVEL_1 - jugador.sanos_recolectados
                nivel.aviso(f"Te faltan {falta} alimentos sanos para entrar al colegio", ROJO)
            elif nivel.numero == 2 and not nivel.puerta_abierta:
                nivel.aviso("La jaula está cerrada: derrota al Mega-Combo primero", ROJO)
        estaba_en_meta = cerca_meta

        # ---------------------------------------------------------- victoria / derrota
        if verificar_victoria(jugador, nivel.numero):
            terminar(sesion, jugador, nivel, "VICTORIA", None, tiempo_restante)
            return "VICTORIA"
        causa = verificar_derrota(jugador, tiempo_restante, nivel.numero)
        if causa:
            dibujar(ventana, nivel, jugador, max(0, tiempo_restante), t)
            pygame.display.flip()
            pygame.time.wait(600)
            terminar(sesion, jugador, nivel, "DERROTA", causa, tiempo_restante)
            return "DERROTA"

        nivel.actualizar_mensajes(dt)
        dibujar(ventana, nivel, jugador, tiempo_restante, t)
        pygame.display.flip()


# =============================================================================== jefe y disparos
def disparar(nivel, jugador, direccion):
    """Lanza una fruta hacia la dirección indicada. Devuelve True si se pudo disparar."""
    jefe = nivel.jefe
    if not jefe.despierto or jefe.derrotado:
        return False
    if jugador.municion <= 0:
        nivel.aviso("¡No tienes frutas! Recoge alimentos sanos", ROJO, 1.5)
        return False
    if direccion == (0, 0):
        direccion = (1, 0)
    jugador.municion -= 1
    nivel.disparos.append(FrutaDisparada(jugador.rect.center, direccion))
    nivel.sonido("boton")
    return True


def actualizar_jefe(nivel, jugador, dt):
    jefe = nivel.jefe
    # 1) el jefe despierta cuando Nutri se acerca a su zona
    if not jefe.despierto and jugador.rect.right >= COLUMNA_ARENA_JEFE * TILE:
        jefe.despertar()
        nivel.aviso("¡El Mega-Combo despertó! Lánzale frutas con F o con clic")
        nivel.sonido("caja")
        reponer_frutas(nivel, jugador, 4)

    # 2) frutas lanzadas por Nutri
    for fruta in nivel.disparos:
        fruta.actualizar(nivel.muros, dt)
        if fruta.viva and not jefe.derrotado and fruta.rect.colliderect(jefe.rect):
            fruta.viva = False
            if jefe.golpear():
                jugador.puntaje += 10
                nivel.flotar(f"¡Golpe! Jefe {jefe.vida}/{jefe.vida_max}", AMARILLO, jefe.rect.midtop)
                nivel.sonido("comer")
    nivel.disparos = [f for f in nivel.disparos if f.viva]

    # 3) si se queda sin frutas, aparecen más en el mercado
    if jefe.despierto and not jefe.derrotado and jugador.municion == 0 and len(nivel.alimentos) < 2:
        nivel.t_reponer_frutas -= dt
        if nivel.t_reponer_frutas <= 0:
            reponer_frutas(nivel, jugador, 3)
            nivel.aviso("Aparecieron frutas nuevas en el mercado")
            nivel.t_reponer_frutas = 5.0

    # 4) jefe derrotado: se abre la jaula
    if jefe.derrotado and not nivel.puerta_abierta:
        nivel.puerta_abierta = True
        nivel.disparos.clear()
        jugador.puntaje += 50
        nivel.aviso("¡Mega-Combo derrotado! Corre a rescatar a la princesa")
        nivel.sonido("ganar")


def reponer_frutas(nivel, jugador, cantidad):
    """Pone frutas en casillas libres del mercado, lejos del jefe y del jugador."""
    libres = []
    for col in range(1, COLUMNA_ARENA_JEFE + 4):
        for fila in range(1, 19):
            r = pygame.Rect(col * TILE, fila * TILE, TILE, TILE)
            lejos = abs(r.centerx - jugador.rect.centerx) + abs(r.centery - jugador.rect.centery) > 96
            if lejos and not any(r.colliderect(m) for m in nivel.muros) \
                    and not any(r.colliderect(a.rect) for a in nivel.alimentos):
                libres.append(r)
    for r in random.sample(libres, min(cantidad, len(libres))):
        nivel.alimentos.append(Alimento(random.choice(FRUTAS_REPUESTO), r))


def terminar(sesion, jugador, nivel, estado, causa, tiempo_restante):
    if estado == "VICTORIA":
        jugador.puntaje += int(tiempo_restante)             # bonificación por tiempo
    diag = diagnostico(jugador.puntaje)
    persistencia.guardar_partida(sesion["usuario"], nivel.numero, jugador.puntaje, jugador.salud, estado, diag)
    sesion["resultado"] = {
        "nivel": nivel.numero, "puntaje": jugador.puntaje, "salud": jugador.salud,
        "tiempo": nivel.tiempo_limite - max(0, tiempo_restante), "diagnostico": diag, "causa": causa,
    }
    ui.obtener_audio().efecto("ganar" if estado == "VICTORIA" else "perder")


# =============================================================================== dibujo
def dibujar(ventana, nivel, jugador, tiempo_restante, t):
    ventana.blit(nivel.fondo, (0, 0))
    for o in nivel.obstaculos:
        o.dibujar_fondo(ventana, t)
    dibujar_meta(ventana, nivel, t)
    for a in nivel.alimentos:
        a.dibujar(ventana, t)
    for e in nivel.enemigos:
        e.dibujar(ventana, t)
    for fruta in nivel.disparos:
        fruta.dibujar(ventana)
    jugador.dibujar(ventana)
    for o in nivel.obstaculos:
        o.dibujar(ventana, t)
    nivel.dibujar_mensajes(ventana)
    dibujar_hud(ventana, nivel, jugador, tiempo_restante)


def dibujar_meta(ventana, nivel, t):
    m = nivel.meta
    if nivel.numero == 2:
        dibujar_princesa(ventana, nivel, t)
        return
    brillo = 120 + int(80 * abs(pygame.math.Vector2(1, 0).rotate(t * 180).x))
    pygame.draw.rect(ventana, (255, 235, 59), m.inflate(6, 6), 3, border_radius=4)
    ui.texto(ventana, "META", 14, (brillo, 90, 0), (m.centerx, m.top - 10), negrita=True)


def dibujar_princesa(ventana, nivel, t):
    """Princesa Vitamina dentro de su jaula (o libre si el jefe ya cayó)."""
    m = nivel.meta
    libre = nivel.puerta_abierta
    if libre:
        pose = "celebrar"
    elif nivel.jefe and nivel.jefe.despierto:
        pose = "ayuda"
    else:
        pose = "hablar" if int(t / 0.7) % 2 else "reposo"
    img = sprites.imagen(f"princesa/{pose}.png", alto=70)
    rect = img.get_rect(midbottom=(m.centerx, m.bottom + 2))
    jaula = m.inflate(8, 14).move(0, -4)
    if not libre:
        pygame.draw.rect(ventana, (30, 55, 74), jaula, border_radius=8)
    ventana.blit(img, rect)
    if libre:
        etiqueta, color = "¡RESCÁTAME!", (177, 255, 173)
        pygame.draw.rect(ventana, (255, 235, 59), jaula, 3, border_radius=8)
    else:
        pygame.draw.rect(ventana, (156, 207, 220), jaula, 3, border_radius=8)
        for x in range(jaula.left + 8, jaula.right - 4, 12):
            pygame.draw.line(ventana, (183, 226, 229), (x, jaula.top + 3), (x, jaula.bottom - 3), 2)
        etiqueta, color = ("¡AYUDA!" if nivel.jefe and nivel.jefe.despierto else "PRINCESA"), (245, 220, 150)
    img_t = ui.fuente(13, True).render(etiqueta, True, color)
    caja = img_t.get_rect(center=(jaula.centerx, jaula.top - 12)).inflate(12, 6)
    pygame.draw.rect(ventana, (30, 55, 74), caja, border_radius=6)
    ventana.blit(img_t, img_t.get_rect(center=caja.center))


def dibujar_hud(ventana, nivel, jugador, tiempo_restante):
    barra = pygame.Surface((ANCHO, 34), pygame.SRCALPHA)
    barra.fill((20, 40, 25, 215))
    ventana.blit(barra, (0, 0))
    ui.texto(ventana, f"Nivel {nivel.numero}", 18, AMARILLO, (12, 5), centro=False, negrita=True)

    # salud
    ui.texto(ventana, "Salud", 16, BLANCO, (100, 7), centro=False)
    pygame.draw.rect(ventana, (80, 80, 80), (150, 9, 150, 16), border_radius=8)
    color = VERDE if jugador.salud > 50 else ((251, 192, 45) if jugador.salud > 25 else ROJO)
    pygame.draw.rect(ventana, color, (150, 9, int(1.5 * jugador.salud), 16), border_radius=8)
    ui.texto(ventana, int(jugador.salud), 14, BLANCO, (225, 17), negrita=True)

    ui.texto(ventana, f"Puntos: {jugador.puntaje}", 18, BLANCO, (315, 5), centro=False)
    seg = max(0, int(tiempo_restante))
    ui.texto(ventana, f"Tiempo: {seg // 60}:{seg % 60:02d}", 18, ROJO if seg <= 20 else BLANCO, (450, 5), centro=False, negrita=seg <= 20)

    # objetivo
    if nivel.numero == 1:
        ventana.blit(pygame.transform.scale(sprites.obtener("Manzanita"), (24, 24)), (600, 5))
        listo = jugador.sanos_recolectados >= SANOS_NIVEL_1
        ui.texto(ventana, f"Sanos: {min(jugador.sanos_recolectados, SANOS_NIVEL_1)}/{SANOS_NIVEL_1}",
                 18, VERDE if listo else BLANCO, (628, 5), centro=False, negrita=listo)
    else:
        ventana.blit(sprites.imagen("proyectiles/apple.png", alto=22), (588, 6))
        ui.texto(ventana, f"{jugador.municion}/{MUNICION_MAX}", 18,
                 BLANCO if jugador.municion else ROJO, (614, 5), centro=False, negrita=True)
        jefe = nivel.jefe
        if jefe:
            if jefe.derrotado:
                estado, color = "Jefe: ¡vencido!", VERDE
            elif jefe.despierto:
                estado, color = f"Jefe: {jefe.vida}/{jefe.vida_max}", (255, 138, 128)
            else:
                estado, color = "Jefe: dormido", (180, 180, 220)
            ui.texto(ventana, estado, 17, color, (680, 6), centro=False, negrita=True)
    # botón de pausa
    encima = BOTON_PAUSA.collidepoint(pygame.mouse.get_pos())
    pygame.draw.rect(ventana, (255, 213, 79) if encima else (255, 255, 255), BOTON_PAUSA, border_radius=8)
    pygame.draw.rect(ventana, (40, 70, 45), (BOTON_PAUSA.x + 12, BOTON_PAUSA.y + 7, 4, 12))
    pygame.draw.rect(ventana, (40, 70, 45), (BOTON_PAUSA.x + 20, BOTON_PAUSA.y + 7, 4, 12))
    ui.texto(ventana, "Pausa (P)", 14, (40, 70, 45), (BOTON_PAUSA.x + 32, BOTON_PAUSA.y + 4), centro=False, negrita=True)


def intro(ventana, reloj, nivel):
    """Doña Fruta explica el objetivo del nivel antes de empezar."""
    fondo = nivel.fondo.copy()
    velo = pygame.Surface(fondo.get_size(), pygame.SRCALPHA)
    velo.fill((0, 0, 0, 140))
    while True:
        for evento in ui.eventos():
            if ui.evento_salir(evento):
                return False
            if (evento.type == pygame.KEYDOWN and evento.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER)) \
                    or (evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1):
                return True
        ventana.blit(fondo, (0, 0))
        ventana.blit(velo, (0, 0))
        caja = pygame.Rect(100, 130, ANCHO - 200, 370)
        ui.panel(ventana, caja)
        ventana.blit(sprites.dona_fruta(150), (caja.x + 20, caja.y + 90))
        if nivel.numero == 2:
            ventana.blit(sprites.imagen("princesa/ayuda.png", alto=110), (caja.right - 105, caja.y + 70))
            ventana.blit(sprites.imagen("jefe/reposo.png", alto=100), (caja.right - 120, caja.y + 190))
        ui.texto(ventana, f"Nivel {nivel.numero}: {nivel.nombre}", 28, (27, 94, 32), (caja.centerx, caja.y + 40), negrita=True)
        ancho_texto = 430 if nivel.numero == 2 else 520
        y = ui.texto_parrafo(ventana, "Objetivo: " + nivel.objetivo, 19, (20, 20, 20), pygame.Rect(caja.x + 190, caja.y + 85, ancho_texto, 140))
        ui.texto_parrafo(ventana, "Doña Fruta dice: " + nivel.consejo, 17, (90, 90, 90), pygame.Rect(caja.x + 190, y + 12, ancho_texto, 150))
        ui.texto(ventana, f"Tiempo: {nivel.tiempo_limite} s   ·   Presiona Enter para empezar", 18, (30, 136, 229), (caja.centerx, caja.bottom - 28), negrita=True)
        pygame.display.flip()
        reloj.tick(FPS)
