"""Manual del jugador: historia, controles, personajes, obstáculos y cómo ganar o perder."""
import pygame

import sprites
import ui
from config import ANCHO, FPS, VERDE, VERDE_OSCURO, NEGRO, GRIS, ROJO, AZUL


def _lista(ventana, items, x, y, alto=62):
    """Dibuja una lista de (imagen, título, descripción)."""
    for img, titulo, desc in items:
        if img is not None:
            ventana.blit(pygame.transform.scale(img, (44, 44)), (x, y))
        ui.texto(ventana, titulo, 20, VERDE_OSCURO, (x + 60, y - 2), centro=False, negrita=True)
        ui.texto(ventana, desc, 17, NEGRO, (x + 60, y + 22), centro=False)
        y += alto


def pagina_historia(v):
    v.blit(sprites.dona_fruta(150), (130, 200))
    ui.texto_parrafo(v,
        "Bitópolis era una ciudad llena de energía, hasta que llegó el Rey Chatarra con su ejército "
        "de hamburguesas, pizzas, gaseosas y papas fritas. Desde entonces los estudiantes andan "
        "cansados y sin concentración.\n\n"
        "Tú eres Mateo. Con la ayuda de Doña Fruta debes cruzar la ciudad hasta tu colegio sin perder "
        "la energía (Nivel 1). Luego entrarás al Mercado Saludable, donde el Mega-Combo, el monstruo del "
        "Rey Chatarra, tiene atrapada a la Princesa Nutri: lánzale frutas, derrótalo y rescátala (Nivel 2).\n\n"
        "Recuerda: lo que comes afecta tu energía.",
        20, NEGRO, pygame.Rect(320, 170, 500, 360))


