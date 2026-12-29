"""Persistencia de datos en archivos planos (.txt) dentro de la carpeta datos/.

usuarios.txt       -> usuario;contraseña_cifrada;fecha_registro
partidas.txt       -> fecha;usuario;nivel;puntaje;salud;resultado;diagnóstico
configuracion.txt  -> usuario;dificultad;volumen_musica;volumen_efectos;controles;pantalla_completa
"""
import hashlib
import os
from datetime import datetime

from config import CARPETA_DATOS, CONFIG_POR_DEFECTO

ARCHIVO_USUARIOS = os.path.join(CARPETA_DATOS, "usuarios.txt")
ARCHIVO_PARTIDAS = os.path.join(CARPETA_DATOS, "partidas.txt")
ARCHIVO_CONFIG = os.path.join(CARPETA_DATOS, "configuracion.txt")


def cifrar(contrasena):
    return hashlib.sha256(contrasena.encode("utf-8")).hexdigest()


def _leer_lineas(ruta):
    if not os.path.exists(ruta):
        return []
    with open(ruta, "r", encoding="utf-8") as archivo:
        return [linea.strip().split(";") for linea in archivo if linea.strip()]


# ------------------------------------------------------------------ usuarios
def cargar_usuarios():
    usuarios = {}
    for datos in _leer_lineas(ARCHIVO_USUARIOS):
        if len(datos) == 3:
            usuarios[datos[0]] = datos[1]
    return usuarios


def registrar_usuario(usuario, contrasena, confirmacion):
    usuario = usuario.strip()
    if usuario == "" or contrasena == "":
        return "Completa todos los campos"
    if ";" in usuario or len(usuario) > 15:
        return "Usuario inválido (máx. 15 letras, sin ;)"
    if len(contrasena) < 4:
        return "La contraseña debe tener mínimo 4 caracteres"
    if contrasena != confirmacion:
        return "Las contraseñas no coinciden"
    if usuario.lower() in (u.lower() for u in cargar_usuarios()):
        return "Ese usuario ya existe"
    os.makedirs(CARPETA_DATOS, exist_ok=True)
    fecha = datetime.now().strftime("%Y-%m-%d")
    with open(ARCHIVO_USUARIOS, "a", encoding="utf-8") as archivo:
        archivo.write(f"{usuario};{cifrar(contrasena)};{fecha}\n")
    return "OK"


def validar_login(usuario, contrasena):
    return cargar_usuarios().get(usuario.strip()) == cifrar(contrasena)


# ------------------------------------------------------------------ partidas
def guardar_partida(usuario, nivel, puntaje, salud, resultado, diagnostico):
    os.makedirs(CARPETA_DATOS, exist_ok=True)
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
    with open(ARCHIVO_PARTIDAS, "a", encoding="utf-8") as archivo:
        archivo.write(f"{fecha};{usuario};{nivel};{puntaje};{int(salud)};{resultado};{diagnostico}\n")


def leer_historial(usuario, cantidad=10):
    partidas = [d for d in _leer_lineas(ARCHIVO_PARTIDAS) if len(d) == 7 and d[1] == usuario]
    return partidas[-cantidad:][::-1]          # las más recientes primero


def nivel_desbloqueado(usuario):
    """El nivel 2 se desbloquea cuando el usuario ya ganó el nivel 1."""
    for datos in _leer_lineas(ARCHIVO_PARTIDAS):
        if len(datos) == 7 and datos[1] == usuario and datos[2] == "1" and datos[5] == "VICTORIA":
            return 2
    return 1


# ------------------------------------------------------------------ configuración
CAMPOS_CONFIG = ["dificultad", "volumen_musica", "volumen_efectos", "controles", "pantalla_completa"]


def cargar_config(usuario):
    config = dict(CONFIG_POR_DEFECTO)
    for datos in _leer_lineas(ARCHIVO_CONFIG):
        if len(datos) == 6 and datos[0] == usuario:
            for campo, valor in zip(CAMPOS_CONFIG, datos[1:]):
                config[campo] = int(valor) if valor.isdigit() else valor
    return config


def guardar_config(usuario, config):
    lineas = [d for d in _leer_lineas(ARCHIVO_CONFIG) if d and d[0] != usuario]
    lineas.append([usuario] + [str(config[c]) for c in CAMPOS_CONFIG])
    os.makedirs(CARPETA_DATOS, exist_ok=True)
    with open(ARCHIVO_CONFIG, "w", encoding="utf-8") as archivo:
        for datos in lineas:
            archivo.write(";".join(datos) + "\n")
