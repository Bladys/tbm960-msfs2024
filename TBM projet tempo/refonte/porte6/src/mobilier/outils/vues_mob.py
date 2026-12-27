# -*- coding: utf-8 -*-
"""Vues du mobilier de cabine, hors jeu.   python vues_mob.py <avant|apres> <mode : jeu,zebre,facette,dos,piece,maille> <nom> [<nom> ...]      images : refonte/porte6/img/mobilier/<etat>_<nom>_<mode>.jpg
avant : modele monte (cockpit_d/integration/final) ; apres : CABINE et PORTES de l'atelier du mobilier, le reste du modele monte."""
import sys, os, time, numpy as np
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; FIN = T + "cockpit_d/integration/final/projet/"; AT = T + "refonte/porte6/atelier_mobilier/fus/projet/"; SOR = T + "refonte/porte6/img/mobilier/"
sys.path.insert(0, T + "refonte/exterieur/travail"); ETAT, MODES, NOMS = sys.argv[1], sys.argv[2].split(","), sys.argv[3:]; sys.argv = sys.argv[:1]
import rendu
from rendu import Scene, rend, regarde
W = dict(
    c03=((-.08, .62, -5.05), (.32, .02, -5.85), .55), c05=((.0, .60, -5.15), (.28, .0, -4.25), .55), c06=((.05, .55, -4.75), (-.45, .02, -3.95), .6), c08=((.0, .70, -4.45), (.0, -.40, -5.25), .6), c09=((.0, .62, -5.55), (.0, .15, -6.7), .6),
    c12=((.06, .48, -5.50), (.25, -.08, -5.95), .3), c13=((.02, .58, -5.40), (.42, .30, -6.0), .35), f1=((.06, .28, -4.75), (.0, -.40, -5.05), .3), pc=((-.30, .60, -5.05), (.62, -.10, -5.35), .55), a1=((.02, .72, -5.20), (.02, -.05, -5.85), .45),
    c01=((.0, .66, -3.85), (.0, .12, -5.3), .65), bret=((.05, .40, -5.35), (.38, .18, -5.95), .32), esc=((-.05, .35, -5.10), (.70, -.12, -5.35), .42),
    # siege arriere gauche seul
    z_haut=((.20, .34, -5.36), (.27, .22, -5.96), .42), z_bas=((.20, .20, -5.42), (.27, .06, -5.90), .36), z_jonction=((.16, .34, -5.52), (.40, -.07, -5.98), .3), z_accoudoir=((-.05, .30, -5.40), (.06, .05, -5.92), .3), sg=((-.10, .55, -5.05), (.25, .06, -5.92), .33))
def charge(modules, etat):
    L = []
    for m in modules:
        d = AT if etat == "apres" and m in ("CABINE", "PORTES") and os.path.exists(AT + "model/TBM960_%s_LOD0.gltf" % m) else FIN; L.append((m, d))
    return L
def scene_de(L):
    S = None
    for d in sorted({d for _, d in L}):
        rendu.PROJET = d if d == FIN else FIN; s = Scene([m for m, e in L if e == d], {}, livree=None, niveau=0, dossier=d + "model", q=2048)
        for p in s.pieces: p["neuf"] = d == AT
        if S is None: S = s
        else:
            k, n = len(S.pieces), len(S.P)
            for p in s.pieces: p["deb"] += n
            S.pieces += s.pieces; s.M = s.M + k
            for c in "P N U M C A G det TA TB dens".split(): setattr(S, c, np.concatenate([getattr(S, c), getattr(s, c)]))
    return S
