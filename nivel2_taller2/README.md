# Nutrábitos

Nutrábitos es un videojuego educativo desarrollado con Pygame. El jugador aprende a
identificar alimentos saludables mientras avanza por escenarios, supera obstáculos y
resuelve desafíos relacionados con hábitos alimenticios.

## Requisitos

- Python 3.10 o superior
- Las dependencias indicadas en `requirements.txt`

## Instalación

Desde la carpeta del proyecto, ejecuta:

```powershell
py -m pip install -r requirements.txt
```

## Ejecución

```powershell
py main.py
```

## Controles principales

- `Flechas`: mover al personaje
- `Shift izquierdo/derecho`: saltar
- `F`: disparar comida saludable
- `Clic izquierdo`: apuntar y disparar contra el jefe
- `P`: pausar o continuar durante una partida
- `Escape`: pausar, salir de una pantalla o cerrar el juego

## Guardado del progreso

Las partidas finalizadas se registran en `reporte_nutrabitos.txt` junto con el nombre,
el puntaje, la salud y el porcentaje de alimentación saludable.
