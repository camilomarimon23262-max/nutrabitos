# Nutrábitos

Videojuego educativo sobre hábitos de alimentación saludable.
**Mapas hechos en Tiled** + **lógica en Python (Pygame)**, trabajado en **Visual Studio Code**.

## 1. Instalar (una sola vez)

1. Python 3.11 o superior: https://www.python.org
2. Visual Studio Code con la extensión **Python** (de Microsoft).
3. Tiled Map Editor (para ver y editar los mapas): https://www.mapeditor.org
4. Las librerías, desde la terminal de VS Code (dentro de la carpeta `nutrabitos`):

```bash
pip install -r requirements.txt
```

## 2. Jugar

Abre la carpeta `nutrabitos` en VS Code y ejecuta en la terminal:

```bash
python main.py
```

También puedes presionar **F5**: ya está configurado en `.vscode/launch.json`.

**Teclas útiles:** `F11` o el botón de la esquina superior derecha = pantalla completa (en cualquier pantalla; se recuerda por usuario) · `P`, `ESC` o el botón **Pausa** = pausar y despausar el juego (también se pausa solo si cambias de ventana) · `F` o clic = lanzar fruta al jefe (Nivel 2) · `M` = silenciar.

### Niveles

| Nivel | Objetivo |
|---|---|
| 1. Calles de Bitópolis | Recoger 7 alimentos sanos y llegar al colegio (semáforos, carros, charcos) |
| 2. Mercado Saludable (de *taller2*) | Juntar 60 puntos con frutas y llegar a la META: aparece el **Mega-Combo**. Lanzarle 5 frutas con **F** o **clic** y volver a la META para rescatar a la **Princesa Nutri** |

El Nivel 2 es el del proyecto *taller2* sin cambios: su código, mapa, imágenes y sonidos están en la carpeta `nivel2_taller2/` y `nivel_taller2.py` lo abre desde Nutrábitos.

## 3. Editar los mapas en Tiled

1. Abre Tiled → *Archivo > Abrir* → `mapas/nivel1.tmx` o `mapas/nivel2.tmx`.
2. Capas del mapa:

| Capa | Tipo | Para qué sirve |
|---|---|---|
| Suelo | patrones | calles, pasto, piso del mercado |
| Decoracion | patrones | árboles y flores |
| Colisiones | objetos | rectángulos que Nutri no puede atravesar |
| Alimentos | objetos | el **nombre** del objeto dice qué alimento es (Manzanita, Brócoli, Banano, Gota de Agua, Zanahoria, Huevo, Pescado, Pan integral, Arroz). Propiedad opcional `grupo` |
| Enemigos | objetos | nombre: Hamburguesón, Pizza Loca, Gaseosín, Papas Fritas, Mega-Combo (jefe) |
| Obstaculos | objetos | nombre: Semaforo, Carro, Charco, Carrito, Piso mojado, Caja sorpresa |
| Puntos | objetos | objetos llamados `Inicio` y `Meta` (en el Nivel 2 la Meta es la jaula de la princesa) |

3. Guarda (Ctrl+S) y vuelve a ejecutar `python main.py`: el juego lee el mapa nuevo.

> Si agregas árboles o paredes en Tiled, dibuja también un rectángulo en la capa **Colisiones** encima.

`herramientas/generar_mapas.py` crea los mapas base desde cero. **No lo ejecutes** si ya editaste los mapas en Tiled, porque los sobrescribe.

## 4. Archivos del proyecto

| Archivo | Qué hace |
|---|---|
| `main.py` | Punto de entrada: máquina de estados entre pantallas |
| `config.py` | Constantes: tamaño de ventana, colores, tiempos, dificultades |
| `pantallas/` | Login, registro, menú, opciones, manual, historial, selección de nivel, pausa, victoria/derrota |
| `juego.py` | Ciclo principal del juego, HUD e introducción de Doña Fruta |
| `personajes.py` | Nutri (jugador), alimentos y enemigos |
| `obstaculos.py` | Semáforos, carros, charcos, carritos, piso mojado y cajas sorpresa |
| `mapas.py` | Carga los `.tmx` de Tiled con pytmx |
| `niveles.py` | Datos de cada nivel (mapa, tiempo, objetivo) |
| `logica.py` | Reglas: efectos de alimentos, victoria, derrota y diagnóstico |
| `persistencia.py` | Archivos planos: `datos/usuarios.txt`, `datos/partidas.txt`, `datos/configuracion.txt` |
| `sprites.py` | Dibujos de los personajes hechos con código |
| `ui.py` | Botones, campos de texto y sonidos |

La carpeta `datos/` se crea sola cuando alguien se registra.
