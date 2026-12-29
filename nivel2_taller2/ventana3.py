from ayudas import *
from imagenes import *




class fondo3:
    size = VECTOR(ANCHO,ALTO)
    coord = VECTOR(0,0)
    archivo = pygame.image.load(fondo3).convert_alpha()
    imagen = pygame.transform.scale(archivo,(size.x,size.y))
    posicion = 0
class fondo2:
    size = VECTOR(500,200)
    coord = VECTOR(0,0)
    archivo = pygame.image.load(fondo2).convert_alpha()
    imagen = pygame.transform.scale(archivo,(size.x,size.y))
    posicion = 0

class titulo1:
    texto = 'Ventana 3'
    size = 50
    color = yellow1
    font = letra3
    coord = VECTOR(350,150)
class parrafo2:
    texto = {"Uno de los mayores anhelos después de cursar un programa académico en una institución",
             "universitaria, es culminar este ciclo con un acto de reconocimiento por parte de la institución al",
             "esfuerzo del estudiante, en el que le hace entrega formal del diploma que lo acredita como",
             "magíster, especialista, profesional, tecnólogo o técnico ñ:"}
    size = 20
    color = slateblue4
    font = letra4
    coord = VECTOR(450,300)
    contador = 0
    velocidad = 3
    

class Temporizador2:
    inicio = None
    duracion = 5







def ventana3():    
    if Ayudas.musica_actual != './sonidos/amusement_park_stage_bpm150.mp3':
        pygame.mixer.music.load('./sonidos/amusement_park_stage_bpm150.mp3')
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)
        Ayudas.musica_actual = './sonidos/amusement_park_stage_bpm150.mp3'

    imagen(fondo3)
    imagen(fondo2)
    mostrarTextoSistema(titulo1)
    
    
    tiempo_actual = pygame.time.get_ticks()
    
    mostrarTextoLargoSistema(parrafo2)

    if Temporizador2.inicio is None:
        Temporizador2.inicio = tiempo_actual
    elif tiempo_actual - Temporizador2.inicio >= Temporizador2.duracion * 1000:
        Ayudas.actual = "ventana4"
    