def forme(S, mods):
    """remplace, dans la scene du modele monte, les pieces d'un module par sa forme neuve, non peinte : matieres du siege, des meubles ou de l'escalier ; bandes avec leurs images"""
    import json
    c = S.P.mean(1); ote = np.zeros(len(S.M), bool); B = np.array([p["mat"] for p in S.pieces], object)[S.M]; md = np.array([p["module"] for p in S.pieces], object)[S.M]; no = np.array([p["noeud"] for p in S.pieces], object)[S.M]
    if "sieges" in mods: ote |= (md == "CABINE") & np.array(["SIEGES" in b for b in B]); s_ = (md == "CABINE") & np.array(["BANDES" in b for b in B]) & (np.abs(c[:, 0]) > .05) & (np.abs(c[:, 0]) < .56) & (c[:, 1] < .55) & (((c[:, 2] > -5.0) & (c[:, 2] < -4.0)) | ((c[:, 2] < -5.38) & (c[:, 2] > -6.12))) & (c[:, 1] > -.38); ote |= s_
    if "cabine_meubles" in mods: ote |= (md == "CABINE") & np.array(["MEUBLES" in b or "MOQUETTE" in b for b in B])
    if "escalier" in mods: ote |= np.array([n.startswith(("ESCALIER", "ESC_")) for n in no])
    g = ~ote
    for k in "P N U M C A G det TA TB dens".split(): setattr(S, k, getattr(S, k)[g])
    for m in mods:
        Z = np.load(T + "refonte/porte6/atelier_mobilier/fus/forme_%s.npz" % m); K = json.loads(str(Z["K"])); n0 = len(S.pieces); im = dict(R="BANDES", U="BANDES", M="MOQUETTE", X="CARBONE")
        for k in K: n_ = im.get(k["planche"]); q = lambda e: "TBM960_%s_%s.png" % (n_, e) if n_ else None; S.pieces.append(dict(module=m, noeud=k["noeud"], mat=k["mat"], alb=q("ALBD"), comp=q("COMP"), norm=q("NORM"), fac=np.array([*( (1, 1, 1) if n_ else k["coul"]), 1.0]), me=1 if n_ else k["met"], ru=1 if n_ else k["rug"], deux=False, masque=False, cat=1 if k["planche"] == "U" else 0, deb=0, n=0))
        P = Z["P"].astype(float); U = Z["U"].astype(float).copy(); pl = np.array([k["planche"] for k in K])[Z["I"]]; ta = json.load(open(T + "refonte/avion/src/fuselage/matieres.json")) ; U[:, :, 1] = 1 - U[:, :, 1]
        for l, n_ in (("M", "MOQUETTE"), ("X", "CARBONE")): U[pl == l] *= 25.4 / ta[n_]["cote_mm"]
        e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; x = np.cross(e1, e2); l = np.linalg.norm(x, axis=1); d1, d2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; r = 1 / np.where(np.abs(det) < 1e-14, 1e-14, det); aj = dict(P=P, N=Z["N"].astype(float), U=U, M=Z["I"] + n0, C=np.array([1 if k["planche"] == "U" else 0 for k in K], np.uint8)[Z["I"]], A=l / 2, G=x / (l[:, None] + 1e-20), det=det, TA=(e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) * r[:, None], TB=(e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) * r[:, None], dens=np.sqrt(np.abs(det) / 2 / np.maximum(l / 2, 1e-14)))
        for k, v in aj.items(): setattr(S, k, np.concatenate([getattr(S, k), v]))
    return S
if __name__ == "__main__":
    t0 = time.time(); seuls = all(n.startswith(("z_", "sg")) for n in NOMS); mods = ["CABINE"] if seuls else ["FUSELAGE", "EMPENNAGE", "PORTES", "CABINE", "CAPOT", "COCKPIT", "TABLETTE"]; S = scene_de(charge(mods, ETAT))
    if ETAT == "apres":                                    # les images de l'atelier passent avant celles du projet monte
        pyr0 = rendu.pyramide
        def pyramide(u, livree, q, _c={}):
            u = os.path.basename(u.replace("\\", "/"))
            if os.path.exists(AT + "texture/" + u): rendu.PROJET = AT
            r = pyr0(u, livree, q); rendu.PROJET = FIN; return r
        rendu.pyramide = pyramide
    if ETAT == "apres":                                    # comme cabine.py de l'integration : l'ancien poste simple, devant la jonction, n'est pas dans l'avion monte
        c_ = S.P.mean(1); md = np.array([p["module"] for p in S.pieces], object)[S.M]; g = ~((md == "CABINE") & ((c_[:, 2] > -152.4 * .0254) | ((c_[:, 2] > -168.4 * .0254) & (c_[:, 1] > 27.6 * .0254)) | ((c_[:, 2] > -4.02) & (np.abs(c_[:, 0]) < .62) & (c_[:, 1] < .60) & (c_[:, 1] > -.385))))
        for k in "P N U M C A G det TA TB dens".split(): setattr(S, k, getattr(S, k)[g])
    if ETAT.startswith("forme"): S = forme(S, ETAT.split(":")[1].split(",")); ETAT = "forme"
    print("pieces", len(S.pieces), len(S.P), "%.0f s" % (time.time() - t0), flush=True); c = S.P.mean(1); mat = lambda *k: np.array([any(x in p["mat"] for x in k) for p in S.pieces])[S.M]
    for n in NOMS:
        o, t, f = W[n]; k = {}
        if n in ("z_jonction", "sg"): k = dict(choix=(mat("SIEGES", "BANDES", "COUTURES") | np.array([p["module"] == "sieges" for p in S.pieces])[S.M]) & (c[:, 0] > 0) & (c[:, 2] < -5.3), etiquettes=n == "sg", verres=False)
        if n == "z_accoudoir": k = dict(choix=(mat("SIEGES") | np.array([p["module"] == "sieges" for p in S.pieces])[S.M]) & (np.abs(c[:, 0]) < .2) & (c[:, 2] < -5.3), etiquettes=False, verres=False)
        for m in MODES:
            if m != "jeu": k = dict(k, etiquettes=False, verres=False)
            rend(S, regarde(o, t, f), 1200, 800, SOR + "%s_%s_%s.jpg" % (ETAT, n, m), soleil=(.5, .8, -.2) if not n.startswith(("z", "sg")) else (.5, .6, .5), mode=m, **k); print(n, m, "%.0f s" % (time.time() - t0), flush=True)
