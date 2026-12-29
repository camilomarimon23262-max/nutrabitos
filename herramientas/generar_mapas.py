"""
Genera el tileset (mapas/tileset.png) y los mapas base de Tiled (mapas/nivel1.tmx y mapas/nivel2.tmx).

Los .tmx resultantes se abren y se editan en Tiled Map Editor. Si ya modificaron los mapas en
Tiled, NO vuelvan a ejecutar este script porque los sobrescribe.

Uso (desde la carpeta nutrabitos):  python herramientas/generar_mapas.py
"""
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAPAS = os.path.join(BASE, "mapas")
T = 32
COLS, FILAS = 30, 20

# --------------------------------------------------------------------------- tileset
# gid: (nombre, ¿colisiona?)
GID = {
    "G": 1,   # pasto
    "C": 2,   # calle
    "A": 3,   # andén
    "Z": 4,   # cebra (paso peatonal)
    "K": 5,   # casa / borde
    "H": 5,
    "E": 6,   # pared del colegio
    "M": 7,   # puerta del colegio (meta)
    "P": 10,  # piso del mercado
    "S": 11,  # puesto del mercado
    "X": 12,  # puerta de salida del mercado (meta)
    "W": 13,  # muro del mercado
    "L": 14,  # calle con línea divisoria
}
DECO_GID = {"T": 8, "F": 9}
COLISIONAN = set("KHESW")   # la puerta X la controla el código
DECO_COLISIONA = set("T")


