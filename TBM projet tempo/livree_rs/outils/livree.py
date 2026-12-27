# -*- coding: utf-8 -*-
"""Assemble la livree Raystudio N530VX dans sortie/Raystudio_N530VX a partir de Noir_Integral. Arguments : etapes a refaire (copie flancs aile etiquettes fleches helice cfg marges), toutes par defaut ; « marges » se refait apres toute autre etape."""
import os, shutil, sys, time
import numpy as np
from PIL import Image
import avion as A, rendu as R, decor as D, peintre as P, noircir as Z

Image.MAX_IMAGE_PIXELS = None
SORTIE = A.RAC + "/sortie/Raystudio_N530VX"; TEX = SORTIE + "/texture"; SRC = os.path.dirname(R.NOIR)
LIN = D.lin(np.arange(256)).astype(np.float32)


def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - .055) * 255


def ouvre(nom): return np.array(Image.open(R.NOIR + "/" + nom))


def ecrit(nom, x):
    s = Image.open(R.NOIR + "/" + nom); i = Image.fromarray(x); assert i.mode == s.mode and i.size == s.size, (nom, i.mode, s.mode); i.save(TEX + "/" + nom, optimize=False, compress_level=9)


def copie():
    os.makedirs(TEX, exist_ok=True)
    for f in sorted(os.listdir(R.NOIR)):
        if not os.path.isdir(R.NOIR + "/" + f): shutil.copyfile(R.NOIR + "/" + f, TEX + "/" + f)
    print("copie :", len(os.listdir(TEX)), "fichiers", flush=True)


def satine(a, c):
    """vrai la ou la base est la peinture noire satinee : ni metal, ni joint de caoutchouc, ni piece claire"""
    n, f = a.shape[0], a.shape[0] // c.shape[0]; C2 = c if f == 1 else np.repeat(np.repeat(c, f, 0), f, 1); h = a.max(2); return (h < 45) & (C2[..., 2] < 40) & (C2[..., 1] > 60) & (C2[..., 1] < 100)


def marge_ok(C, ok):
    """hors des ilots, le droit de peindre est celui du texel d'ilot le plus proche : la marge prolonge toujours la peinture du bord, quelle que soit la teinte de marge de la base"""
    K = Z.etend(np.where(C >= 0, C * 2 + ok, -1).astype(np.int32), P.MARGE); return np.where(C >= 0, ok, (K >= 0) & (K & 1 == 1))


def pose(a, blanc, rouge, ok):
    """melange lineaire du decor sur la base a (uint8), la ou ok"""
    yy, xx = np.nonzero(((blanc > 0) | (rouge > 0)) & ok); w, r = blanc[yy, xx].astype(np.float32)[:, None] / 255, rouge[yy, xx].astype(np.float32)[:, None] / 255; b = LIN[a[yy, xx]]; o = b * np.clip(1 - w - r, 0, 1) + w * D.lin(D.BLANC).astype(np.float32) + r * D.lin(D.ROUGE).astype(np.float32); a[yy, xx] = np.round(srgb(o)).astype(np.uint8); return len(yy)


def flancs(noms=P.FLANCS):
    FL = [q for q in sys.argv[1:] if q.endswith(".png")]
    M = P.K.lit()
    for alb in [q for q in noms if q in FL or not FL]:
        t0 = time.time(); a = ouvre(alb); com = alb.replace("ALBD", "COMP"); c = ouvre(com); k = 0
        ok = satine(a, c); T, N, UV, g = P.triangles(alb)                                  # releve AVANT le noircissement : les antennes VOR, blanches a l'origine, deviennent noires sans recevoir le decor
        if alb == "TBM960_EMPENNAGE_ALBD.png": k = Z.peinture(a, c, Z.choix(alb, P.lot()), gmax=110) + Z.grille(a, c, P.lot()); ecrit(com, c)
        B, Rr, C, E, cote, bon = P.couvre(T, N, UV, 4096, M, alb); ok = marge_ok(C, ok); n = pose(a, B, Rr, ok); ecrit(alb, a); print("   %d texels noircis, %d texels de decor poses, %.0f s" % (k, n, time.time() - t0), flush=True); del a, c, B, Rr, C, E, ok


def aile(quoi=("TBM960_AILE_ALBD.png", "TBM960_VOILURE_ALBD.png")):
    L = A.complet(modules=("TBM960_AILE_GAUCHE", "TBM960_TRAIN_GAUCHE"), garde=lambda a, b, c, d: d in quoi)
    for alb in quoi:
        t0 = time.time(); a = ouvre(alb); com = alb.replace("ALBD", "COMP"); c = ouvre(com); k = Z.peinture(a, c, Z.choix(alb, L)); ecrit(com, c)
        if alb == "TBM960_AILE_ALBD.png" and os.path.exists(A.ICI + "/ailette.py"): import ailette; ailette.peint(a, c, L)
        if alb == "TBM960_AILE_ALBD.png": import antiderapant; antiderapant.peint(a, c)
        ecrit(alb, a); print("%s : %d texels noircis, %.0f s" % (alb, k, time.time() - t0), flush=True)


