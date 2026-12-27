# -*- coding: utf-8 -*-
"""Manque-t-il une face qu'un oeil pourrait voir ? Controle du niveau 0, face par face, sans tirer d'appareils au hasard dans la cabine.
    python yeux.py <dossier des quatre modeles> [temoin=<dossier du modele complet, d'un bloc ou en quatre>] [marge=2] [etats=ferme,ouvert...] [sortie=<json>] [limite=0]
Chaque face du temoin absente des modeles juges envoie 2000 rayons ; elle manque si cinq au moins atteignent une place ou un oeil peut aller (l'exporteur en tire 4300 et la garde des le premier ; en dessous de cinq, elle ne montre qu'un filet) : vide relie a l'allee de la cabine ou au devant de la soute, a `marge` carreaux
de 1,5 cm de toute face, ou relie au ciel, a 15 cm de toute face. Portes fermees, de 10 a 100 % ouvertes, puis chaque ouvrant seul. Une face vue de dos ne cache rien, une vitre non plus. Code de sortie 1 au-dela de `limite` faces."""
import sys, os, json, time, collections
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(os.path.dirname(ICI), "avion"); sys.path.insert(0, os.path.join(A, "src")); sys.path.insert(1, os.path.join(ICI, "controle"))
import numpy as np
import vues as VU
from raster import Scene, lod, MODS, REF
FIXES = ("FUSELAGE_MESH", "EMPENNAGE_MESH", "PORTES_MESH", "CABINE_MESH"); OUVRANTS = ("PORTE_CABINE", "PORTE_PILOTE", "PORTE_COFFRE", "ISSUE_SECOURS", "TRAPPE_GPU", "TRAPPE_OXYGENE"); GOUV = ("GOUVERNE_DIRECTION", "GOUVERNE_PROFONDEUR", "COMPENSATEUR_DIRECTION", "COMPENSATEUR_PROFONDEUR")
etat = lambda f, g=.5, seul=None: dict({k: f if seul in (None, k) else 0 for k in OUVRANTS}, **{k: g for k in GOUV})
SEUIL = 5
ETATS = dict(ouvert=etat(1), ferme=etat(0), a10=etat(.1, 0), a25=etat(.25, 1), a50=etat(.5, .25), a75=etat(.75, .75), **{"seul_" + k.lower(): etat(1, .5, k) for k in OUVRANTS})
BORNE, CACHE = ("CAPOT", "MOTEUR", "POSTE", "TRAIN", "TRAIN_GAUCHE", "TRAIN_DROIT"), ("AILE_GAUCHE", "AILE_DROITE")      # le reste de l'avion : il ferme le volume ; les ailes cachent aussi la vue (sans elles, un oeil entrerait dans la carlingue par l'emplanture)


def modele(d): return [lod(m, 0, d) for m in MODS] if os.path.exists(os.path.join(d, "TBM960_PORTES_LOD0.gltf")) else [lod("FUSELAGE", 0, d)]


def absentes(r, n):
    """triangles de r introuvables dans n : memes sommets a 0,2 mm, meme sens, ou meme centre et meme aire (diagonale changee)"""
    noeud = lambda s: np.where(np.isin(s.node, FIXES), "FIXE", s.node)
    def cles(s): q = np.round(s.X / 2e-4).astype(np.int64); v = (q[:, :, 0] * 1000003 + q[:, :, 1]) * 1000003 + q[:, :, 2]; i = v.argmin(1); return np.stack([np.take_along_axis(v, ((i + k) % 3)[:, None], 1)[:, 0] for k in range(3)], 1)
    a, b = noeud(r), noeud(n); num = {x: k for k, x in enumerate(np.unique(np.r_[a, b]))}; K = np.c_[cles(r), [num[x] for x in a]]; L = np.c_[cles(n), [num[x] for x in b]]; t = np.dtype((np.void, 32)); m = ~np.isin(np.ascontiguousarray(K).view(t).ravel(), np.ascontiguousarray(L).view(t).ravel()); D = collections.defaultdict(list)
    for c, k, N in zip(np.round(n.X.mean(1) / 5e-4).astype(int).tolist(), b, n.N): D[(*c, k)].append(N)
    for i in np.nonzero(m)[0]:
        l = np.linalg.norm(r.N[i]); c = np.round(r.X[i].mean(0) / 5e-4).astype(int).tolist()
        if any(N @ r.N[i] > 0 and abs(np.linalg.norm(N) - l) < .05 * l + 1e-9 for N in D.get((*c, a[i]), ())): m[i] = False
    return m


