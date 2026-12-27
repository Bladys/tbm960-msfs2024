# -*- coding: utf-8 -*-
"""Vues superposees : avion visible en gris, volumes de collision en couleur avec leurs aretes.
Rouge : silhouette de l'avion sans volume ; bleu vif : volume hors de la silhouette. Lit les copies faites par ajoute.py."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ICI, "outils"), "H:/TBM 980/TBM 960/TBM projet tempo/allege"]
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from gltf_np import Modele, trs
from vue import prof, VUES
ESSAI = os.path.join(ICI, "essai"); AXE = trs((-.0057153, -.0019062, -.0001663), (.00872355, -.02617595, .00022843, .99961926))
FERME = {"TBM960_HELICE": dict(PROPELLER_PITCH=.13), "TBM960_TRAIN": dict(TRAIN_AVANT=11.24), "TBM960_TRAIN_GAUCHE": dict(TRAIN_PRINCIPAL_G=0, AMORTISSEUR_PRINCIPAL_G=1.3336), "TBM960_TRAIN_DROIT": dict(TRAIN_PRINCIPAL_D=0, AMORTISSEUR_PRINCIPAL_D=1.3336), "TBM960_GROUPE_PARC": dict(GPU_APPROCHE=6)}
OUVERT = {**FERME, "TBM960_FUSELAGE": dict(PORTE_CABINE=6.67, PORTE_PILOTE=5.33, PORTE_COFFRE=3.33, ISSUE_SECOURS=4), "TBM960_CAPOT": dict(CAPOT_PORTE_G=3.33, CAPOT_PORTE_D=3.33), "TBM960_GROUPE_PARC": dict(GPU_APPROCHE=6, GPU_PORTE=3.33)}
AVION = ("TBM960_FUSELAGE", "TBM960_CAPOT", "TBM960_MOTEUR", "TBM960_HELICE", "TBM960_TRAIN", "TBM960_TRAIN_GAUCHE", "TBM960_TRAIN_DROIT", "TBM960_AILE_GAUCHE", "TBM960_AILE_DROITE")
CACHES = ("GPU_CABLE", "CABLE_CABLE", "CABLE_PP", "CABLE_FIXE", "CHAINE_CABLE", "FICHE", "PROP_ROTATION", "CONE_OMBRE", "ROUE_FLOUE", "ECRAN_")
COUL = np.array([[230, 120, 40], [40, 140, 220], [60, 170, 80], [190, 70, 170], [220, 180, 30], [30, 170, 170], [170, 110, 60], [120, 100, 220], [230, 90, 110], [120, 160, 40]])


def assemble(modeles, poses, niveau=0, dossier=ESSAI):
    """Rend (triangles visibles, noms), (triangles des volumes, noms), en pouces, repere H."""
    S = []
    for coll in (0, 1): S.append(([], [], []))
    for mo in modeles:
        d = dossier if mo != "TBM960_MOTEUR" else "H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/model"; m = Modele("%s/%s_LOD%d.gltf" % (d, mo, niveau)); t = poses.get(mo); an = {a["name"] for a in m.j.get("animations", [])}; t = {k: v for k, v in (t or {}).items() if k in an}
        for n, c, ma, X, I in m.morceaux(t, AXE if mo == "TBM960_HELICE" else None):
            if any(n == "TBM960_COL_PORTE_" + q and t.get("CAPOT_PORTE_" + q, 0) > 0 for q in "GD") and mo == "TBM960_CAPOT": continue      # condition d'affichage : volume absent des que la porte s'ouvre
            e = ma.get("extensions", {}); k = 1 if "Collision" in e.get("ASOBO_tags", {}).get("tags", []) else 0
            if k == 0 and ("ASOBO_material_invisible" in e or any(n.startswith(q) for q in CACHES)): continue
            T, N, L = S[k]; T.append(X[I] / .0254); N.append(np.full(len(I), len(L))); L.append((mo, n))
    return [(np.concatenate(T), np.concatenate(N), L) if T else (np.zeros((0, 3, 3)), np.zeros(0, int), L) for T, N, L in S]


def fond(P, v, c, demi, W, H):
    d, t = prof(P.reshape(-1, 9), v, c, demi, W, H, True); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    dire, haut = VUES[v] if isinstance(v, str) else v; l = np.asarray(haut, float) * .5 - np.asarray(dire, float) * .8 + np.cross(dire, haut) * .3; l /= np.linalg.norm(l)
    g = 150 + 90 * np.abs(n @ l); I = np.where(t >= 0, g[np.maximum(t, 0)], 255); return np.repeat(I[..., None], 3, 2), t >= 0, d


def vue(sortie, modeles, poses, v, c, demi, W, H, titre="", alpha=.42, niveau=0, dossier=ESSAI, pas=20):
    (P, N, L), (K, M, LK) = assemble(modeles, poses, niveau, dossier); I, a, da = fond(P, v, c, demi, W, H); d, t = prof(K.reshape(-1, 9), v, c, demi, W, H, True); b = t >= 0
    noms = sorted({x[1] for x in LK}); co = np.array([COUL[noms.index(x[1]) % len(COUL)] for x in LK]); n = np.cross(K[:, 1] - K[:, 0], K[:, 2] - K[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    dire = np.asarray(VUES[v][0] if isinstance(v, str) else v[0], float); q = .55 + .45 * np.abs(n @ dire); F = co[M[np.maximum(t, 0)]] * q[np.maximum(t, 0)][..., None]
    J = I.copy(); J[b] = (1 - alpha) * I[b] + alpha * F[b]; J[a & ~b] = .45 * I[a & ~b] + .55 * np.array([255, 40, 40]); J[b & ~a] = .5 * F[b & ~a] + .5 * np.array([40, 90, 255])
    e = np.zeros_like(b); e[:, 1:] |= t[:, 1:] != t[:, :-1]; e[1:] |= t[1:] != t[:-1]; J[e] = .35 * J[e]
    im = Image.fromarray(J.clip(0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im); f = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 15); dr.text((8, 5), titre, fill="#000", font=f)
    e = H / 2 / demi; dr.line([W - 20 - 39.37 * e, H - 16, W - 20, H - 16], fill="#000", width=3); dr.text((W - 20 - 39.37 * e, H - 37), "1 m", fill="#000", font=f)
    if sortie: im.save(sortie)
    return im, dict(sans_volume=int((a & ~b).sum()), hors_silhouette=int((b & ~a).sum()), avion=int(a.sum()), po_par_pixel=1 / e)


PLANCHES = {   # nom : modeles, pose, vue, centre, demi-hauteur (pouces), largeur, hauteur, niveau de detail, titre
    "cote_gauche": (AVION, FERME, "gauche", (0, 25, -190), 85, 1900, 700, 0, "Vue de gauche, portes ferm\u00e9es, train sorti"),
    "cote_droit": (AVION, FERME, "droite", (0, 25, -190), 85, 1900, 700, 0, "Vue de droite"),
    "dessus": (AVION, FERME, "dessus", (0, 0, -190), 225, 1400, 1150, 0, "Vue de dessus"),
    "face": (AVION, FERME, "face", (0, 25, -190), 85, 1900, 640, 0, "Vue de face"),
    "ouvert_gauche": (AVION + ("TBM960_GROUPE_PARC",), OUVERT, "gauche", (0, 12, -110), 78, 1500, 800, 0, "Vue de gauche, tout ouvert, groupe de parc arriv\u00e9"),
    "ouvert_trois_quarts": (AVION + ("TBM960_GROUPE_PARC",), OUVERT, ((-.62, -.38, .69), (0, 1, 0)), (60, 5, -170), 150, 1600, 1000, 0, "Arri\u00e8re gauche, tout ouvert, groupe de parc arriv\u00e9"),
    "loin_dessus": (AVION, FERME, "dessus", (0, 0, -190), 225, 1400, 1150, 4, "Vue de dessus, dernier niveau de d\u00e9tail (LOD4)")}


if __name__ == "__main__":
    D = os.path.join(ICI, "images"); os.makedirs(D, exist_ok=True)
    for n in sys.argv[1:] or PLANCHES:
        m, p, v, c, d, w, h, niv, t = PLANCHES[n]; q = vue(os.path.join(D, n + ".png"), m, p, v, c, d, w, h, t, niveau=niv)[1]
        print("%-20s avion sans volume %5.2f %% de la silhouette, volume hors silhouette %5.2f %% ; %.2f cm par pixel" % (n, 100 * q["sans_volume"] / q["avion"], 100 * q["hors_silhouette"] / q["avion"], q["po_par_pixel"] * 2.54), flush=True)