CFG = """; Livree facultative « Raystudio N530VX » : tout noir satine, deux bandes rouges, RAYSTUDIO sur le capot, R et N530VX sur la derive, liseres d'ailettes
; Decor peint dans les textures d'apres le dossier du proprietaire (Raystudio TBM960 Black Edition). Rouge 212, 8, 37

[Version]
major = 1
minor = 1

[General]
name = "Raystudio N530VX"

[Panel_DynamicParameters]
; [D] N530VX est peint dans la texture : les deux films d'immatriculation automatique sont transparents, celui de la derive est aussi reduit
param.0 = "TBM960_IMMAT_COULEUR,transparent"
param.1 = "TBM960_IMMAT_DERIVE_COULEUR,transparent"
param.2 = "TBM960_IMMAT_DERIVE_ECHELLE,0.001"

[FLTSIM.0]
; [D] remplace atc_id de l'aircraft.cfg : indicatif radio de cette livree ; le joueur peut le changer dans les menus
atc_id = "N530VX"

[Specialization]
; [D] vide : aucune restriction
dressing_codes = ""
"""


def cfg():
    b = open(SRC + "/livery.cfg", "rb").read(); fin = b"\r\n" if b"\r\n" in b else b"\n"; bom = b[:3] == b"\xef\xbb\xbf"; d = CFG.encode("utf-8").replace(b"\n", fin); open(SORTIE + "/livery.cfg", "wb").write((b"\xef\xbb\xbf" if bom else b"") + d); print("livery.cfg ecrit, fins de ligne", fin, "BOM", bom)


def fleches():
    """ETIQUETTES : les deux petites fleches jaunes du joint capot / fuselage (a -74, y 3,6) tombent dans le mot RAYSTUDIO ; leurs deux cases, utilisees une seule fois chacune, deviennent transparentes"""
    nom = "TBM960_ETIQUETTES_ALBD.png"; x = ouvre(nom); L = A.complet(modules=("TBM960_CAPOT", "TBM960_FUSELAGE", "TBM960_TRAIN"), garde=lambda a, b, c, d: d == nom); c = L.P.mean(1); z = (np.abs(c[:, 2] + 74.15) < .5) & (np.abs(c[:, 1] - 3.6) < .6) & (np.abs(c[:, 0]) > 18); n = x.shape[0]; assert z.sum() == 24, z.sum()
    for s in (1, -1):
        m = z & (c[:, 0] * s > 0); lo, hi = np.floor(L.UV[m].min((0, 1)) * n).astype(int), np.ceil(L.UV[m].max((0, 1)) * n).astype(int); q = L.UV[~m] * n; assert not ((q.max(1) > lo).all(1) & (q.min(1) < hi).all(1)).any(), "case partagee"; w = x[lo[1]:hi[1], lo[0]:hi[0]]; print("   fleche %s : case %s-%s, %d texels" % ("gauche" if s > 0 else "droite", lo, hi, (w[..., 3] > 0).sum())); w[..., 3] = 0
    ecrit(nom, x)


def helice():
    import pales
    nom, com = "TBM960_HELICE_ALBD.png", "TBM960_HELICE_COMP.png"; a, c = ouvre(nom), ouvre(com); pales.peint(a, c); ecrit(nom, a); ecrit(com, c); print("helice faite", flush=True)


def etiquettes():
    """AILE_ETIQUETTES : les logos « TBM » (blanc) et « 960 » (rouge) des ailettes deviennent transparents ; les autres etiquettes ne changent pas"""
    nom = "TBM960_AILE_ETIQUETTES_ALBD.png"; x = ouvre(nom); f = x.shape[0] / 1000.; L = A.complet(modules=("TBM960_AILE_GAUCHE", "TBM960_AILE_DROITE"), garde=lambda a, b, c, d: d == nom); c = L.P.mean(1); z = (np.abs(c[:, 0]) > 246) & (c[:, 1] > 9); U_ = L.UV[z] * x.shape[0]; lo, hi = np.floor(U_.min((0, 1))).astype(int), np.ceil(U_.max((0, 1))).astype(int); print("etiquettes d'ailette : %d triangles, fenetre %s-%s" % (z.sum(), lo, hi))
    q = L.UV[~z] * x.shape[0]; recouvre = ((q.max(1) > lo).all(1) & (q.min(1) < hi).all(1)).sum(); assert recouvre == 0, "une autre etiquette est dans la fenetre"
    d = 6; w = x[max(lo[1] - d, 0):hi[1] + d, max(lo[0] - d, 0):hi[0] + d]; vus = int((w[..., 3] > 0).sum()); w[..., 3] = 0; ecrit(nom, x); print("   %d texels rendus transparents" % vus, flush=True)


if __name__ == "__main__":
    e = sys.argv[1:] or ["copie", "flancs", "aile", "etiquettes", "fleches", "helice", "cfg", "marges"]
    if "copie" in e: copie()
    if "flancs" in e: flancs()
    if "aile" in e: aile()
    if "etiquettes" in e: etiquettes()
    if "fleches" in e: fleches()
    if "helice" in e: helice()
    if "cfg" in e: cfg()
    if "marges" in e:                                                                       # toujours en dernier : accorde les marges aux bords des ilots, couleur et matiere
        import marges
        for so, l in (("ALBD", marges.COULEUR), ("COMP", marges.MATIERE)):
            for t in l: marges.passe(t, so, True)
