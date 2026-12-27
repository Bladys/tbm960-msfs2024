import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
from PIL import ImageDraw
O = MOI + "images/"; S = charge(["COCKPIT"], scene.FERME, lambda n, m: n.startswith(("SIE_", "COCKPIT_SIEGES")))
def noir(s, c):
    l = c @ np.array((.2126, .7152, .0722)); g = np.clip((l - .22) / .12, 0, 1)[:, None] * (c.max(1) - c.min(1) < .45)[:, None]; return c * (1 - g) + g * (c / .68) * np.array((.013, .0155, .020))
K = regarde((1.38, .13, -3.36), (.53, -.16, -3.41), .235)
a, _, _ = rend(S, K, 1247, 871, O + "nous_siege_noir.png", x2=2, teinte=noir, force=.25)
b = Image.open(T + "pause_2412/retour_2512/cible_10_qualite_des_sieges.png").convert("RGB")
def cote(L, f, h=560, cl=None):
    I = []
    for n, im in L:
        im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS); im = im.point(cl) if cl else im; D = ImageDraw.Draw(im); D.rectangle((0, 0, 8 + 6.2 * len(n), 16), fill=(0, 0, 0)); D.text((4, 3), n, fill=(255, 220, 0)); I.append(im)
    P = Image.new("RGB", (sum(i.width for i in I) + 6 * (len(I) - 1), h), (255, 255, 255)); x = 0
    for i in I: P.paste(i, (x, 0)); x += i.width + 6
    P.save(f); print(f, P.size)
cote([("NOUS, siege du poste teinte en noir (memes cartes)", a), ("CIBLE (image de la personne)", b)], O + "comp_siege_noir_cible.png", 560, lambda v: min(255, int(255 * (v / 255) ** .7)))
# gros plans a l'echelle reelle des pixels
cote([("NOUS x2.5 : bourrelet", a.crop((330, 330, 650, 520)).resize((800, 475), Image.LANCZOS)), ("CIBLE x2.5 : bourrelet", b.crop((400, 340, 720, 530)).resize((800, 475), Image.LANCZOS))], O + "comp_grain_noir_cible.png", 475, lambda v: min(255, int(255 * (v / 255) ** .55)))
