import pygame

from ayudas import ANCHO, ALTO, Ayudas, ventana, arial, blanco


_dialogo_actual = None


def reiniciar_dialogos():
    global _dialogo_actual
    _dialogo_actual = None


def mostrar_dialogo_personaje(texto, hablante="MATEO", duracion=3000, forzar=False):
    global _dialogo_actual
    ahora = pygame.time.get_ticks()
    if _dialogo_actual and ahora < _dialogo_actual["hasta"] and not forzar:
        return False
    _dialogo_actual = {
        "texto": texto,
        "hablante": hablante,
        "hasta": ahora + duracion,
    }
    return True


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


def dibujar_dialogo_personaje():
    global _dialogo_actual
    if _dialogo_actual is None:
        return
    ahora = pygame.time.get_ticks()
    if ahora >= _dialogo_actual["hasta"]:
        _dialogo_actual = None
        return

    escala = max(0.75, min(1.5, ANCHO / 800))
    fuente_nombre = pygame.font.SysFont(arial, round(13 * escala), bold=True)
    fuente_texto = pygame.font.SysFont(arial, round(16 * escala))
    ancho_panel = min(round(260 * escala), round(ANCHO * 0.30), ANCHO - 32)
    lineas = _envolver_texto(_dialogo_actual["texto"], fuente_texto, ancho_panel - 28)
    alto_linea = fuente_texto.get_linesize()
    alto_panel = 18 + fuente_nombre.get_linesize() + len(lineas) * alto_linea + 12
    panel = pygame.Rect(
        16,
        max(12, ALTO - alto_panel - 18),
        ancho_panel,
        alto_panel,
    )
    color_hablante = (120, 226, 159) if _dialogo_actual["hablante"] == "NUTRABITOS" else (255, 217, 132)
    restante = _dialogo_actual["hasta"] - ahora
    alpha = min(228, round(228 * min(1, restante / 350)))
    panel_surface = pygame.Surface(panel.size, pygame.SRCALPHA)
    pygame.draw.rect(panel_surface, (12, 35, 44, alpha), panel_surface.get_rect(), border_radius=10)
    pygame.draw.rect(
        panel_surface, (206, 232, 220, alpha),
        panel_surface.get_rect(), max(1, round(2 * escala)), border_radius=10
    )
    ventana.blit(panel_surface, panel)

    ventana.blit(
        fuente_nombre.render(_dialogo_actual["hablante"], True, color_hablante),
        (panel.left + 12, panel.top + 7)
    )
    texto_y = panel.top + 7 + fuente_nombre.get_linesize()
    for linea in lineas:
        ventana.blit(fuente_texto.render(linea, True, blanco), (panel.left + 12, texto_y))
        texto_y += alto_linea
