# aretes vives du modele (npz de coupe.py) projetees sur une photo calee
import numpy as np, sys, os
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/pointage"); os.chdir("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/pointage")
from PIL import Image, ImageDraw
from calque import proj
from surn2 import aretes
O = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_cabine/"
COL = [(0, 255, 0), (255, 60, 60), (255, 255, 0), (0, 255, 255), (255, 0, 255), (255, 160, 0), (120, 160, 255), (255, 255, 255)]
def fais(photo, npz, noms, cadre, z, f, deg=28, plus=(), nu=True, cote=False, os_=None):
    D = np.load(O + npz) if isinstance(npz, str) else npz; im = Image.open("photos/%s.jpg" % photo).convert("RGB").crop(cadre).resize((int((cadre[2] - cadre[0]) * z), int((cadre[3] - cadre[1]) * z)), 3); a = im.copy(); d = ImageDraw.Draw(im)
    for j, p in enumerate(noms):
        for n in D["noms"]:
            n = str(n)
            if not n.startswith(p): continue
            A = aretes(D["v_" + n], D["t_" + n], deg)
            if not len(A): continue
            P = (np.asarray(proj(photo, A.reshape(-1, 3)))[:, :2].reshape(-1, 2, 2) - [cadre[0], cadre[1]]) * z
            for s in P: d.line([tuple(s[0]), tuple(s[1])], fill=COL[j % len(COL)], width=1)
        d.text((4, 4 + 12 * j), p, fill=COL[j % len(COL)])
    for X, c in plus:
        P = (np.asarray(proj(photo, np.array(X, float)))[:, :2] - [cadre[0], cadre[1]]) * z; d.line([tuple(p) for p in P], fill=c, width=2)
    if nu: R = Image.new("RGB", (im.width * (2 if cote else 1), im.height * (1 if cote else 2))); R.paste(im, (0, 0)); R.paste(a, (im.width, 0) if cote else (0, im.height)); im = R
    im.save(O + f, quality=91); print(f, im.size)
if __name__ == "__main__":
    fais("n960dh", "m_base_ouvert.npz", ["PC_REBORD", "PC_POUTRE", "PC_JUPE", "PC_CROCHET", "PC_TOLE", "PC_BOSSE"], (2560, 930, 2760, 1060), 7, "e1.jpg")
    fais("fhahf651", "m_base_ouvert.npz", ["PC_REBORD", "PC_POUTRE", "PC_JUPE", "PC_CROCHET", "PC_TOLE", "PC_BOSSE"], (2420, 760, 2620, 890), 7, "e2.jpg")
