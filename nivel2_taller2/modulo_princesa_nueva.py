import pygame

from ayudas import ANCHO, ALTO, ventana


_sprites = {
    nombre: pygame.image.load(f"./imagenes/princesa/{archivo}.png").convert_alpha()
    for nombre, archivo in (
        ("reposo", "reposo"),
        ("hablar", "hablar"),
        ("ayuda", "ayuda"),
        ("celebrar", "celebrar"),
    )
}


def _crear_sprite(nombre, centro, alto):
    imagen = _sprites[nombre]
    ancho = round(alto * imagen.get_width() / imagen.get_height())
    sprite = pygame.transform.scale(imagen, (ancho, alto))
    rect = sprite.get_rect(center=centro)
    return sprite, rect


def dibujar_princesa_en_mercado(libre=False, monstruo_activado=False):
    escala = max(0.75, min(1.5, ANCHO / 800))
    alto = round(82 * escala)
    centro = (round(ANCHO * 0.94), round(ALTO * 0.52))

    if libre:
        nombre_sprite = "celebrar"
    elif monstruo_activado:
        nombre_sprite = "ayuda"
    else:
        nombre_sprite = "hablar" if pygame.time.get_ticks() // 700 % 2 else "reposo"

    sprite, rect = _crear_sprite(nombre_sprite, centro, alto)
    jaula = rect.inflate(round(20 * escala), round(20 * escala))
    if not libre:
        pygame.draw.rect(ventana, (30, 55, 74), jaula, border_radius=8)
    ventana.blit(sprite, rect)
    if not libre:
        pygame.draw.rect(
            ventana, (156, 207, 220), jaula, max(2, round(3 * escala)), border_radius=8
        )
        for x in range(jaula.left + round(10 * escala), jaula.right, max(8, round(15 * escala))):
            pygame.draw.line(
                ventana, (183, 226, 229),
                (x, jaula.top + 3), (x, jaula.bottom - 3),
                max(1, round(2 * escala))
            )
        etiqueta = "¡AYUDA!" if monstruo_activado else "PRINCESA"
        color = (245, 220, 150)
    else:
        for desplazamiento in (-24, 24):
            pygame.draw.circle(
                ventana, (255, 226, 103),
                (centro[0] + round(desplazamiento * escala), centro[1] - round(34 * escala)),
                max(2, round(4 * escala))
            )
        etiqueta = "¡LIBRE!"
        color = (177, 255, 173)

    fuente = pygame.font.SysFont("arial", max(12, round(15 * escala)), bold=True)
    texto = fuente.render(etiqueta, True, color)
    etiqueta_rect = texto.get_rect(center=(centro[0], jaula.top - texto.get_height() // 2 - 7))
    fondo_etiqueta = etiqueta_rect.inflate(round(14 * escala), round(8 * escala))
    pygame.draw.rect(ventana, (30, 55, 74), fondo_etiqueta, border_radius=6)
    pygame.draw.rect(ventana, (156, 207, 220), fondo_etiqueta, 1, border_radius=6)
    ventana.blit(texto, etiqueta_rect)


def dibujar_princesa_rescatada(centro, alto=54):
    sprite, rect = _crear_sprite("celebrar", centro, alto)
    ventana.blit(sprite, rect)
