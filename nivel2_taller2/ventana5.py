from ayudas import *
from imagenes import *





class fondo2:
    size = VECTOR(ANCHO,ALTO)
    coord = VECTOR(0,0)
    archivo = pygame.image.load(fondo2).convert_alpha()
    imagen = pygame.transform.scale(archivo,(size.x,size.y))
    posicion = 0 



class titulo1:
    texto = 'Ventana 5'
    size = 50
    color = yellow1
    font = letra3
    coord = VECTOR(350,150)
    
    
    
def ventana5():
    imagen(fondo2)
    mostrarTextoSistema(titulo1)