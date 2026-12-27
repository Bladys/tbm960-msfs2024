import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from essai_detail import *
DN2, DC2 = (np.asarray(Image.open(O + "detail_cuir3_%s.png" % q)) for q in ("NORM", "COMP"))
c = Image.open(T + "pause_2412/retour_2512/cible_10_qualite_des_sieges.png").convert("RGB"); b = (300, 300, 700, 520); g = lambda v: min(255, int(255 * (v / 255) ** .6)); L = []
for t, f in ((noir, "noir"), (None, "beige")):
    for e in (0, .5, 1.):
        im, _, _ = rend(S, K, 1247, 871, None, x2=2, teinte=t, force=.25 if t else .6, detail=(lambda s: dict(norm=DN2, comp=DC2, uvscale=UVS, scale=e, masque=cuir)) if e else None); print(f, e, {k: round(contraste(im, z), 1) for k, z in Z.items()}); L.append(("%s, %s" % (f, "sans carte de detail (aujourd'hui)" if not e else "avec, relief %.1f" % e), im.crop(b).point(g) if f == "noir" else im.crop(b)))
cote(L[:3] + [("cible", c.crop((420, 330, 820, 550)).point(g))], O + "essai_detail3_noir.png", 330); cote(L[3:], O + "essai_detail3_beige.png", 330)
