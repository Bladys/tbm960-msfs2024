exec(open("camb3.py", encoding="utf-8").read())
from PIL import Image, ImageDraw
print("focale 24x36 :", round(np.exp(p[6]) * 36 / 1500, 1), "mm ; chrome visible", round(196 - 1e3 * p[7]), "mm")
T("porte basse, coin bas avant", (2.1006, -1.3723 + s, -3.8623), (1077, 876))
# contours projetes des deux portes sur la photo
im = Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/photos/daher_trappe_basse_b.jpg").convert("RGB"); dr = ImageDraw.Draw(im)
from composantes import composantes
K = composantes("TRAIN_GAUCHE", dict(AMORTISSEUR_PRINCIPAL_G=1.667 * s / .1651)); 
def aretes(noeuds, mat, coul):
    for c in K:
        if c["noeud"] in noeuds and mat in c["mat"] and len(c["T"]) > 40:
            e = np.sort(np.concatenate([c["T"][:, [0, 1]], c["T"][:, [1, 2]], c["T"][:, [2, 0]]]), 1); u, n = np.unique(e, axis=0, return_counts=True); b = u[n == 1]; q = proj(p, c["V"])
            for i, j in b: dr.line([tuple(q[i]), tuple(q[j])], fill=coul, width=1)
            v = c["V"]; k = v[:, 1].argmin(); print(c["noeud"], c["mat"], len(c["T"]), "bas", v[k].round(4), "image", q[k].round(0), "aretes libres", len(b))
aretes(("PORTE_JAMBE_G_MESH", "COULISSE_G_MESH"), "VOILURE", (255, 0, 0)); aretes(("PORTE_JAMBE_G_MESH",), "TRAIN_PRINCIPAL", (0, 160, 255))
im.save(MOI + "p15_portes_sur_photo.jpg", quality=90)
