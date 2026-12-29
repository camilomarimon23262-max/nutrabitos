import os

import pygame

from ayudas import Ayudas


CARPETA_AUDIO = os.path.join(".", "sonidos", "nutrabitos")
ARCHIVOS_SFX = {
    "click": "click_boton.wav",
    "tecla": "tecla_maquina.wav",
    "saludable": "comer_saludable.wav",
    "chatarra": "dano_chatarra.wav",
    "powerup": "powerup_agua.wav",
    "semaforo": "alerta_semaforo.wav",
    "victoria": "victoria.wav",
    "derrota": "derrota.wav",
}


class GestorAudio:
    def __init__(self):
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        self.sonidos = {}
        self.volumen_sfx = 0.75
        self.ruta_musica = None
        self.musica_iniciada = False
        self.musica_pausada = False
        self.eventos_unicos = set()

        for clave, nombre_archivo in ARCHIVOS_SFX.items():
            ruta = os.path.join(CARPETA_AUDIO, nombre_archivo)
            if not os.path.isfile(ruta):
                raise FileNotFoundError(f"No se encontró el efecto de sonido: {ruta}")
            sonido = pygame.mixer.Sound(ruta)
            sonido.set_volume(self.volumen_sfx)
            self.sonidos[clave] = sonido

    def reproducir_sfx(self, nombre):
        if nombre not in self.sonidos:
            raise KeyError(f"No existe el efecto de sonido '{nombre}'.")
        if not Ayudas.sfx_activo:
            return None
        return self.sonidos[nombre].play()

    def reproducir_una_vez(self, nombre, identificador):
        if identificador in self.eventos_unicos:
            return
        self.eventos_unicos.add(identificador)
        self.detener_musica()
        self.reproducir_sfx(nombre)

    def reiniciar_eventos_unicos(self):
        self.eventos_unicos.clear()

    def cambiar_musica(self, ruta):
        if not os.path.isfile(ruta):
            raise FileNotFoundError(f"No se encontró la música: {ruta}")
        pygame.mixer.music.load(ruta)
        self.ruta_musica = ruta
        self.musica_iniciada = False
        self.musica_pausada = False
        Ayudas.musica_actual = ruta
        self.aplicar_musica()

    def aplicar_musica(self):
        pygame.mixer.music.set_volume(Ayudas.volumen_musica)
        if not Ayudas.musica_activa:
            if self.musica_iniciada and not self.musica_pausada:
                pygame.mixer.music.pause()
                self.musica_pausada = True
            return

        if self.musica_pausada:
            pygame.mixer.music.unpause()
            self.musica_pausada = False
        elif self.ruta_musica and not self.musica_iniciada:
            pygame.mixer.music.play(-1)
            self.musica_iniciada = True

    def detener_musica(self):
        pygame.mixer.music.stop()
        self.ruta_musica = None
        self.musica_iniciada = False
        self.musica_pausada = False
        Ayudas.musica_actual = None


audio = GestorAudio()
