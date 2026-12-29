from types import SimpleNamespace

from ayudas import *
from imagenes import *
from progreso import *
from jugador import jugador2,mover2


pygame.mixer.music.load('./sonidos/cave.mp3')
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)
Ayudas.musica_actual = './sonidos/cave.mp3'


personaje = SimpleNamespace(
    archivo="junko",
    imagen="./imagenes/junko/esperando/1.png",
    size=VECTOR(200, 100),
    coord=VECTOR((ANCHO - 200) / 2, (ALTO - 100) / 2),
    velocidad=4,
    indice=0,
    movimientos=[]
)

jugador2(personaje)

class fondo1:
    size = VECTOR(ANCHO,ALTO)
    coord = VECTOR(0,0)
    archivo = pygame.image.load(fondo1).convert_alpha()
    imagen = pygame.transform.scale(archivo,(size.x,size.y))
    posicion = 0

class titulo1:
    texto = 'Programando una ventana en pygame'
    size = 50
    color = yellow1
    font = letra3
    coord = VECTOR(
        (ANCHO - pygame.freetype.SysFont(font, size).get_rect(texto).width) // 2,
        30
    )

class titulo2:
    texto = 'Programando en ventana'
    size = 50
    color = limon
    font = otf_kaushanscrip
    coord = VECTOR(
        (ANCHO - pygame.freetype.SysFont(font, size).get_rect(texto).width) // 2,
        100
    )
    
class titulo3:
    texto = 'Programando en ventana'
    size = 60
    color = dodgerblue2
    font = otf_kaushanscrip
    coord = VECTOR(
        (ANCHO - pygame.freetype.SysFont(font, size).get_rect(texto).width) // 2,
        165
    )
    contador = 0
    velocidad = 3

class titulo4:
    texto = 'Buenas tarde'
    size = 60
    color = slateblue4
    font = otf_kaushanscrip
    coord = VECTOR(
        (ANCHO - pygame.freetype.SysFont(font, size).get_rect(texto).width) // 2,
        230
    )
    contador = 0 
    velocidad = 3 

class parrafo1:
    texto = (
        "Uno de los mayores anhelos después de cursar un programa",
        "académico en una institución universitaria, es culminar este",
        "ciclo con un acto de reconocimiento por parte de la institución",
        "al esfuerzo del estudiante, en el que le hace entrega formal",
        "del diploma que lo acredita como magíster, especialista,",
        "profesional, tecnólogo o técnico ñ:"
    )
    size = 20
    color = slateblue4
    font = nsimsun
    coord = VECTOR(30, ALTO - 280)
    
class parrafo2:
    texto = parrafo1.texto
    size = 20
    color = slateblue4
    font = letra4
    coord = VECTOR(ANCHO // 2 + 20, ALTO - 280)

class Temporizador1:
    inicio = pygame.time.get_ticks()
    duracion = 2000

class barraprogreso1:
    size = VECTOR(600,30)
    coord = VECTOR(MEDIO_ALTO-300,ALTO-100)
    color = azul
    progress = 0
    progress_increment = 0.5
    completed = False







def ventana1():
    imagen(fondo1)
    mostrarTextoSistema(titulo1)
    mostrarTextoSistema(titulo2)
    mostrarTextoLargoSistema(parrafo1)
    mostrarTextoLargoSistema(parrafo2)
    mostrarTextoSistemaMaquinaDeEscribir(titulo3)
    mostrarTextoSistemaMaquinaDeEscribir(titulo4)
    progreso(barraprogreso1)
    mover2(personaje)
    personaje.sprite.rect.clamp_ip(ventana.get_rect())
    personaje.hitbox.center = personaje.sprite.rect.center
    ventana.blit(personaje.sprite.image, personaje.sprite.rect)

    if barraprogreso1.completed:

        Ayudas.actual = "ventana2"
        # TO-DO HERE
        barraprogreso1.completed = False
        barraprogreso1.progress = 0        