"""Configuración de cada nivel: mapa de Tiled, tiempo, objetivo, dificultad y mensajes en pantalla."""
import os

import pygame

import mapas
import ui
from config import CARPETA_MAPAS, TIEMPO_NIVEL, DIFICULTADES

INFO_NIVELES = {
    1: {
        "nombre": "Calles de Bitópolis",
        "archivo": "nivel1.tmx",
        "objetivo": "Recoge 7 alimentos sanos y llega a la puerta del colegio.",
        "consejo": "Cruza la calle por la cebra solo cuando el semáforo esté en verde. "
                   "¡Y cuidado con el Hamburguesón, que te persigue!",
    },
    2: {
        "nombre": "Mercado Saludable: rescate de la princesa",
        "archivo": "nivel2.tmx",
        "objetivo": "El Mega-Combo tiene atrapada a la Princesa Nutri. Recoge alimentos sanos "
                    "(cada uno es una fruta para lanzar), derrota al jefe y rescata a la princesa.",
        "consejo": "Lanza frutas con la tecla F (hacia donde caminas) o con clic (apuntas con el mouse). "
                   "El jefe despierta cuando te acercas y te lanza donas y gaseosas: ¡esquívalas!",
    },
}


class Nivel:
    def __init__(self, numero, dificultad):
        info = INFO_NIVELES[numero]
        self.numero = numero
        self.nombre = info["nombre"]
        self.objetivo = info["objetivo"]
        self.consejo = info["consejo"]
        self.mult, extra = DIFICULTADES.get(dificultad, (1.0, 0))
        self.tiempo_limite = TIEMPO_NIVEL[numero] + extra

        self.mapa, datos = mapas.cargar_mapa(os.path.join(CARPETA_MAPAS, info["archivo"]), self.mult)
        self.fondo = mapas.crear_fondo(self.mapa)
        self.muros = datos["muros"]
        self.alimentos = datos["alimentos"]
        self.enemigos = datos["enemigos"]
        self.obstaculos = datos["obstaculos"]
        self.inicio = datos["inicio"]
        self.meta = datos["meta"] or pygame.Rect(0, 0, 0, 0)
        self.semaforos = [o for o in self.obstaculos if o.nombre == "Semaforo"]
        self.carros = [o for o in self.obstaculos if o.nombre == "Carro"]
        self.puerta_abierta = numero != 2          # en el nivel 2 la jaula se abre al vencer al jefe
        self.jefe = next((e for e in self.enemigos if e.nombre == "Mega-Combo"), None)
        self.disparos = []                         # frutas lanzadas por Nutri
        self.t_reponer_frutas = 0.0

        self.flotantes = []                        # textos que suben ("+10", "-20")
        self._aviso = None                         # mensaje grande temporal
        self._sonidos = []

    # ------------------------------------------------------------------ utilidades para obstáculos
    def muros_actuales(self):
        if self.puerta_abierta:
            return self.muros
        return self.muros + [self.meta]

    def flotar(self, texto, color, pos):
        self.flotantes.append([texto, color, float(pos[0]), float(pos[1]), 1.0])

    def aviso(self, texto, color=(27, 94, 32), segundos=2.2):
        self._aviso = [texto, color, segundos]

    def sonido(self, nombre):
        ui.obtener_audio().efecto(nombre)

    # ------------------------------------------------------------------ actualización y dibujo de mensajes
    def actualizar_mensajes(self, dt):
        for f in self.flotantes:
            f[3] -= 40 * dt
            f[4] -= dt
        self.flotantes = [f for f in self.flotantes if f[4] > 0]
        if self._aviso:
            self._aviso[2] -= dt
            if self._aviso[2] <= 0:
                self._aviso = None

    def dibujar_mensajes(self, superficie):
        for texto, color, x, y, vida in self.flotantes:
            img = ui.fuente(18, True).render(texto, True, color)
            img.set_alpha(int(255 * min(1, vida * 2)))
            superficie.blit(img, img.get_rect(center=(x, y - 20)))
        if self._aviso:
            texto, color, _ = self._aviso
            img = ui.fuente(22, True).render(texto, True, (255, 255, 255))
            caja = img.get_rect(center=(superficie.get_width() // 2, 70)).inflate(30, 14)
            pygame.draw.rect(superficie, color, caja, border_radius=10)
            superficie.blit(img, img.get_rect(center=caja.center))


def cargar(numero, dificultad):
    return Nivel(numero, dificultad)
