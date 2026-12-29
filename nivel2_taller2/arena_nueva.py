from types import SimpleNamespace

from ayudas import *
from jugador import jugador2
from persistencia_nueva import registrar_partida
from modulo_items_nueva import (
    generar_items_nueva,
    generar_recompensas_jefe,
    calcular_impacto_nutricional,
    dibujar_items_nueva,
)
from modulo_obstaculos_nueva import (
    generar_obstaculos_nueva,
)
from modulo_hud_nueva import dibujar_hud_nueva
from modulo_pausa_nueva import dibujar_menu_pausa_nueva
from mapa_urbano_nueva import (
    dibujar_mapa_urbano,
    obtener_limites_calle,
    obtener_meta_mapa,
    obtener_inicio_jugador,
)
from modulo_habilidad_nueva import (
    reiniciar_habilidad,
    multiplicador_velocidad,
    registrar_manzana_recogida,
    actualizar_y_dibujar_habilidad,
)
from modulo_combos_nueva import (
    reiniciar_combos,
    registrar_consumo,
    recoger_agua,
    multiplicador_puntaje,
    tiene_escudo,
    dibujar_efectos_combos,
)
from modulo_efectos_nueva import (
    reiniciar_efectos,
    mostrar_recompensa,
    notificar_dano,
    dibujar_efectos,
)
from modulo_semaforos_nueva import reiniciar_semaforos, actualizar_semaforos
from modulo_jefe_nueva import (
    reiniciar_jefe,
    activar_jefe,
    jefe_derrotado,
    jefe_rect,
    golpear_jefe,
    salud_jefe,
    actualizar_jefe,
    dibujar_victoria_jefe,
    dano_ataque_jefe,
    VIDA_JEFE,
)
from modulo_audio_nueva import audio
from modulo_dialogos_nueva import (
    reiniciar_dialogos,
    mostrar_dialogo_personaje,
    dibujar_dialogo_personaje,
)
from modulo_princesa_nueva import dibujar_princesa_en_mercado


personaje_arena = SimpleNamespace(
    archivo="mateo",                       # personaje principal: Mateo (antes era Junko)
    imagen="./imagenes/mateo/esperando/1.png",
    size=VECTOR(40, 40),
    coord=VECTOR(66 * ANCHO / 800, 290 * ALTO / 608),
    velocidad=4,
    indice=0,
    movimientos=[],
    direccion=pygame.math.Vector2(0, 0)
)


jugador_creado = False
musica_arena_cargada = False
nivel_actual = 1
salud = 100
puntaje = 0
velocidad = 5
tamano = 40
items = []
meta_rect = obtener_meta_mapa()
registrado = False
pausado = False
reiniciar_habilidad()
velocidad_actual_x = 0
velocidad_actual_y = 0
ultimo_cambio_animacion = 0
indice_animacion_movimiento = 0
obstaculos = []
ultimo_golpe_obstaculo = 0
nivel2_saludables = 0
jefe_activado = False
direccion_idle = 0
municion_saludable = 0
proyectiles_saludables = []
ultimo_disparo_saludable = 0
direccion_disparo = pygame.math.Vector2(1, 0)
sprite_comida_disparo = pygame.image.load(
    "./imagenes/iconos/apple.png"
).convert_alpha()

# --- ayudas para que el Nivel 2 sea más fácil y más claro
PUNTOS_PARA_JEFE = 60
DANO_OBSTACULO = 5
invulnerable_hasta = 0          # después de un golpe, el jugador parpadea y no recibe daño un momento
reponer_frutas_en = 0           # si se acaban las manzanas durante el jefe, aparecen frutas nuevas
ultimo_aviso_meta = 0


def tamano_sprite(imagen):
    """Tamaño del personaje respetando sus proporciones (antes se estiraba a un cuadrado)."""
    alto = round(tamano * 1.35)
    return max(8, round(alto * imagen.get_width() / max(1, imagen.get_height()))), alto