_D = []


def decor():
    """triangles des autres modules, train sorti, au niveau 0"""
    if not _D: d = os.path.join(A, "projet", "model"); _D.extend(Scene([lod(m, 0, d) for m in L if os.path.exists(os.path.join(d, "TBM960_%s_LOD0.gltf" % m))]).X for L in (BORNE, CACHE))
    return _D


def vues(r_, fr, cible, marge=2, n=(2000, 0), fils=6, dit=print):
    """rayons de chaque triangle qui atteignent un oeil possible, dans l'etat fr"""
    s = Scene(r_, fr); B, C = decor(); Y = np.concatenate([s.X, B, C]); drap = np.r_[np.where(s.two, 1, 0) | np.where(s.blend, 2, 0) | np.where(cible, 4, 0), np.full(len(B), 34), np.full(len(C), 32)]; os_ = np.unique(np.where(np.isin(s.node, FIXES), "FIXE", s.node), return_inverse=True)[1].reshape(-1); corps = np.r_[os_, np.full(len(B) + len(C), os_[np.isin(s.node, FIXES)][0])] 
    k, t = VU.oeil(Y, drap.astype(np.uint8), marge=marge, rayons=n, corps=corps, fils=fils, dossier=TMP); return s, k[:len(s.X)], t


TMP = os.path.join(ICI, "travail", "tmp_images"); os.makedirs(TMP, exist_ok=True)
if __name__ == "__main__":
    O = dict(a.split("=", 1) for a in sys.argv[2:]); T0 = time.time(); R_ = modele(O.get("temoin", REF)); r = Scene(R_); m = absentes(r, Scene(modele(sys.argv[1]))); aire = np.linalg.norm(r.N, axis=1) / 2; print("temoin %d triangles, %d absents des modeles juges (%.2f m2), %.0f s" % (len(m), m.sum(), aire[m].sum(), time.time() - T0), flush=True)
    vu = np.zeros(len(m), int); ou = {}; reste = m.copy()
    for e in (O["etats"].split(",") if "etats" in O else ETATS):
        s, k, t = vues(R_, ETATS[e], reste, int(O.get("marge", 2))); neuf = k >= SEUIL; vu = np.maximum(vu, k); reste &= (k >= 0) & ~neuf; ou.update({int(i): e for i in np.nonzero(neuf)[0]}); print("%-24s %5d faces manquent, %7.1f cm2 ; %s" % (e, neuf.sum(), aire[neuf].sum() * 1e4, t.splitlines()[-1]), flush=True)
    i = np.nonzero(vu >= SEUIL)[0]; i = i[np.argsort(-aire[i] * vu[i])]
    for x in i[:20]: print("   %-22s centre %s  %.1f cm2  %d rayons, %s" % (r.node[x], r.X[x].mean(0).round(3).tolist(), aire[x] * 1e4, vu[x], ou[int(x)]))
    if "sortie" in O: np.savez_compressed(O["sortie"], vu=vu, absent=m)
    print("TOTAL yeux : %d faces manquantes qu'un oeil peut voir, %.1f cm2, sur %d faces laissees (avec un seul rayon sur 2000 au lieu de cinq : %d faces, %.1f cm2) ; %.0f s" % (len(i), aire[i].sum() * 1e4, m.sum(), (vu > 0).sum(), aire[vu > 0].sum() * 1e4, time.time() - T0)); sys.exit(1 if "limite" in O and len(i) > int(O["limite"]) else 0)
