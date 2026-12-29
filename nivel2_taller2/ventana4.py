from ayudas import *
from imagenes import *
from entradadetexto import*
from types import SimpleNamespace
from boton import (
    boton as dibujar_boton,
    click as boton_presionado,
)

boton_ventana5 = SimpleNamespace(
    click=False,
    texto="Continuar",
    font=arial,
    fontSize=20,
    colorInactivo=mediumseagreen,
    colorActivo=springgreen3,
    colorTexto=blanco,
    coord=VECTOR((ANCHO - 180) // 2, 0),
    size=VECTOR(180,52),
    borde=True,
    tipo="system"
)

ancho_panel = min(560, ANCHO - 40)
alto_panel = min(440, ALTO - 40)
panel_x = (ANCHO - ancho_panel) // 2
panel_y = (ALTO - alto_panel) // 2
campo_x = panel_x + 40
campo_ancho = ancho_panel - 80


class fondo1:
    size = VECTOR(ANCHO,ALTO)
    coord = VECTOR(0,0)
    archivo = pygame.image.load(fondo1).convert_alpha()
    imagen = pygame.transform.scale(archivo,(size.x,size.y))
    posicion = 0 

class ingresotexto:
    texto = 'Usuario'
    size = 22
    color = blanco
    font = arial
    coord = VECTOR(campo_x, panel_y + 105)


class ingresocontrasena:
    texto = 'Contraseña'
    size = 22
    color = blanco
    font = arial
    coord = VECTOR(campo_x, panel_y + 205)


class mensajelogin:
    texto = ''
    size = 20
    color = tan1
    font = arial
    coord = VECTOR(panel_x + 30, panel_y + 380)


class titulologin:
    texto = 'Iniciar sesión'
    size = 42
    color = blanco
    font = arial
    ancho = pygame.font.SysFont(font, size).size(texto)[0]
    coord = VECTOR(MEDIO_ANCHO - ancho // 2, panel_y + 35)


    
class entradatextousuario:
    entrada = None
    click = False
    texto = ''
    cursor = True
    font = arial
    fontSize = 20
    colorInactivo = blanco
    colorActivo = yellow1
    colorTexto = negro
    eventoCursor = pygame.USEREVENT + 1
    pygame.time.set_timer(eventoCursor,500)
    coord = VECTOR(campo_x, panel_y + 135)
    size = VECTOR(campo_ancho, 48)
    password = False


class entradatextocontrasena:
    entrada = None
    click = False
    texto = ''
    cursor = True
    font = arial
    fontSize = 20
    colorInactivo = blanco
    colorActivo = yellow1
    colorTexto = negro
    eventoCursor = pygame.USEREVENT + 2
    pygame.time.set_timer(eventoCursor,500)
    coord = VECTOR(campo_x, panel_y + 235)
    size = VECTOR(campo_ancho, 48)
    password = True


def ventana4():
    imagen(fondo1)
    panel = pygame.Surface((ancho_panel, alto_panel), pygame.SRCALPHA)
    pygame.draw.rect(panel, (12, 28, 32, 225), panel.get_rect(), border_radius=18)
    pygame.draw.rect(panel, (210, 230, 220, 180), panel.get_rect(), 2, border_radius=18)
    ventana.blit(panel, (panel_x, panel_y))

    pygame.draw.rect(
        ventana, blanco,
        (entradatextousuario.coord.x, entradatextousuario.coord.y,
         entradatextousuario.size.x, entradatextousuario.size.y),
        border_radius=6
    )
    pygame.draw.rect(
        ventana, blanco,
        (entradatextocontrasena.coord.x, entradatextocontrasena.coord.y,
         entradatextocontrasena.size.x, entradatextocontrasena.size.y),
        border_radius=6
    )

    titulologin.coord.y = panel_y + 35
    boton_ventana5.coord.y = panel_y + 315
    mensajelogin.coord.y = panel_y + 380

    mostrarTextoSistema(titulologin)
    mostrarTextoSistema(ingresotexto)
    mostrarTextoSistema(ingresocontrasena)
    entrada(entradatextousuario)
    entrada(entradatextocontrasena)
    dibujar_boton(boton_ventana5)

    if boton_presionado(boton_ventana5):
        usuario = entradatextousuario.texto.strip()
        contrasena = entradatextocontrasena.texto.strip()

        if len(usuario) <= 3:
            mensajelogin.texto = 'El usuario debe tener más de 3 caracteres'
        elif len(usuario) >= 20:
            mensajelogin.texto = 'El usuario debe tener menos de 20 caracteres'
        elif not contrasena:
            mensajelogin.texto = 'Ingrese usuario y contraseña'
        elif contrasena.lower() != 'camilo':
            mensajelogin.texto = 'Contraseña incorrecta'
        else:
            Ayudas.usuario = usuario
            Ayudas.actual = "ventana5"
            mensajelogin.texto = ''
        boton_ventana5.click = False

    ancho_mensaje = pygame.font.SysFont(mensajelogin.font, mensajelogin.size).size(
        mensajelogin.texto
    )[0]
    mensajelogin.coord.x = MEDIO_ANCHO - ancho_mensaje // 2
    mostrarTextoSistema(mensajelogin)