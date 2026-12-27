# -*- coding: utf-8 -*-
"""Planche avant / apres : memes modeles, memes cameras, memes rayons ; seules les images changent. Avant : une livree posee dans le projet (par defaut RAYSTUDIO_N530VX) ; apres : sortie/.
avant_apres.py <image de sortie .jpg> [avant=<dossier de textures>] [vue ...]   vues : gauche droite dessus queue porte volets avant radar
Ecrit aussi, par vue, la part des pixels qui different de plus de 6 sur 255 et le plus grand ecart. Calcul sur le processeur, sans Blender."""
import os, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import avion as A, rendu as R

FOND = (.955, .955, .955); W0 = 1500
PORTE = {"PORTE_CABINE": 99., "PORTE_PILOTE": 99., "PORTE_COFFRE": 99.}
VUES = {  # nom : (titre, camera, hauteur, soleil, pieces mobiles)
    "gauche": ("profil gauche", lambda W, H: R.ortho(True, (22, -188), 462, W, H), 560, (.75, .60, .45), None),
    "droite": ("profil droit", lambda W, H: R.ortho(False, (22, -188), 462, W, H), 560, (-.75, .60, .45), None),
    "dessus": ("dessus", lambda W, H: R.cam((0, 700, -188), (0, 0, -188.01), -240, haut=(0, 0, 1)), 1360, (.35, .85, .35), None),
    "queue": ("queue", lambda W, H: R.cam((330, 150, -560), (0, 45, -345), .15), 940, (.75, .60, -.25), None),
    "porte": ("portes ouvertes", lambda W, H: R.cam((330, 60, -40), (24, 0, -185), .20), 940, (.75, .60, .45), "portes"),
    "seuil": ("bas de la porte cabine ouverte", lambda W, H: R.cam((190, 10, -130), (26, -18, -204), .16), 940, (.75, .60, .45), "portes"),
    "volets": ("volets sortis, de l'arriere", lambda W, H: R.cam((190, -10, -420), (120, -10, -170), .20), 760, (.55, .60, -.75), "volets"),
    "avant": ("trois quarts avant", lambda W, H: R.cam((420, 110, 330), (10, 16, -165), .27), 800, (.75, .60, .45), None),
}


def temps(quoi):
    if quoi == "portes":
        m = "TBM960_PORTES" if "TBM960_PORTES" in A.FUS else "TBM960_FUSELAGE"; an = {a["name"] for a in A.Modele(os.path.join(A.MODELES, m + "_LOD0.gltf")).j.get("animations", [])}; return {m: {k: t for k, t in PORTE.items() if k in an}}
    if quoi == "volets":
        o = {}
        for m in ("TBM960_AILE_GAUCHE", "TBM960_AILE_DROITE"): o[m] = {a["name"]: 99. for a in A.Modele(os.path.join(A.MODELES, m + "_LOD0.gltf")).j.get("animations", []) if "VOLET" in a["name"] or "FLAP" in a["name"]}
        print("   animations des volets :", o); return o


def main():
    q = sys.argv[1:]; but = q.pop(0); av = next((a[6:] for a in q if a.startswith("avant=")), A.TEXTURES + ".RAYSTUDIO_N530VX"); vues = [v for v in q if v in VUES] or list(VUES); police = ImageFont.truetype("arial.ttf", 26); lignes, cle, S = [], "rien", None; t0 = time.time()
    for v in sorted(vues, key=lambda v: str(VUES[v][4])):
        titre, cam, H, so, mob = VUES[v]
        if S is None or mob != cle:
            if S: S.ferme()
            A.attends(1.8, v); L = A.complet(temps=temps(mob), garde=A.dehors if mob is None else (lambda m, n, ma, al: not n.startswith(("GPU_CABLE", "ROUE_FLOUE", "ROUE_COLLISION")) and "ZONE_DE_CLIC" not in ma)); S = R.Scene(L, nom="avap"); cle = mob
        K = cam(W0, H); ims, X = [], None
        for d in (av, R.SORTIE): A.attends(1.2, v); im, X = R.rendu(S, K, W0, H, R.Tex([d, R.TEX]), fond=FOND, soleil=so, passes=X); ims.append(im)
        e = np.abs(ims[0].astype(int) - ims[1]).max(2); p = X[0][0] >= 0; print("%-10s %.0f s ; avion %d pixels, differents (> 6) %.3f %%, ecart maximal %d" % (v, time.time() - t0, p.sum(), 100 * (e[p] > 6).mean(), e[p].max()), flush=True)
        b = Image.new("RGB", (2 * W0 + 20, H + 40), "white"); b.paste(Image.fromarray(ims[0]), (0, 40)); b.paste(Image.fromarray(ims[1]), (W0 + 20, 40)); g = ImageDraw.Draw(b); g.text((10, 5), "AVANT, " + titre, fill="black", font=police); g.text((W0 + 30, 5), "APRES, " + titre, fill="black", font=police); b.save(A.TRAVAIL + "/avap_%s.png" % v); lignes.append((vues.index(v), b))
    S.ferme(); l = [b for _, b in sorted(lignes, key=lambda k: k[0])]; o = Image.new("RGB", (2 * W0 + 20, sum(b.size[1] for b in l)), "white"); y = 0
    for b in l: o.paste(b, (0, y)); y += b.size[1]
    os.makedirs(os.path.dirname(os.path.abspath(but)), exist_ok=True); o.save(but, quality=90); print("ecrit", but)


if __name__ == "__main__": main()
