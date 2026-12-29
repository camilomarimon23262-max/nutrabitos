import os


ARCHIVO_DATOS = "reporte_nutrabitos.txt"


def calcular_porcentaje_saludable(saludables, chatarra):
    total = saludables + chatarra
    if total == 0:
        return 0
    return round(saludables / total * 100)


def registrar_partida(
    nombre,
    nivel,
    puntaje,
    resultado,
    salud,
    comidas_saludables=0,
    comidas_chatarra=0,
):
    habitos = "Óptima (Saludable)" if resultado == "VICTORIA" else "Deficiente (Riesgo Nutricional)"
    porcentaje_saludable = calcular_porcentaje_saludable(
        comidas_saludables,
        comidas_chatarra
    )
    linea = (
        f"Jugador: {nombre} | Nivel: {nivel} | Puntaje: {puntaje} | "
        f"Salud: {salud} | Estado: {resultado} | Habitos: {habitos} | "
        f"Alimentacion saludable: {porcentaje_saludable}% "
        f"({comidas_saludables} saludables, {comidas_chatarra} chatarra)\n"
    )
    with open(ARCHIVO_DATOS, "a", encoding="utf-8") as archivo:
        archivo.write(linea)


def leer_ultimas_partidas(cantidad=5):
    if not os.path.exists(ARCHIVO_DATOS):
        return ["Aun no hay partidas registradas."]

    with open(ARCHIVO_DATOS, "r", encoding="utf-8") as archivo:
        partidas = [linea.strip() for linea in archivo.readlines() if linea.strip()]

    if not partidas:
        return ["Aun no hay partidas registradas."]
    return partidas[-cantidad:]
