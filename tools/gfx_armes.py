#!/usr/bin/env python3
"""Pixel art des epees et boomerangs -> octets CHR (ca65).

Modifier les dessins ci-dessous puis lancer :
    python3 tools/gfx_armes.py              (regenere src/gfx_*.inc)
    python3 tools/gfx_armes.py apercu.png   (+ apercu, necessite Pillow)

'.' = transparent ; 1, 2, 3 = couleurs de la palette du sprite.
  Epees     : bois = palette 4, blanche = 5, magique = 6
  Boomerangs: bois = palette 4, magique = 5
La couleur 2 est le corps, 3 le reflet (ou le veinage du bois),
1 le contour et la garde.
"""
import sys
from pathlib import Path

# 8x16, pointe en haut, axe sur la colonne 3. Tuiles $20-$21.
EPEE_V = """
...3....
..232...
..231.3.
..231...
..231...
..231...
..231...
..231...
..231...
..231...
1.231.1.
1123211.
.11111..
..232...
...2....
..121...
"""

# 16x16, pointe a droite (le jeu la retourne pour la gauche).
# Tuiles $82-$85, axe sur la ligne 8.
EPEE_H = """
................
................
................
................
.....1..........
....11..........
....12......3...
.1..1222222222..
1223133333333333
.1..1211111111..
....12..........
....11..........
.....1..........
................
................
................
"""

# Boomerang : trois images 8x8 centrees dans un sprite 8x16.
# Le moteur obtient les autres angles par retournement.
BOOM_0 = """
....11..
.3.221..
..231...
.231....
.231....
..231...
...221..
....11..
"""

BOOM_1 = """
.11.....
.221..3.
.231....
.231....
.2231...
..22221.
...22211
........
"""

# Image 2 = image 0 pivotee d'un quart de tour (ouverture vers le haut).
BOOM_2 = """
........
...33...
1......1
12....21
.23..32.
.122221.
..1111..
........
"""


def grid(art, w, h):
    rows = art.split()
    assert len(rows) == h and all(len(r) == w for r in rows), (w, h, rows)
    return [[0 if c == "." else int(c) for c in r] for r in rows]


def tile(rows):
    """8 lignes de 8 pixels -> 16 octets CHR (plan 0 puis plan 1)."""
    return [sum(((p >> plane) & 1) << (7 - x) for x, p in enumerate(r))
            for plane in (0, 1) for r in rows]


def sprite_8x16(rows):
    return tile(rows[:8]) + tile(rows[8:])


def center_8x8(art):
    blank = [[0] * 8 for _ in range(4)]
    return blank + grid(art, 8, 8) + blank


V = grid(EPEE_V, 8, 16)
H = grid(EPEE_H, 16, 16)
BOOMS = [center_8x8(a) for a in (BOOM_0, BOOM_1, BOOM_2)]

BLOCKS = {
    "gfx_epee_v.inc": sprite_8x16(V),
    "gfx_epee_h.inc": sprite_8x16([r[:8] for r in H]) + sprite_8x16([r[8:] for r in H]),
    "gfx_boomerang.inc": sum((sprite_8x16(b) for b in BOOMS), []),
}


def write_inc():
    src = Path(__file__).resolve().parent.parent / "src"
    for name, data in BLOCKS.items():
        lines = ["; Genere par tools/gfx_armes.py - ne pas modifier a la main."]
        for i in range(0, len(data), 8):
            lines.append("    .BYTE " + ", ".join(f"${b:02X}" for b in data[i:i+8]))
        (src / name).write_text("\n".join(lines) + "\n")


def preview(path):
    from PIL import Image, ImageDraw
    # Approximation RGB des palettes NES.
    wood = [(128, 208, 16), (252, 152, 56), (200, 76, 12)]
    blue = [(0, 0, 168), (92, 148, 252), (252, 252, 252)]
    red = [(216, 40, 0), (252, 152, 56), (252, 252, 252)]
    k = 10
    img = Image.new("RGB", (600, 700), (24, 24, 24))
    d = ImageDraw.Draw(img)

    def draw(g, pal, ox, oy):
        for y, r in enumerate(g):
            for x, p in enumerate(r):
                if p:
                    d.rectangle([ox + x*k, oy + y*k, ox + x*k + k - 1, oy + y*k + k - 1], fill=pal[p-1])

    for i, (label, pal) in enumerate((("Epee bois", wood), ("Epee blanche", blue), ("Epee magique", red))):
        y = 20 + i * 180
        d.text((20, y), label, fill=(220, 220, 220))
        draw(V, pal, 40, y + 12)
        draw(H, pal, 180, y + 12)
    for i, (label, pal) in enumerate((("Boomerang bois", wood), ("Boomerang magique", blue))):
        y = 560 + i * 70
        d.text((20, y), label, fill=(220, 220, 220))
        for j, b in enumerate(BOOMS):
            k = 6
            draw(b[4:12], pal, 180 + j * 90, y)
            k = 10
    img.save(path)


if __name__ == "__main__":
    write_inc()
    if len(sys.argv) > 1:
        preview(sys.argv[1])