def dibujar_tileset():
    hoja = pygame.Surface((4 * T, 4 * T), pygame.SRCALPHA)

    def celda(gid):
        i = gid - 1
        return pygame.Rect((i % 4) * T, (i // 4) * T, T, T)

    def pasto(r):
        hoja.fill((124, 179, 66), r)
        for x, y in [(4, 6), (20, 4), (12, 18), (26, 22), (6, 26), (18, 12)]:
            pygame.draw.line(hoja, (85, 139, 47), (r.x + x, r.y + y + 4), (r.x + x + 2, r.y + y), 2)

    def calle(r, linea=False):
        hoja.fill((84, 88, 92), r)
        for x, y in [(5, 9), (22, 5), (14, 24), (27, 18)]:
            hoja.fill((96, 100, 104), (r.x + x, r.y + y, 2, 2))
        if linea:
            hoja.fill((250, 220, 70), (r.x + 4, r.bottom - 2, 16, 3))

    pasto(celda(1))
    calle(celda(2))
    r = celda(3)                                   # andén
    hoja.fill((189, 189, 189), r)
    pygame.draw.rect(hoja, (158, 158, 158), r, 1)
    pygame.draw.line(hoja, (158, 158, 158), (r.x + 16, r.y), (r.x + 16, r.bottom))
    r = celda(4)                                   # cebra
    calle(r)
    for x in range(2, 32, 8):
        hoja.fill((245, 245, 245), (r.x + x, r.y, 5, T))
    r = celda(5)                                   # casa (ladrillo)
    hoja.fill((183, 82, 63), r)
    for fila in range(4):
        y = r.y + fila * 8
        pygame.draw.line(hoja, (140, 60, 45), (r.x, y), (r.right, y))
        off = 0 if fila % 2 == 0 else 8
        for x in range(off, 32, 16):
            pygame.draw.line(hoja, (140, 60, 45), (r.x + x, y), (r.x + x, y + 8))
    r = celda(6)                                   # pared colegio
    hoja.fill((66, 133, 244), r)
    hoja.fill((187, 222, 251), (r.x + 8, r.y + 8, 16, 14))
    pygame.draw.rect(hoja, (25, 90, 180), (r.x + 8, r.y + 8, 16, 14), 2)
    r = celda(7)                                   # puerta colegio
    hoja.fill((66, 133, 244), r)
    hoja.fill((255, 213, 79), (r.x + 4, r.y + 4, 24, 28))
    pygame.draw.circle(hoja, (120, 80, 0), (r.x + 22, r.y + 19), 2)
    r = celda(8)                                   # árbol (transparente)
    pygame.draw.rect(hoja, (109, 76, 65), (r.x + 13, r.y + 18, 6, 13))
    pygame.draw.circle(hoja, (46, 125, 50), (r.x + 16, r.y + 13), 12)
    pygame.draw.circle(hoja, (67, 160, 71), (r.x + 12, r.y + 10), 6)
    r = celda(9)                                   # flores (transparente)
    for x, y, c in [(8, 10, (236, 64, 122)), (22, 8, (255, 235, 59)), (14, 22, (171, 71, 188)), (25, 24, (255, 112, 67))]:
        pygame.draw.circle(hoja, c, (r.x + x, r.y + y), 4)
        pygame.draw.circle(hoja, (255, 255, 255), (r.x + x, r.y + y), 1)
    r = celda(10)                                  # piso mercado
    hoja.fill((245, 230, 200), r)
    hoja.fill((232, 212, 175), (r.x, r.y, 16, 16))
    hoja.fill((232, 212, 175), (r.x + 16, r.y + 16, 16, 16))
    r = celda(11)                                  # puesto
    hoja.fill((141, 110, 99), r)
    for x in range(0, 32, 8):
        hoja.fill((229, 57, 53) if (x // 8) % 2 == 0 else (250, 250, 250), (r.x + x, r.y, 8, 10))
    for x, c in [(7, (229, 57, 53)), (16, (124, 179, 66)), (25, (255, 167, 38))]:
        pygame.draw.circle(hoja, c, (r.x + x, r.y + 20), 4)
    r = celda(12)                                  # puerta salida
    hoja.fill((56, 142, 60), r)
    hoja.fill((200, 230, 201), (r.x + 6, r.y + 3, 20, 26))
    pygame.draw.polygon(hoja, (27, 94, 32), [(r.x + 10, r.y + 10), (r.x + 22, r.y + 16), (r.x + 10, r.y + 22)])
    r = celda(13)                                  # muro mercado
    hoja.fill((161, 136, 127), r)
    pygame.draw.rect(hoja, (121, 85, 72), r, 2)
    calle(celda(14), linea=True)
    return hoja


# --------------------------------------------------------------------------- mapas
def grilla(relleno, borde):
    g = [[relleno] * COLS for _ in range(FILAS)]
    for c in range(COLS):
        g[0][c] = g[FILAS - 1][c] = borde
    for f in range(FILAS):
        g[f][0] = g[f][COLS - 1] = borde
    return g


def rect(g, f1, f2, c1, c2, ch):
    for f in range(f1, f2 + 1):
        for c in range(c1, c2 + 1):
            g[f][c] = ch


def mapa_nivel1():
    g = grilla("G", "H")
    deco = [[""] * COLS for _ in range(FILAS)]
    # zona superior: casas y colegio
    rect(g, 1, 2, 11, 14, "K")
    rect(g, 1, 3, 22, 28, "E")
    g[3][25] = g[3][26] = "M"
    # calles
    for f, ch in [(4, "A"), (5, "L"), (6, "C"), (7, "A"), (12, "A"), (13, "L"), (14, "C"), (15, "A")]:
        rect(g, f, f, 1, 28, ch)
    for c in (7, 8, 20, 21):
        g[5][c] = g[6][c] = "Z"
    for c in (4, 5, 15, 16, 25, 26):
        g[13][c] = g[14][c] = "Z"
    # zona del medio
    rect(g, 8, 9, 4, 6, "K")
    rect(g, 9, 10, 11, 13, "K")
    rect(g, 8, 9, 18, 21, "K")
    rect(g, 10, 11, 25, 27, "K")
    # zona inferior
    rect(g, 17, 18, 18, 20, "K")
    for f, c in [(1, 3), (2, 9), (2, 16), (8, 9), (8, 25), (10, 2), (11, 8), (11, 20),
                 (16, 7), (18, 13), (16, 22), (18, 26)]:
        deco[f][c] = "T"
    for f, c in [(1, 7), (3, 2), (1, 18), (8, 14), (10, 16), (11, 4), (17, 10), (16, 16), (18, 4)]:
        deco[f][c] = "F"

    obj = {
        "Puntos": [("Inicio", 2, 17, 1, 1, {}), ("Meta", 25, 3, 2, 1, {})],
        "Alimentos": [(n, c, f, 1, 1, {}) for n, f, c in [
            ("Manzanita", 16, 5), ("Brócoli", 18, 9), ("Banano", 17, 15), ("Gota de Agua", 16, 26),
            ("Manzanita", 15, 11), ("Brócoli", 9, 2), ("Manzanita", 11, 10), ("Banano", 8, 16),
            ("Brócoli", 10, 22), ("Gota de Agua", 11, 15), ("Manzanita", 7, 25), ("Brócoli", 2, 4),
            ("Manzanita", 3, 13), ("Banano", 1, 20)]],
        "Enemigos": [
            ("Hamburguesón", 15, 9, 1, 1, {"radio": 170}),
            ("Pizza Loca", 12, 17, 1, 1, {}),
            ("Pizza Loca", 6, 2, 1, 1, {}),
            ("Gaseosín", 20, 15, 1, 1, {"rango": 6}),
            ("Gaseosín", 10, 7, 1, 1, {"rango": 5}),
        ],
        "Obstaculos": [
            ("Semaforo", 7, 5, 2, 2, {"desfase": 0}),
            ("Semaforo", 20, 5, 2, 2, {"desfase": 2}),
            ("Semaforo", 4, 13, 2, 2, {"desfase": 1}),
            ("Semaforo", 15, 13, 2, 2, {"desfase": 3}),
            ("Semaforo", 25, 13, 2, 2, {"desfase": 0.5}),
            ("Carro", 2, 5, 2, 1, {"direccion": 1, "velocidad": 120}),
            ("Carro", 16, 5, 2, 1, {"direccion": 1, "velocidad": 120}),
            ("Carro", 10, 6, 2, 1, {"direccion": -1, "velocidad": 140}),
            ("Carro", 24, 6, 2, 1, {"direccion": -1, "velocidad": 140}),
            ("Carro", 1, 13, 2, 1, {"direccion": 1, "velocidad": 150}),
            ("Carro", 13, 13, 2, 1, {"direccion": 1, "velocidad": 150}),
            ("Carro", 8, 14, 2, 1, {"direccion": -1, "velocidad": 110}),
            ("Carro", 21, 14, 2, 1, {"direccion": -1, "velocidad": 110}),
            ("Charco", 12, 4, 1, 1, {}),
            ("Charco", 6, 12, 1, 1, {}),
            ("Charco", 23, 15, 1, 1, {}),
            ("Charco", 18, 10, 1, 1, {}),
        ],
    }
    return g, deco, obj


def mapa_nivel2():
    g = grilla("P", "W")
    deco = [[""] * COLS for _ in range(FILAS)]
    for f1, f2 in [(3, 4), (8, 9), (13, 14)]:
        for c1, c2 in [(3, 8), (11, 16), (19, 23)]:
            rect(g, f1, f2, c1, c2, "S")
    g[9][29] = g[10][29] = "X"
    obj = {
        # Meta = jaula de la princesa (se abre al derrotar al Mega-Combo)
        "Puntos": [("Inicio", 1, 10, 1, 1, {}), ("Meta", 27, 9, 2, 2, {})],
        "Alimentos": [(n, c, f, 1, 1, {"grupo": gr}) for n, gr, f, c in [
            ("Manzanita", "fruta", 6, 5), ("Banano", "fruta", 16, 20), ("Manzanita", "fruta", 17, 15),
            ("Brócoli", "verdura", 1, 14), ("Zanahoria", "verdura", 11, 6), ("Brócoli", "verdura", 7, 12),
            ("Huevo", "proteina", 17, 4), ("Pescado", "proteina", 6, 21),
            ("Pan integral", "cereal", 2, 22), ("Arroz", "cereal", 11, 13),
            ("Gota de Agua", "agua", 16, 10), ("Gota de Agua", "agua", 1, 2)]],
        "Enemigos": [
            ("Hamburguesón", 18, 11, 1, 1, {"radio": 170}),
            ("Pizza Loca", 14, 6, 1, 1, {}),
            ("Pizza Loca", 6, 16, 1, 1, {}),
            ("Gaseosín", 8, 2, 1, 1, {"rango": 8}),
            ("Papas Fritas", 9, 15, 10, 4, {}),
            ("Papas Fritas", 1, 5, 10, 3, {}),
            ("Mega-Combo", 24, 9, 3, 3, {"y_min": 2, "y_max": 17}),
        ],
        "Obstaculos": [
            ("Carrito", 9, 5, 1, 1, {"direccion": "v", "rango": 5}),
            ("Carrito", 3, 11, 1, 1, {"direccion": "h", "rango": 6}),
            ("Carrito", 17, 5, 1, 1, {"direccion": "v", "rango": 6}),
            ("Piso mojado", 24, 5, 2, 2, {}),
            ("Piso mojado", 1, 15, 2, 2, {}),
            ("Piso mojado", 9, 10, 2, 2, {}),
            ("Caja sorpresa", 21, 12, 1, 1, {}),
            ("Caja sorpresa", 15, 2, 1, 1, {}),
            ("Caja sorpresa", 25, 17, 1, 1, {}),
        ],
    }
    return g, deco, obj


def rects_colision(g, deco):
    """Une las celdas que colisionan en rectángulos horizontales."""
    out = []
    for f in range(FILAS):
        c = 0
        while c < COLS:
            if g[f][c] in COLISIONAN or deco[f][c] in DECO_COLISIONA:
                ini = c
                while c < COLS and (g[f][c] in COLISIONAN or deco[f][c] in DECO_COLISIONA):
                    c += 1
                out.append((ini, f, c - ini, 1))
            else:
                c += 1
    return out


def escribir_tmx(ruta, g, deco, obj):
    def esc(s):
        return str(s).replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")

    def csv(capa):
        filas = [",".join(str(v) for v in fila) for fila in capa]
        return ",\n".join(filas)

    suelo = [[GID[ch] for ch in fila] for fila in g]
    decor = [[DECO_GID.get(ch, 0) for ch in fila] for fila in deco]
    nid = 1
    grupos = [("Colisiones", "#ff3333", [("", c, f, w, h, {}) for c, f, w, h in rects_colision(g, deco)])]
    for nombre, color in [("Alimentos", "#2e7d32"), ("Enemigos", "#d32f2f"), ("Obstaculos", "#f57c00"), ("Puntos", "#1e88e5")]:
        grupos.append((nombre, color, obj[nombre]))

    partes = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<map version="1.10" tiledversion="1.10.2" orientation="orthogonal" renderorder="right-down" '
        f'width="{COLS}" height="{FILAS}" tilewidth="{T}" tileheight="{T}" infinite="0" nextlayerid="8" nextobjectid="NEXTID">',
        f' <tileset firstgid="1" name="nutrabitos" tilewidth="{T}" tileheight="{T}" tilecount="16" columns="4">',
        f'  <image source="tileset.png" width="{4 * T}" height="{4 * T}"/>',
        " </tileset>",
        f' <layer id="1" name="Suelo" width="{COLS}" height="{FILAS}">',
        f'  <data encoding="csv">\n{csv(suelo)}\n</data>',
        " </layer>",
        f' <layer id="2" name="Decoracion" width="{COLS}" height="{FILAS}">',
        f'  <data encoding="csv">\n{csv(decor)}\n</data>',
        " </layer>",
    ]
    lid = 3
    for nombre, color, lista in grupos:
        partes.append(f' <objectgroup id="{lid}" name="{nombre}" color="{color}">')
        lid += 1
        for n, c, f, w, h, props in lista:
            if nombre in ("Alimentos", "Enemigos", "Obstaculos", "Puntos") and nombre != "Colisiones":
                # validar que el objeto no quede encima de una pared
                for ff in range(f, f + h):
                    for cc in range(c, c + w):
                        if nombre != "Puntos" and (g[ff][cc] in COLISIONAN or deco[ff][cc] in DECO_COLISIONA):
                            sys.exit(f"Error: {n} en ({cc},{ff}) queda sobre una pared")
            atr = f' name="{esc(n)}"' if n else ""
            linea = f'  <object id="{nid}"{atr} x="{c * T}" y="{f * T}" width="{w * T}" height="{h * T}"'
            nid += 1
            if props:
                partes.append(linea + ">")
                partes.append("   <properties>")
                for k, v in props.items():
                    tipo = ' type="int"' if isinstance(v, int) else (' type="float"' if isinstance(v, float) else "")
                    partes.append(f'    <property name="{k}"{tipo} value="{esc(v)}"/>')
                partes.append("   </properties>")
                partes.append("  </object>")
            else:
                partes.append(linea + "/>")
        partes.append(" </objectgroup>")
    partes.append("</map>")
    texto = "\n".join(partes).replace("NEXTID", str(nid))
    with open(ruta, "w", encoding="utf-8") as archivo:
        archivo.write(texto + "\n")


def main():
    pygame.init()
    pygame.display.set_mode((1, 1))
    os.makedirs(MAPAS, exist_ok=True)
    pygame.image.save(dibujar_tileset(), os.path.join(MAPAS, "tileset.png"))
    for n, fabrica in [(1, mapa_nivel1), (2, mapa_nivel2)]:
        g, deco, obj = fabrica()
        assert len(g) == FILAS and all(len(f) == COLS for f in g)
        escribir_tmx(os.path.join(MAPAS, f"nivel{n}.tmx"), g, deco, obj)
    print("Listo: mapas/tileset.png, mapas/nivel1.tmx, mapas/nivel2.tmx")


if __name__ == "__main__":
    main()
