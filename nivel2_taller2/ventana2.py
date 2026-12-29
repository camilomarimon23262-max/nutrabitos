from types import SimpleNamespace

from ayudas import *
from imagenes import *
from boton import (
    boton as dibujar_boton,
    botonImagen as dibujar_boton_imagen,
    click as boton_presionado,
)

boton_ventana3 = SimpleNamespace(
    click=False,
    texto="Ir a ventana 3",
    font=nsimsun,
    fontSize=24,
    colorInactivo=mediumseagreen,
    colorActivo=springgreen3,
    colorTexto=blanco,
    coord=VECTOR((ANCHO - 220) // 2, ALTO - 90),
    size=VECTOR(220, 60),
    borde=True,
    tipo="system"
)

boton_ventana3_imagen = SimpleNamespace(
    click=False,
    coord=VECTOR((ANCHO - 100) // 2, ALTO - 160),
    size=VECTOR(100, 60),
    imagen=pygame.image.load('./imagenes/botones/next.png').convert_alpha()
)




class fondo2:
    size = VECTOR(ANCHO,ALTO)
    coord = VECTOR(0,0)
    archivo = pygame.image.load(fondo2).convert_alpha()
    imagen = pygame.transform.scale(archivo,(size.x,size.y))
    posicion = 0
class fondo1:
    size = VECTOR(300,200)
    coord = VECTOR(50,100)
    archivo = pygame.image.load(fondo1).convert_alpha()
    imagen = pygame.transform.scale(archivo,(size.x,size.y))
    posicion = 0

class titulo1:
    texto = 'Mi proyecto en python'
    size = 50
    color = yellow1
    font = nsimsun
    coord = VECTOR(450,250)
    contador = 0
    velocidad = 3

class titulo3:
    texto = 'Programando en ventana'
    size = 60
    color = dodgerblue2
    font = otf_kaushanscrip
    coord = VECTOR(200,400)
    contador = 0
    velocidad = 3

    
class titulo2:
    texto = 'Nutrabitos'
    size = 50
    color = yellow1
    font = nsimsun
    coord = VECTOR(550,300)
class parrafo1:
    texto = {"Uno de los mayores anhelos después de cursar un programa académico en una institución",
             "universitaria, es culminar este ciclo con un acto de reconocimiento por parte de la institución al",
             "esfuerzo del estudiante, en el que le hace entrega formal del diploma que lo acredita como",
             "magíster, especialista, profesional, tecnólogo o técnico ñ:"}
    size = 40
    color = slateblue4
    font = nsimsun
    coord = VECTOR(200,300)
    

def ventana2():
    if Ayudas.musica_actual != './sonidos/daydream.mp3':
        pygame.mixer.music.load('./sonidos/daydream.mp3')
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)
        Ayudas.musica_actual = './sonidos/daydream.mp3'

    imagen(fondo2)
    imagen(fondo1)
    mostrarTextoSistema(titulo1)
    mostrarTextoSistemaMaquinaDeEscribir(titulo3)
   # mostrarTextoSistema(titulo2)
    mostrarTextoLargoSistema(parrafo1)
    dibujar_boton(boton_ventana3)
    dibujar_boton_imagen(boton_ventana3_imagen)

    if boton_presionado(boton_ventana3) or boton_presionado(boton_ventana3_imagen):
        Ayudas.actual = "ventana3"