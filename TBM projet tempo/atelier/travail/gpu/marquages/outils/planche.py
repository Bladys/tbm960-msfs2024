"""Planches de contrôle des dessins : petites images (fond de leur support), à la même échelle, avec les bords de chaque image."""
import sys; sys.dont_write_bytecode = True
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "gpu", W + "commun"]
from PIL import Image, ImageDraw
from pieces_gpu_marquages import TAILLES
S = W + "travail/gpu/marquages/essais_dessins/"; R = W + "travail/gpu/marquages/ref/"
def planche(noms, sortie, k, L=1800):
    im = Image.new("RGB", (L, 3000), (30, 31, 35)); d = ImageDraw.Draw(im); x = y = 12; hl = 0
    for n in noms:
        i = Image.open(S + n + ".png").convert("RGBA"); l, h, ppp = TAILLES[n]; i = i.resize((round(l * k), round(h * k)), Image.LANCZOS)
        if x + i.width > L - 10: x, y, hl = 12, y + hl + 16, 0
        fond = {"gpu_picto_defaut": (170, 20, 22), "gpu_picto_marche": (60, 220, 90), "gpu_arret_haut": (238, 196, 10), "gpu_arret_bas": (238, 196, 10)}.get(n, (30, 31, 35)); d.rectangle((x - 1, y - 1, x + i.width, y + i.height), fill=fond, outline=(75, 80, 92)); im.paste(i, (x, y), i); x += i.width + 16; hl = max(hl, i.height)
    im.crop((0, 0, L, y + hl + 12)).save(R + sortie); print(sortie, (L, y + hl + 12))
P = list(TAILLES); petit = [n for n in P if n.startswith(("gpu_txt", "gpu_picto", "gpu_sel", "gpu_arret_", "gpu_crochet"))]
planche(petit, "controle_petits.png", 8.0)
planche("gpu_arrivee gpu_charge gpu_sortie gpu_danger gpu_levage gpu_pneus gpu_arrimage gpu_triangle gpu_plaque".split(), "controle_moyens.png", 6.2)
