# -*- coding: utf-8 -*-
"""Marquages de l'aile, module « equipement » : autour du bouchon de carburant, plaquette du carburant, repères des purges, du pitot et de l'amarrage.
dessine(dossier) écrit les images eq_*.png (Pillow, hors de Blender). Textes du manuel de vol, entièrement redessinés en police Bahnschrift ; rien n'est copié d'une photo."""
import os, math
from PIL import Image, ImageDraw, ImageFont
PPP, E = 150, 4                                                                  # points par pouce, suréchantillonnage
U = PPP * E
NOIR, BLANC, ROUGE = (20, 20, 22), (238, 238, 234), (176, 24, 26)


def toile(l, h, fond=None): return Image.new("RGBA", (round(l * PPP) * E, round(h * PPP) * E), (0, 0, 0, 0) if fond is None else fond + (255,))


def police(haut, style="Bold"):
    p = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", round(haut * U))
    try: p.set_variation_by_name(style)
    except Exception: pass
    return p


def fini(i, dossier, nom, teinte):
    """réduit l'image ; les pixels transparents gardent la teinte du texte, pour des bords nets"""
    b = Image.new("RGBA", i.size, teinte + (0,)); b.alpha_composite(i); b.resize((i.width // E, i.height // E), Image.LANCZOS).save(os.path.join(dossier, nom + ".png"))


def bandes(i, dossier, nom, teinte, h):
    """coupe une toile en deux bandes de h pouces, la première en haut (vers l'arrière de l'avion) ; elles se recouvrent un peu au milieu"""
    k = round(h * PPP) * E; fini(i.crop((0, 0, i.width, k)), dossier, nom + "_1", teinte); fini(i.crop((0, i.height - k, i.width, i.height)), dossier, nom + "_2", teinte)


def lettre(i, x, y, t, p, teinte, angle):
    """une lettre centrée en (x, y) pixels, tournée de angle degrés (sens direct)"""
    c = round(p.size * 1.6); g = Image.new("RGBA", (c, c), teinte + (0,)); ImageDraw.Draw(g).text((c / 2, c / 2), t, font=p, fill=teinte + (255,), anchor="mm"); g = g.rotate(angle, Image.BICUBIC); i.alpha_composite(g, (round(x - c / 2), round(y - c / 2)))


def arc(i, cx, cy, r, texte, haut, teinte, dessus=True, espace=1.06, style="Bold"):
    """texte le long d'un cercle de centre (cx, cy) et de rayon r (pixels) ; dessus : lettres debout au-dessus du centre, sinon sous le centre, toujours lisibles dans le même sens"""
    p = police(haut, style); L = [p.getlength(k) * espace for k in texte]; s = -sum(L) / 2
    for k, l in zip(texte, L):
        a = (s + l / 2) / r; s += l
        if k == " ": continue
        if dessus: lettre(i, cx + r * math.sin(a), cy - r * math.cos(a), k, p, teinte, -math.degrees(a))
        else: lettre(i, cx + r * math.sin(a), cy + r * math.cos(a), k, p, teinte, math.degrees(a))


def fleche_courbe(d, cx, cy, r, a0, a1, larg, teinte):
    """flèche en arc de a0 à a1 (degrés, sens des aiguilles depuis le haut), pointe en a1"""
    s = 1 if a1 > a0 else -1; pt = lambda a, q: (cx + q * math.sin(math.radians(a)), cy - q * math.cos(math.radians(a))); f = a1 - s * 11; n = 24; A = [a0 + (f - a0) * k / n for k in range(n + 1)]
    d.polygon([pt(a, r + larg / 2) for a in A] + [pt(a, r - larg / 2) for a in A[::-1]], fill=teinte + (255,)); d.polygon([pt(f, r + larg * 1.55), pt(a1, r), pt(f, r - larg * 1.55)], fill=teinte + (255,))


def dessine(dossier):
    # autour de l'anneau blanc : le haut de l'image est vers l'arrière de l'avion, on lit debout devant l'aile
    i = toile(3.6, .86); arc(i, i.width / 2, i.height / 2 + 3.60 * U, 3.78 * U, "JET FUEL ONLY", .40, NOIR); fini(i, dossier, "eq_jet_arriere", NOIR)
    i = toile(3.6, .86); arc(i, i.width / 2, i.height / 2 - 3.60 * U, 3.78 * U, "JET A1 - JP4", .40, NOIR, dessus=False); fini(i, dossier, "eq_jet_avant", NOIR)
    # bouchon : OPEN et CLOSE de part et d'autre, flèches courbes, contenance et sens
    i = toile(2.80, 2.80); d = ImageDraw.Draw(i); m = i.width / 2
    for t, s in (("OPEN", -1), ("CLOSE", 1)):
        g = Image.new("RGBA", (round(1.2 * U), round(.4 * U)), BLANC + (0,)); ImageDraw.Draw(g).text((g.width / 2, g.height / 2), t, font=police(.27), fill=BLANC + (255,), anchor="mm"); g = g.rotate(90 * -s if s > 0 else 90, Image.BICUBIC, expand=True); i.alpha_composite(g, (round(m + s * 1.00 * U - g.width / 2), round(m - .10 * U - g.height / 2))); fleche_courbe(d, m, m, 1.255 * U, s * 60, s * 121, .080 * U, BLANC)
    d.text((m, m + .74 * U), "U.S. GALLONS", font=police(.22), fill=BLANC + (255,), anchor="mm"); d.text((m, m + 1.03 * U), "FWD", font=police(.27), fill=BLANC + (255,), anchor="mm"); d.polygon([(m - .10 * U, m + 1.20 * U), (m + .10 * U, m + 1.20 * U), (m, m + 1.37 * U)], fill=BLANC + (255,)); fini(i, dossier, "eq_bouchon_textes", BLANC)
    i = toile(1.50, .36); arc(i, i.width / 2, i.height / 2 + 1.36 * U, 1.36 * U, "LIFT & TURN", .185, BLANC, espace=1.02); fini(i, dossier, "eq_bouchon_poignee", BLANC)
    # plaquette blanche du carburant
    l, h = 5.5, 2.1; i = toile(l, h); d = ImageDraw.Draw(i); d.rounded_rectangle((0, 0, i.width - 1, i.height - 1), .16 * U, fill=BLANC + (255,)); d.rounded_rectangle((.065 * U, .065 * U, i.width - .065 * U, i.height - .065 * U), .12 * U, outline=NOIR + (255,), width=round(.03 * U)); m = i.width / 2
    for y, t, k, st in ((.36, "JET-A-FUEL", .36, "Bold"), (.80, "TOTAL CAPACITY 150.5 us gal - 570 l", .235, "Bold"), (1.18, "ANTI-ICE ADDITIVE REQUIRED. SEE PILOT'S", .185, "SemiBold"), (1.47, "OPERATING HANDBOOK FOR OTHER APPROVED", .185, "SemiBold"), (1.76, "FUELS QUANTITY AND TYPE OF ADDITIVE", .185, "SemiBold")): d.text((m, y * U) if k > .3 else (.27 * U, y * U), t, font=police(k, st), fill=NOIR + (255,), anchor="mm" if k > .3 else "lm")
    k = round(.05 * U); bandes(i.crop((k, k, i.width - k, i.height - k)), dossier, "eq_placard_carburant", BLANC, 1.01)
    # sous l'aile : repères sobres, sans fond
    i = toile(1.9, .55); d = ImageDraw.Draw(i); d.text((i.width / 2, .28 * U), "FUEL DRAIN", font=police(.26), fill=NOIR + (255,), anchor="mm"); fini(i, dossier, "eq_purge", NOIR)
    # amarrage : la flèche monte vers la ferrure ; symétrique, elle reste juste sur l'aile droite
    i = toile(1.9, 1.15); d = ImageDraw.Draw(i); m = i.width / 2; d.polygon([(m, .04 * U), (m + .24 * U, .30 * U), (m + .085 * U, .30 * U), (m + .085 * U, .47 * U), (m - .085 * U, .47 * U), (m - .085 * U, .30 * U), (m - .24 * U, .30 * U)], fill=ROUGE + (255,)); d.text((m, .66 * U), "TIE-DOWN", font=police(.27), fill=ROUGE + (255,), anchor="mm"); d.text((m, .98 * U), "JACK POINT", font=police(.27), fill=ROUGE + (255,), anchor="mm"); fini(i, dossier, "eq_amarrage", ROUGE)
    i = toile(2.2, .60); d = ImageDraw.Draw(i); d.text((i.width / 2, .17 * U), "PITOT HEATED", font=police(.23), fill=ROUGE + (255,), anchor="mm"); d.text((i.width / 2, .43 * U), "DO NOT TOUCH", font=police(.23), fill=ROUGE + (255,), anchor="mm"); fini(i, dossier, "eq_pitot", ROUGE)