def avisar(texto, hablante="NUTRABITOS", duracion=3200):
    """Muestra un consejo, sin repetirlo más de una vez cada 3 segundos."""
    global ultimo_aviso_meta
    ahora = pygame.time.get_ticks()
    if ahora - ultimo_aviso_meta >= 3000:
        ultimo_aviso_meta = ahora
        mostrar_dialogo_personaje(texto, hablante, duracion, forzar=True)


def objetivo_actual():
    """Devuelve (paso, texto, progreso 0-1 o None) para la barra de objetivo."""
    if nivel_actual != 2:
        return None
    if not jefe_activado and puntaje < PUNTOS_PARA_JEFE:
        return 1, f"Come frutas y verduras: {puntaje}/{PUNTOS_PARA_JEFE} puntos", puntaje / PUNTOS_PARA_JEFE
    if not jefe_activado:
        return 2, "¡Ya tienes los puntos! Ve a la META amarilla de la derecha", None
    if not jefe_derrotado():
        golpes = VIDA_JEFE - salud_jefe()
        return 2, f"Lanza manzanas al Mega-Combo con F o clic: {golpes}/{VIDA_JEFE} golpes", golpes / VIDA_JEFE
    return 3, "¡Ganaste la pelea! Vuelve a la META y rescata a la princesa", None