def pagina_controles(v):
    filas = [("Flechas  o  W A S D", "Mover a Mateo"), ("F  o  clic", "Lanzar fruta al jefe (Nivel 2)"),
             ("ESC  o  P", "Pausar el juego"), ("Enter", "Seleccionar en los menús"),
             ("M", "Silenciar / activar sonido")]
    for i, (tecla, accion) in enumerate(filas):
        y = 195 + i * 60
        r = pygame.Rect(200, y - 24, 260, 48)
        pygame.draw.rect(v, (255, 255, 255), r, border_radius=10)
        pygame.draw.rect(v, VERDE, r, 3, border_radius=10)
        ui.texto(v, tecla, 22, VERDE_OSCURO, r.center, negrita=True)
        ui.texto(v, accion, 22, NEGRO, (500, y - 16), centro=False)
    ui.texto(v, "Los controles (Flechas o WASD) se eligen en Opciones.", 18, GRIS, (ANCHO // 2, 490))


def pagina_aliados(v):
    _lista(v, [
        (sprites.obtener("Manzanita"), "Manzanita", "+10 de salud, +10 puntos"),
        (sprites.obtener("Brócoli"), "Brócoli", "+15 de salud, +15 puntos"),
        (sprites.obtener("Banano"), "Banano", "+10 de salud y corres 20 % más rápido por 5 segundos"),
        (sprites.obtener("Gota de Agua"), "Gota de Agua", "+5 de salud y te quita los efectos de la chatarra"),
        (sprites.imagen("proyectiles/apple.png", alto=44), "Nivel 2: ¡las frutas son tu munición!",
         "Cada fruta sana da +20 puntos y 1 manzana para lanzarle al jefe (máx. 10)"),
    ], 150, 170)


def pagina_enemigos(v):
    _lista(v, [
        (sprites.obtener("Hamburguesón"), "Hamburguesón", "Te persigue si te ve cerca. -20 de salud y te hace más grande"),
        (sprites.obtener("Pizza Loca"), "Pizza Loca", "Rebota por todo el mapa. -15 de salud"),
        (sprites.obtener("Gaseosín"), "Gaseosín", "Patrulla de lado a lado. -10 de salud y te vuelve lento 3 s"),
        (sprites.obtener("Papas Fritas"), "Papas Fritas", "Se esconden y aparecen de sorpresa. -10 de salud"),
        (sprites.imagen("jefe/reposo.png", alto=44), "Mega-Combo (jefe del Nivel 2)",
         "Encerró a la princesa. Lanza donas y gaseosas (-8). Se vence con 5 manzanas"),
    ], 150, 170)


def pagina_obstaculos(v):
    _lista(v, [
        (None, "Semáforo (Nivel 1)", "Cruza por la cebra solo en verde. En rojo: -15 y vuelves al andén"),
        (sprites.obtener("carro", 1, (229, 57, 53)), "Carros (Nivel 1)", "Choque: -20 de salud"),
        (sprites.obtener("charco", 32, 32), "Charco de aceite (Nivel 1)", "Te resbalas 1 segundo sin control"),
        (sprites.obtener("carrito"), "Góndolas del mercado (Nivel 2)", "Choque: -5 de salud. Rodéalas para avanzar"),
    ], 150, 160, alto=58)
    # dibujito del semáforo junto a su texto
    pygame.draw.rect(v, (33, 33, 33), (162, 160, 20, 44), border_radius=5)
    pygame.draw.circle(v, ROJO, (172, 172), 6)
    pygame.draw.circle(v, (67, 160, 71), (172, 192), 6)


def pagina_ganar(v):
    ui.panel(v, pygame.Rect(110, 160, 360, 340), (232, 245, 233))
    ui.panel(v, pygame.Rect(490, 160, 360, 340), (255, 235, 238))
    ui.texto(v, "Cómo GANAR", 26, VERDE_OSCURO, (290, 190), negrita=True)
    ui.texto(v, "Cómo PERDER", 26, ROJO, (670, 190), negrita=True)
    ui.texto_parrafo(v,
        "Nivel 1: recoge 7 alimentos sanos y llega a la puerta del colegio antes de que se acabe el tiempo.\n\n"
        "Nivel 2: junta 60 puntos con frutas y llega a la META: aparece el Mega-Combo. "
        "Lánzale 5 frutas (F o clic) y vuelve a la META para rescatar a la Princesa Nutri.", 18, NEGRO, pygame.Rect(130, 225, 320, 270))
    ui.texto_parrafo(v,
        "• Tu salud llega a 0.\n\n• Nivel 1: se acaba el tiempo.\n\n"
        "• Nivel 2: la chatarra, las góndolas y los ataques del jefe te quitan salud.\n\n"
        "Empiezas con 100 de salud: mírala en la barra de arriba.", 18, NEGRO, pygame.Rect(510, 225, 320, 270))


PAGINAS = [
    ("La historia", pagina_historia),
    ("Controles", pagina_controles),
    ("Aliados: comida saludable", pagina_aliados),
    ("Enemigos: comida chatarra", pagina_enemigos),
    ("Obstáculos", pagina_obstaculos),
    ("¿Cómo se gana y cómo se pierde?", pagina_ganar),
]


def ejecutar(ventana, reloj, sesion):
    pagina = 0
    b_ant = ui.Boton("< Anterior", (200, 580), ancho=200, color=AZUL)
    b_volver = ui.Boton("Volver al menú", (ANCHO // 2, 580), ancho=220, color=GRIS)
    b_sig = ui.Boton("Siguiente >", (ANCHO - 200, 580), ancho=200, color=AZUL)

    while True:
        for evento in ui.eventos():
            if ui.evento_salir(evento):
                return "SALIR"
            ui.tecla_silencio(evento)
            if b_volver.clic(evento) or (evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE):
                return "MENU"
            if b_ant.clic(evento) or (evento.type == pygame.KEYDOWN and evento.key in (pygame.K_LEFT, pygame.K_a)):
                pagina = max(0, pagina - 1)
            ultima = pagina == len(PAGINAS) - 1
            if b_sig.clic(evento) or (evento.type == pygame.KEYDOWN and evento.key in (pygame.K_RIGHT, pygame.K_d, pygame.K_RETURN)):
                if ultima:
                    ui.obtener_audio().efecto("boton")
                    return "NIVELES"           # en la última página: ¡a jugar!
                pagina += 1

        titulo, dibujar = PAGINAS[pagina]
        ui.fondo(ventana, "Manual del jugador")
        ui.panel(ventana, pygame.Rect(90, 110, ANCHO - 180, 430))
        ui.texto(ventana, titulo, 28, VERDE, (ANCHO // 2, 140), negrita=True)
        dibujar(ventana)
        ui.texto(ventana, f"Página {pagina + 1} de {len(PAGINAS)}", 16, GRIS, (ANCHO // 2, 525))
        b_ant.activo = pagina > 0
        if pagina == len(PAGINAS) - 1:
            b_sig.texto, b_sig.color = "¡A jugar! >", VERDE
        else:
            b_sig.texto, b_sig.color = "Siguiente >", AZUL
        for b in (b_ant, b_volver, b_sig):
            b.dibujar(ventana)
        pygame.display.flip()
        reloj.tick(FPS)
