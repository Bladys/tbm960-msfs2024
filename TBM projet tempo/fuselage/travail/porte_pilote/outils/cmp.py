"""cote a cote photo / rendu : python cmp.py [suffixe] -> vues/z1..z5.jpg"""
import sys
from PIL import Image
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; V = R + "travail/porte_pilote/vues/"; suf = sys.argv[1] if len(sys.argv) > 1 else ""
A9 = Image.open(R + "recherche/portes/t980_pilote_z.jpg").convert("RGB"); B9 = Image.open(V + "v980%s.png" % suf).convert("RGB").resize(A9.size, 3)
A3 = Image.open(R + "recherche/portes/n330kt_ml_pil.jpg").convert("RGB"); B3 = Image.open(V + "v330%s.png" % suf).convert("RGB").resize(A3.size, 3)
Ah = Image.open(V + "hls_bas.jpg").convert("RGB"); Bh = Image.open(V + "vhls%s.png" % suf).convert("RGB").resize(Ah.size, 3)
def duo(a, b, c, k, s, dec=(0, 0), g=1.0):
    A = a.crop(c); B = b.crop((c[0] + dec[0], c[1] + dec[1], c[2] + dec[0], c[3] + dec[1])); A = A.resize((int(A.width * k), int(A.height * k)), 3); B = B.resize(A.size, 3)
    if g != 1: B = B.point(lambda v: int(255 * (v / 255) ** g)); A = A.point(lambda v: int(255 * (v / 255) ** g))
    o = Image.new("RGB", (A.width * 2 + 6, A.height), "red"); o.paste(A, (0, 0)); o.paste(B, (A.width + 6, 0)); o.save(V + s, quality=90)
duo(A9, B9, (30, 20, 630, 660), 1.5, "z1.jpg"); duo(A9, B9, (90, 560, 640, 1160), 1.5, "z2.jpg", g=.75)
duo(A3, B3, (0, 0, 960, 780), 1.0, "z3.jpg"); duo(A3, B3, (0, 640, 960, 1560), 1.0, "z4.jpg", g=.8); duo(Ah, Bh, (350, 330, 1350, 1250), .95, "z5.jpg", (-44, 8), g=.85)
