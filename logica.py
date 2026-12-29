"""Reglas del juego: efectos de los alimentos, victoria, derrota y diagnóstico."""
from config import SALUD_MAX, SANOS_NIVEL_1, MUNICION_MAX


def dar_municion(jugador, alimento):
    """En el Nivel 2 cada alimento sano (menos el agua) es una fruta para lanzarle al jefe."""
    if alimento.nombre != "Gota de Agua":
        jugador.municion = min(MUNICION_MAX, jugador.municion + 1)


def aplicar_alimento(jugador, alimento, muros=()):
    """Aplica el efecto de un alimento sano o de un enemigo de comida chatarra."""
    if alimento.saludable:
        jugador.salud = min(SALUD_MAX, jugador.salud + alimento.salud)
        jugador.puntaje += alimento.puntos
        jugador.sanos_recolectados += 1
        if alimento.grupo in jugador.plato:
            jugador.plato[alimento.grupo] = True
        if alimento.nombre == "Banano":
            jugador.acelerar(5)
        elif alimento.nombre == "Gota de Agua":
            jugador.quitar_efectos(muros)
        return True
    if not jugador.golpear(alimento.dano):
        return False                       # estaba parpadeando: no recibe daño
    jugador.puntaje = max(0, jugador.puntaje - 5)
    if alimento.nombre == "Hamburguesón":
        jugador.crecer(0.10, muros)
    elif alimento.nombre == "Gaseosín":
        jugador.ralentizar(3)
    return True


def verificar_victoria(jugador, nivel):
    """Devuelve True si el jugador cumplió el objetivo del nivel."""
    if nivel == 1:
        return jugador.sanos_recolectados >= SANOS_NIVEL_1 and jugador.en_meta
    if nivel == 2:
        # la jaula solo se abre cuando el Mega-Combo está derrotado: llegar a ella es rescatar a la princesa
        return jugador_rescato_princesa(jugador)
    return False


def jugador_rescato_princesa(jugador):
    return jugador.en_meta


def verificar_derrota(jugador, tiempo_restante, nivel):
    """Devuelve la causa de la derrota o None si sigue jugando."""
    if jugador.salud <= 0:
        return "Te quedaste sin energía"
    if tiempo_restante <= 0:
        return "Se acabó el tiempo" if nivel == 1 else "Se acabó el tiempo: la princesa sigue atrapada"
    return None


def diagnostico(puntaje):
    if puntaje >= 150:
        return "Hábitos excelentes"
    elif puntaje >= 80:
        return "Buenos hábitos"
    return "Hábitos por mejorar"