def dibujar_objetivo():
    datos = objetivo_actual()
    if datos is None:
        return
    paso, texto, progreso = datos
    ahora = pygame.time.get_ticks()
    fuente = pygame.font.SysFont(arial, 17, bold=True)
    etiqueta = fuente.render(f"PASO {paso}/3", True, (255, 225, 120))
    frase = fuente.render(texto, True, blanco)
    ancho = etiqueta.get_width() + frase.get_width() + 46
    panel = pygame.Rect(0, 0, ancho, 30)
    panel.midbottom = (ANCHO // 2 + 150, ALTO - 4)
    if panel.right > ANCHO - 6:
        panel.right = ANCHO - 6
    fondo = pygame.Surface(panel.size, pygame.SRCALPHA)
    pygame.draw.rect(fondo, (12, 45, 38, 225), fondo.get_rect(), border_radius=9)
    ventana.blit(fondo, panel)
    pygame.draw.rect(ventana, (120, 220, 150), panel, 2, border_radius=9)
    ventana.blit(etiqueta, (panel.left + 12, panel.centery - etiqueta.get_height() // 2))
    ventana.blit(frase, (panel.left + 30 + etiqueta.get_width(), panel.centery - frase.get_height() // 2))
    if progreso is not None:
        barra = pygame.Rect(panel.left + 8, panel.bottom - 5, panel.width - 16, 3)
        pygame.draw.rect(ventana, (95, 220, 130), (barra.left, barra.top, round(barra.width * min(1, progreso)), 3))
    # flecha que señala la META cuando hay que ir hacia ella
    if paso in (2, 3) and (not jefe_activado or jefe_derrotado()):
        brillo = 3 + round(2 * math.sin(ahora / 120))
        pygame.draw.rect(ventana, (255, 245, 150), meta_rect.inflate(brillo * 2, 0), brillo, border_radius=10)
        y = max(meta_rect.top + 30, min(meta_rect.bottom - 30, personaje_arena.sprite.rect.centery))
        x = meta_rect.left - 62 + round(8 * math.sin(ahora / 150))
        pygame.draw.polygon(ventana, (255, 220, 60), [(x, y - 16), (x + 22, y), (x, y + 16)])
        pygame.draw.polygon(ventana, (90, 60, 10), [(x, y - 16), (x + 22, y), (x, y + 16)], 2)


def disparar_comida(direccion=None):
    global municion_saludable, ultimo_disparo_saludable
    ahora = pygame.time.get_ticks()
    if municion_saludable <= 0 or ahora - ultimo_disparo_saludable < 280:
        return
    if direccion is None:
        direccion = direccion_disparo
    if direccion.length_squared() == 0:
        direccion = pygame.math.Vector2(1, 0)
    direccion = direccion.normalize()
    escala = min(ANCHO / 800, ALTO / 608)
    tamano_disparo = max(24, round(30 * escala))
    rect = pygame.Rect(0, 0, tamano_disparo, tamano_disparo)
    rect.center = personaje_arena.sprite.rect.center
    proyectiles_saludables.append({
        "rect": rect,
        "vel": direccion * (8.5 * escala),
        "sprite": pygame.transform.scale(
            sprite_comida_disparo,
            (tamano_disparo, tamano_disparo),
        ),
    })
    municion_saludable -= 1
    ultimo_disparo_saludable = ahora
    audio.reproducir_sfx("saludable")


def actualizar_proyectiles():
    global proyectiles_saludables, salud, puntaje
    dt = max(0.5, Ayudas.DT / 16.67)
    quedan = []
    objetivo = jefe_rect() if jefe_activado and not jefe_derrotado() else None
    for proyectil in proyectiles_saludables:
        if objetivo is not None:          # las manzanas se curvan un poco hacia el jefe
            hacia = pygame.math.Vector2(objetivo.center) - pygame.math.Vector2(proyectil["rect"].center)
            if hacia.length_squared():
                deseada = hacia.normalize() * proyectil["vel"].length()
                proyectil["vel"] = proyectil["vel"].lerp(deseada, 0.08)
        proyectil["rect"].x += round(proyectil["vel"].x * dt)
        proyectil["rect"].y += round(proyectil["vel"].y * dt)
        ventana.blit(proyectil["sprite"], proyectil["rect"])
        impacto = objetivo is not None and proyectil["rect"].colliderect(objetivo)
        if impacto:
            if golpear_jefe():
                # premio por acertar: +10 puntos y +5 de salud
                puntaje += 10
                salud = min(100, salud + 5)
                mostrar_recompensa(
                    objetivo.center,
                    f"¡GOLPE! {salud_jefe()}/{VIDA_JEFE}" if salud_jefe() else "¡K.O.!",
                    (150, 255, 150),
                )
                if salud_jefe() == 2:
                    avisar("¡Está furioso! Muévete para esquivar: dos golpes más y cae.")
        elif ventana.get_rect().colliderect(proyectil["rect"]):
            quedan.append(proyectil)
    proyectiles_saludables = quedan


def generar_obstaculos(nivel):
    return generar_obstaculos_nueva(nivel)


def calcular_impacto(tipo, multiplicador=1):
    global salud, puntaje, velocidad, tamano
    salud, puntaje, velocidad, tamano = calcular_impacto_nutricional(
        tipo, salud, puntaje, velocidad, tamano, multiplicador
    )
    return salud, puntaje, velocidad, tamano


def generar_items(nivel):
    return generar_items_nueva(nivel)


def iniciar_partida():
    global jugador_creado, musica_arena_cargada, nivel_actual, salud, puntaje
    global velocidad, tamano, items, registrado, velocidad_actual_x
    global velocidad_actual_y, ultimo_cambio_animacion, indice_animacion_movimiento
    global obstaculos, ultimo_golpe_obstaculo, pausado, meta_rect
    global municion_saludable, proyectiles_saludables, ultimo_disparo_saludable
    global direccion_disparo
    global nivel2_saludables, jefe_activado, direccion_idle
    global invulnerable_hasta, reponer_frutas_en, ultimo_aviso_meta

    invulnerable_hasta = 0
    reponer_frutas_en = 0
    ultimo_aviso_meta = 0
    nivel_actual = 1
    salud = 100
    puntaje = 0
    Ayudas.comidas_saludables = 0
    Ayudas.comidas_chatarra = 0
    velocidad = 4
    tamano = max(28, round(34 * min(ANCHO / 800, ALTO / 608)))
    items = generar_items(nivel_actual)
    obstaculos = generar_obstaculos(nivel_actual)
    registrado = False
    velocidad_actual_x = 0
    velocidad_actual_y = 0
    ultimo_cambio_animacion = 0
    indice_animacion_movimiento = 0
    ultimo_golpe_obstaculo = 0
    pausado = False
    nivel2_saludables = 0
    jefe_activado = False
    direccion_idle = 0
    municion_saludable = 0
    proyectiles_saludables = []
    ultimo_disparo_saludable = 0
    direccion_disparo = pygame.math.Vector2(1, 0)
    meta_rect = obtener_meta_mapa(nivel_actual)
    reiniciar_habilidad()
    reiniciar_combos()
    reiniciar_efectos()
    reiniciar_semaforos()
    reiniciar_jefe()
    reiniciar_dialogos()
    mostrar_dialogo_personaje(
        "Debo cruzar la ciudad y superar los obstáculos para llegar al mercado.",
        Ayudas.usuario.upper() or "JUGADOR",
        4200,
        forzar=True,
    )
    audio.reiniciar_eventos_unicos()
    jugador_creado = False
    musica_arena_cargada = False
    personaje_arena.coord = obtener_inicio_jugador(tamano, tamano)
    personaje_arena.size = VECTOR(tamano, tamano)
    personaje_arena.velocidad = velocidad
    personaje_arena.movimientos = []


def pausar_despausar():
    global pausado
    pausado = not pausado


def arena_nueva():
    global jugador_creado, musica_arena_cargada, nivel_actual, salud, puntaje
    global velocidad, tamano, items, registrado, velocidad_actual_x
    global velocidad_actual_y, ultimo_cambio_animacion, indice_animacion_movimiento
    global obstaculos, ultimo_golpe_obstaculo, pausado, meta_rect
    global nivel2_saludables, jefe_activado, direccion_idle
    global municion_saludable, direccion_disparo
    global invulnerable_hasta, reponer_frutas_en

    dibujar_mapa_urbano(nivel_actual)

    if not musica_arena_cargada:
        ruta_musica = (
            "./sonidos/amusement_park_stage_bpm150.mp3"
            if nivel_actual == 1
            else "./sonidos/nutrabitos/musica_fondo_loop.wav"
        )
        audio.cambiar_musica(ruta_musica)
        musica_arena_cargada = True

    if not jugador_creado:
        jugador2(personaje_arena)
        jugador_creado = True

    if pausado:
        accion = dibujar_menu_pausa_nueva(Ayudas.EVENTOS)
        if accion == "reanudar":
            pausado = False
        return

    salud_antes_frame = salud
    teclas = pygame.key.get_pressed()
    movimiento_x = 0.0
    movimiento_y = 0.0
    derecha = teclas[pygame.K_RIGHT] or (Ayudas.controles == "WASD" and teclas[pygame.K_d])
    izquierda = teclas[pygame.K_LEFT] or (Ayudas.controles == "WASD" and teclas[pygame.K_a])
    arriba = teclas[pygame.K_UP] or (Ayudas.controles == "WASD" and teclas[pygame.K_w])
    abajo = teclas[pygame.K_DOWN] or (Ayudas.controles == "WASD" and teclas[pygame.K_s])

    if derecha:
        movimiento_x = 1
        direccion_idle = 0
        cargar_animacion = 0
    elif izquierda:
        movimiento_x = -1
        direccion_idle = 1
        cargar_animacion = 1
    else:
        cargar_animacion = None

    if arriba:
        movimiento_y = -1
        cargar_animacion = 3
    elif abajo:
        movimiento_y = 1
        cargar_animacion = 2

    direccion = pygame.math.Vector2(movimiento_x, movimiento_y)
    if direccion.length() > 0:
        direccion = direccion.normalize()
        direccion_disparo = direccion.copy()

    factor_habilidad = multiplicador_velocidad()
    objetivo_x = direccion.x * velocidad * factor_habilidad
    objetivo_y = direccion.y * velocidad * factor_habilidad
    factor_aceleracion = 0.45 if direccion.length() > 0 else 0.18
    velocidad_actual_x += (objetivo_x - velocidad_actual_x) * factor_aceleracion
    velocidad_actual_y += (objetivo_y - velocidad_actual_y) * factor_aceleracion

    rect_anterior = personaje_arena.sprite.rect.copy()
    personaje_arena.sprite.rect.x += round(velocidad_actual_x)
    personaje_arena.sprite.rect.y += round(velocidad_actual_y)

    for obstaculo in obstaculos:
        if personaje_arena.sprite.rect.colliderect(obstaculo):
            personaje_arena.sprite.rect = rect_anterior
            tiempo_actual = pygame.time.get_ticks()
            if tiempo_actual - ultimo_golpe_obstaculo >= 800:
                if not tiene_escudo():
                    salud = max(0, salud - DANO_OBSTACULO)
                mostrar_dialogo_personaje(
                    "¡Cuidado! Rodea los obstáculos para seguir avanzando.",
                    "NUTRABITOS",
                    2600,
                )
                audio.reproducir_sfx("chatarra")
                ultimo_golpe_obstaculo = tiempo_actual
            break
    personaje_arena.sprite.rect.clamp_ip(obtener_limites_calle(nivel_actual))

    tiempo_actual = pygame.time.get_ticks()
    moviendo = movimiento_x != 0 or movimiento_y != 0
    if personaje_arena.movimientos:
        indice_animacion = cargar_animacion if moviendo else 5 if direccion_idle else 4
        animacion = personaje_arena.movimientos[indice_animacion]
        if animacion and tiempo_actual - ultimo_cambio_animacion >= 100:
            ultimo_cambio_animacion = tiempo_actual
            indice_animacion_movimiento = (indice_animacion_movimiento + 1) % len(animacion)
            personaje_arena.sprite.image = pygame.transform.scale(
                animacion[indice_animacion_movimiento],
                tamano_sprite(animacion[indice_animacion_movimiento])
            )
            personaje_arena.sprite.rect = personaje_arena.sprite.image.get_rect(
                center=personaje_arena.sprite.rect.center
            )

    for item in items:
        if personaje_arena.sprite.rect.colliderect(item["rect"]):
            salud_antes_item = salud
            registrar_manzana_recogida(item["sprite"])
            registrar_consumo(item["tipo"])
            es_saludable = item["tipo"] in ("SALUDABLE", "AGUA")
            multiplicador = multiplicador_puntaje() if es_saludable else 1
            if es_saludable:
                Ayudas.comidas_saludables += 1
                if item["tipo"] == "SALUDABLE":
                    municion_saludable = min(10, municion_saludable + 1)
                mostrar_dialogo_personaje(
                    "¡Muy bien! La fruta da energía y un proyectil para vencer al jefe.",
                    Ayudas.usuario.upper() or "JUGADOR",
                    2400,
                )
                if nivel_actual == 2:
                    nivel2_saludables += 1
                if item["tipo"] == "AGUA":
                    recoger_agua()
            else:
                Ayudas.comidas_chatarra += 1
                mostrar_dialogo_personaje(
                    "¡Cuidado! La comida chatarra afecta nuestra salud.",
                    "NUTRABITOS",
                    2600,
                )
            calcular_impacto(item["tipo"], multiplicador)
            if item["tipo"] == "CHATARRA" and tiene_escudo():
                salud = salud_antes_item
            mostrar_recompensa(
                item["rect"].center,
                f"+{20 * multiplicador}" if es_saludable else "-15",
                (100, 255, 125) if es_saludable else (255, 95, 95),
            )
            personaje_arena.size = VECTOR(tamano, tamano)
            personaje_arena.sprite.image = pygame.transform.scale(
                personaje_arena.sprite.image,
                tamano_sprite(personaje_arena.sprite.image)
            )
            personaje_arena.sprite.rect = personaje_arena.sprite.image.get_rect(
                center=personaje_arena.sprite.rect.center
            )
            item["rect"].x = ANCHO

    dibujar_items_nueva(items)
    impactos_semaforo = 0
    if nivel_actual == 1:
        impactos_semaforo = actualizar_semaforos(personaje_arena.sprite.rect, obstaculos)
    for _ in range(impactos_semaforo):
        registrar_consumo("CHATARRA")
        if not tiene_escudo():
            calcular_impacto("CHATARRA")
            mostrar_recompensa(
                personaje_arena.sprite.rect.center,
                "-25",
                (255, 95, 95),
            )

    actualizar_proyectiles()

    jefe_derrotado_antes = jefe_derrotado()
    impactos_jefe = actualizar_jefe(personaje_arena.sprite.rect, nivel2_saludables) if nivel_actual == 2 else 0
    if not jefe_derrotado_antes and jefe_derrotado():
        mostrar_recompensa(
            personaje_arena.sprite.rect.center,
            "¡JEFE DERROTADO!",
            (150, 255, 150),
        )
        mostrar_dialogo_personaje(
            "¡El monstruo cayó! La jaula se abrió; corre a rescatar a la princesa.",
            "NUTRABITOS",
            5000,
            forzar=True,
        )
    for _ in range(impactos_jefe):
        ahora_golpe = pygame.time.get_ticks()
        if tiene_escudo():
            mostrar_recompensa(personaje_arena.sprite.rect.center, "¡ESCUDO!", (130, 210, 255))
        elif ahora_golpe >= invulnerable_hasta:
            dano = dano_ataque_jefe()
            salud = max(0, salud - dano)
            invulnerable_hasta = ahora_golpe + 1200
            audio.reproducir_sfx("chatarra")
            mostrar_recompensa(personaje_arena.sprite.rect.center, f"-{dano}", (255, 95, 95))
            if salud <= 40:
                avisar("¡Poca salud! Busca agua para tener escudo o come una fruta.")

    # si se acaban las manzanas peleando contra el jefe, aparecen frutas nuevas
    if (nivel_actual == 2 and jefe_activado and not jefe_derrotado()
            and municion_saludable == 0 and not proyectiles_saludables):
        hay_frutas = any(i["tipo"] == "SALUDABLE" and i["rect"].x < ANCHO for i in items)
        ahora_frutas = pygame.time.get_ticks()
        if hay_frutas:
            reponer_frutas_en = 0
        elif reponer_frutas_en == 0:
            reponer_frutas_en = ahora_frutas + 1500
        elif ahora_frutas >= reponer_frutas_en:
            reponer_frutas_en = 0
            items.extend(generar_recompensas_jefe())
            mostrar_dialogo_personaje(
                "¡Aparecieron frutas nuevas! Recógelas para tener más manzanas.",
                "NUTRABITOS", 3500, forzar=True,
            )
    dibujar_victoria_jefe()

    if salud < salud_antes_frame:
        notificar_dano()

    segundos_habilidad = actualizar_y_dibujar_habilidad(
        personaje_arena.sprite.rect,
        obstaculos,
        items
    )

    pygame.draw.rect(ventana, (240, 190, 55), meta_rect, border_radius=10)
    fuente_meta = pygame.font.SysFont(arial, 20)
    etiqueta_meta = "RESCATE" if nivel_actual == 2 and jefe_derrotado() else "META"
    texto_meta = fuente_meta.render(etiqueta_meta, True, negro)
    ventana.blit(texto_meta, (
        meta_rect.centerx - texto_meta.get_width() // 2,
        meta_rect.centery - texto_meta.get_height() // 2
    ))
    if nivel_actual == 2:      # la princesa se dibuja encima de la META para que se vea completa
        dibujar_princesa_en_mercado(jefe_derrotado(), jefe_activado)

    if salud <= 0 and not registrado:
        registrado = True
        registrar_partida(
            Ayudas.usuario,
            nivel_actual,
            puntaje,
            "DERROTA",
            salud,
            Ayudas.comidas_saludables,
            Ayudas.comidas_chatarra,
        )
        audio.detener_musica()
        Ayudas.actual = "derrota_nueva"

    if personaje_arena.sprite.rect.colliderect(meta_rect):
        if nivel_actual == 1 and puntaje >= 60:
            nivel_actual = 2
            items = generar_items(nivel_actual)
            obstaculos = generar_obstaculos(nivel_actual)
            meta_rect = obtener_meta_mapa(nivel_actual)
            nivel2_saludables = 0
            jefe_activado = False
            reiniciar_jefe()
            musica_arena_cargada = False
            personaje_arena.sprite.rect.x = 60
            mostrar_dialogo_personaje(
                "La princesa Nutri está cautiva en el mercado. ¡Vamos por ella!",
                "NUTRABITOS",
                4800,
                forzar=True,
            )
            import pantalla_carga_nueva
            pantalla_carga_nueva.iniciar_carga("arena_nueva", "MERCADO SALUDABLE")
        elif nivel_actual == 2 and not jefe_activado and puntaje < PUNTOS_PARA_JEFE:
            avisar(f"Aún no puedes pasar: te faltan {PUNTOS_PARA_JEFE - puntaje} puntos. "
                   "¡Come frutas y verduras para juntar 60!")
        elif nivel_actual == 2 and jefe_activado and not jefe_derrotado():
            avisar("La jaula sigue cerrada: primero derrota al Mega-Combo con tus manzanas (F o clic).")
        elif nivel_actual == 2 and (puntaje >= PUNTOS_PARA_JEFE or jefe_activado):
            if not jefe_activado:
                activar_jefe()
                jefe_activado = True
                nivel2_saludables = 0
                items.extend(generar_recompensas_jefe())
                municion_saludable = max(municion_saludable, 3)    # regalo para empezar la pelea
                mostrar_dialogo_personaje(
                    "¡Ese monstruo tiene a la princesa! Te regalo manzanas: presiona F y apuntan solas al jefe. Esquiva lo que lanza.",
                    "NUTRABITOS",
                    5000,
                    forzar=True,
                )
            elif jefe_derrotado() and not registrado:
                registrado = True
                registrar_partida(
                    Ayudas.usuario,
                    nivel_actual,
                    puntaje,
                    "VICTORIA",
                    salud,
                    Ayudas.comidas_saludables,
                    Ayudas.comidas_chatarra,
                )
                audio.detener_musica()
                Ayudas.actual = "victoria_nueva"

    sombra = pygame.Surface((personaje_arena.sprite.rect.width, 18), pygame.SRCALPHA)
    pygame.draw.ellipse(sombra, (20, 30, 30, 105), sombra.get_rect())
    ventana.blit(
        sombra,
        (personaje_arena.sprite.rect.centerx - sombra.get_width() // 2,
         personaje_arena.sprite.rect.bottom - 8)
    )
    # después de un golpe el jugador parpadea (no recibe daño mientras tanto)
    if pygame.time.get_ticks() >= invulnerable_hasta or (pygame.time.get_ticks() // 100) % 2:
        ventana.blit(personaje_arena.sprite.image, personaje_arena.sprite.rect)
    dibujar_objetivo()
    dibujar_dialogo_personaje()
    boton_pausa_rect = dibujar_hud_nueva(
        Ayudas.usuario,
        nivel_actual,
        puntaje,
        salud,
        segundos_habilidad,
        municion_saludable,
    )
    dibujar_efectos_combos(personaje_arena.sprite.rect)
    dibujar_efectos(aplicar_temblor=True)

    for evento in Ayudas.EVENTOS:
        if evento.type == pygame.MOUSEBUTTONDOWN and boton_pausa_rect.collidepoint(evento.pos):
            pausado = True
        elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_f:
            if jefe_activado and not jefe_derrotado():
                # con F la manzana apunta sola al jefe
                objetivo = pygame.math.Vector2(jefe_rect().center)
                origen = pygame.math.Vector2(personaje_arena.sprite.rect.center)
                disparar_comida(objetivo - origen)
            elif municion_saludable and nivel_actual == 2:
                avisar("Guarda tus manzanas: el jefe aparece al llegar a la META con 60 puntos.")
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if jefe_activado and not jefe_derrotado():
                objetivo = pygame.math.Vector2(pygame.mouse.get_pos())
                origen = pygame.math.Vector2(personaje_arena.sprite.rect.center)
                disparar_comida(objetivo - origen)
