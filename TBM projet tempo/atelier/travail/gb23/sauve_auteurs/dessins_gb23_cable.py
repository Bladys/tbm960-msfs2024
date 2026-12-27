# -*- coding: utf-8 -*-
"""Marquages du module « cable » du groupe Guinault GB2/3 : repères − + + et 28 V DC de la fiche, texte de la gaine, fiche alternative. Pillow, hors de Blender ; fond transparent."""
import os
from PIL import Image, ImageDraw, ImageFont

POLICE = "C:/Windows/Fonts/bahnschrift.ttf"; PPI, S = 360, 3                      # points par pouce de l'image finie ; suréchantillonnage
BLANC, GRIS = (236, 236, 232, 255), (168, 170, 172, 235)


def police(h, gras=False):
    f = ImageFont.truetype(POLICE, 100)
    try: f.set_variation_by_name("Bold" if gras else "SemiBold")
    except Exception: pass
    b = f.getbbox("H"); t = h * PPI * S * 100 / (b[3] - b[1]); f = ImageFont.truetype(POLICE, int(round(t)))      # h : hauteur des capitales, en pouces
    try: f.set_variation_by_name("Bold" if gras else "SemiBold")
    except Exception: pass
    return f


class Toile:
    def __init__(s, l, h): s.l, s.h = l, h; s.i = Image.new("RGBA", (round(l * PPI * S), round(h * PPI * S)), (255, 255, 255, 0)); s.d = ImageDraw.Draw(s.i)
    def px(s, x, y): return ((x + s.l / 2) * PPI * S, (s.h / 2 - y) * PPI * S)     # origine au centre, y vers le haut
    def barre(s, x, y, l, h, c=BLANC): (a, b), (e, f) = s.px(x - l / 2, y + h / 2), s.px(x + l / 2, y - h / 2); s.d.rounded_rectangle((a, b, e, f), radius=.012 * PPI * S, fill=c)
    def texte(s, x, y, t, h, c=BLANC, gras=False, ancre="mm"): f = police(h, gras); b = f.getbbox("H", anchor="ls"); u, v = s.px(x, y - h / 2); s.d.text((u, v), t, font=f, fill=c, anchor=ancre[0] + "s")
    def cadre(s, m, e, c=BLANC): (a, b), (g, f) = s.px(-s.l / 2 + m, s.h / 2 - m), s.px(s.l / 2 - m, -s.h / 2 + m); s.d.rounded_rectangle((a, b, g, f), radius=.09 * PPI * S, outline=c, width=round(e * PPI * S))
    def image(s): return s.i.resize((round(s.l * PPI), round(s.h * PPI)), Image.LANCZOS)


def reperes():
    """− + + en face des trois douilles, comme sur le modèle de la personne"""
    t = Toile(1.84, .36); t.barre(-.76, 0, .27, .050)
    for x, g in ((0.0, .27), (.76, .23)): t.barre(x, 0, g, .050); t.barre(x, 0, .050, g)
    return t


def volts(): t = Toile(1.70, .46); t.texte(0, 0, "28 V DC", .23, BLANC, True); return t
def gaine(): t = Toile(3.60, .34); t.texte(0, 0, "GUINAULT    28 V DC    8 m", .135, GRIS); return t


def hertz():
    t = Toile(2.60, 1.05); t.cadre(.05, .035); t.texte(0, .17, "400 Hz", .32, BLANC, True); t.texte(0, -.28, "115 / 200 V", .17); return t


def dessine(dossier):
    for n, f in dict(gb23_cab_reperes=reperes, gb23_cab_28v=volts, gb23_cab_gaine=gaine, gb23_cab_400hz=hertz).items(): i = f().image(); i.save(os.path.join(dossier, n + ".png"), compress_level=6); print("   ", n, i.size)
