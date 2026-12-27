# -*- coding: utf-8 -*-
"""Rejoue les fonctions qui fabriquent le moteur, son entourage et les barres du capot, sans Blender ; chaque tube balaye garde son axe (P, r, cotes, finition, fonction, ligne)."""
import sys, os, inspect, time, pickle
from unittest.mock import MagicMock
sys.dont_write_bytecode = True
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; SRC = T + "avion/src"; TR = T + "refonte/moteur/travail/"
for m in ("bpy", "bmesh", "mathutils.bvhtree"): sys.modules[m] = MagicMock()
sys.path.insert(0, TR); import mathutils_np; sys.modules["mathutils"] = sys.modules["mathutils.geometry"] = mathutils_np
sys.path.insert(0, SRC)
import numpy as np
import geo, formes
_T, _A, _F = geo.Piece.T, geo.Piece.__add__, geo.Piece.finition
def T_(self, M):
    p = _T(self, M); M = np.asarray(M, float); k = abs(np.linalg.det(M[:3, :3])) ** (1 / 3); p.tubes = [dict(t, P=(np.c_[t["P"], np.ones(len(t["P"]))] @ M.T)[:, :3], r=t["r"] * k) for t in getattr(self, "tubes", [])]
    if hasattr(self, "sens"): p.sens = self.sens
    p.tid = ids(self); return p
def ids(p): t = getattr(p, "tid", None); return list(t) + [-1] * (len(p.f) - len(t)) if t is not None else [-1] * len(p.f)
def add(self, o): p = _A(self, o); p.tubes = getattr(self, "tubes", []) + getattr(o, "tubes", []); p.tid = ids(self) + ids(o); return p
NUM = [0]
def marque_tube(p, **k): NUM[0] += 1; p.tubes = [dict(k, no=NUM[0])]; p.tid = [NUM[0]] * len(p.f); return p
geo.Piece.T, geo.Piece.__add__ = T_, add
def appelant():
    f = sys._getframe(2); ch = []
    while f:
        n = os.path.basename(f.f_code.co_filename)
        if n.startswith("pieces_"): ch.append((f.f_code.co_name, f.f_lineno, n))
        f = f.f_back
    return ch
_bal = formes.balaye
def balaye(P, r, n=12, fin="inox", *a, **k):
    return marque_tube(_bal(P, r, n, fin, *a, **k), P=np.array(P, float), r=np.array(r, float) * np.ones(len(P)), n=n, fin=fin, qui=appelant(), bouts=k.get("bouts", a[0] if a else True))
formes.balaye = balaye
import pieces_moteur as PM, pieces_alentour as PA, pieces_capot as PC
_hel = PA._helice
def helice(pts, r, *a, **k):
    p = _hel(pts, r, *a, **k); P = np.array(formes.souple(pts, .5)); return marque_tube(p, P=P, r=np.full(len(P), r), n=a[2] if len(a) > 2 else 0, fin=a[3] if len(a) > 3 else "", qui=appelant(), bouts=False)
PA._helice = helice
ART = {}
LISTE = [("M", PM, f, n) for f, n in (("arbre_helice", "ARBRE_HELICE"), ("nez_reducteur", "NEZ_REDUCTEUR"), ("carter_reducteur", "CARTER_REDUCTEUR"), ("boulons_bride_a", "BOULONS_BRIDE_A"), ("couvercles_lateraux", "COUVERCLES_LATERAUX"), ("brides_reducteur", "BRIDES_REDUCTEUR"), ("bride_arriere", "BRIDE_ARRIERE"), ("capteurs_beta", "CAPTEURS_BETA"), ("regulateur_helice", "REGULATEUR_HELICE"), ("capteur_couple", "CAPTEUR_COUPLE"), ("balais_degivrage", "BALAIS_DEGIVRAGE"), ("detecteur_limaille", "DETECTEUR_LIMAILLE"), ("conduit", "CONDUIT_ECHAPPEMENT"), ("cone_interne", "TURBINE_PUISSANCE"), ("ferrures_conduit", "FERRURES_CONDUIT"), ("bride_c", "BRIDE_C"), ("carter_gaz", "CARTER_GAZ"), ("injecteurs", ("INJECTEURS", "RAMPES_CARBURANT")), ("allumeurs", "ALLUMEURS"), ("cloison_1", "CLOISON_MOTEUR_1"), ("cloison_2", "CLOISON_MOTEUR_2"), ("cloison_3", "CLOISON_MOTEUR_3"), ("anneau_fixation", "ANNEAU_FIXATION"), ("vis_anneau", "VIS_ANNEAU"), ("carter_compresseur", "CARTER_COMPRESSEUR"), ("bossage_p3", "PRISE_P3"), ("vanne_decharge", "VANNE_DECHARGE"), ("joints_bleus", ("JOINT_ENTREE_AV", "JOINT_ENTREE_AR")), ("grille", "GRILLE_ENTREE"), ("entree_air", "ENTREE_AIR"), ("reservoir", "RESERVOIR_HUILE"), ("voyant", "VOYANT_HUILE"), ("platines_droites", "PLATINES_DROITES"), ("bouchon_huile", "BOUCHON_HUILE"), ("boitier_accessoires", "BOITIER_ACCESSOIRES"), ("regulateur_carburant", "REGULATEUR_CARBURANT"), ("echangeur_huile", "ECHANGEUR_HUILE"), ("pompe_recuperation", "POMPE_RECUPERATION"), ("tubes_huile", "TUBES_HUILE"), ("tubes_droite", "TUBES_DROITE"), ("raccords_superieurs", "RACCORDS_SUPERIEURS"), ("harnais", ("FAISCEAUX", "COLLIERS", "CONNECTEURS")), ("boitier_allumage", "BOITIER_ALLUMAGE"))]
LISTE += [("N", PA, f, n) for f, n in (("bati_moteur", ("BATI_MOTEUR", "SILENTBLOCS")), ("rubans_bati", "RUBANS_BATI"), ("plenum", ("PLENUM", "PLENUM_RACCORD")), ("tubes_prelevement", "TUBES_PRELEVEMENT"), ("colliers_prelevement", "COLLIERS_PRELEVEMENT"), ("vannes_prelevement", "VANNES_PRELEVEMENT"), ("ferrures_vertes", "FERRURES_VERTES"), ("caisson", ("CAISSON_ISOLE", "CAISSON_FERRURES")), ("alternateur_secours", "ALTERNATEUR_SECOURS"), ("compresseur_clim", "COMPRESSEUR_CLIM"), ("bras_tendeur", "BRAS_TENDEUR"), ("demarreur_generateur", "DEMARREUR_GENERATEUR"), ("courroies", "COURROIES"), ("durites", ("GAINES_ANTIFEU", "GAINES_ANNELEES", "TRESSES", "COLLIERS_DURITES")), ("faisceaux_cloison", "FAISCEAUX_CLOISON"), ("boitiers_divers", "BOITIERS_DIVERS"), ("vanne_cloison", "VANNE_CLOISON"), ("radiateur_huile", "RADIATEUR_HUILE"), ("climatisation_droite", "CONDENSEUR_CLIM"), ("conduit_admission", ("CONDUIT_ADMISSION", "CONDUIT_BRIDES")), ("tuyere", "TUYERE_ADMISSION"), ("equipements_prise", "EQUIPEMENTS_PRISE"), ("degivrage_levre", "DEGIVRAGE_LEVRE"), ("separateur", ("VOLETS_SEPARATEUR", "VERIN_SEPARATEUR")), ("sorties_separateur", "SORTIES_SEPARATEUR"), ("cloison_pare_feu", "CLOISON_PAREFEU"), ("longeron", "POUTRE_CENTRALE"))]
def tout():
    D, E = {}, {}
    for a, mod, f, n in LISTE:
        try:
            t = time.time(); r = getattr(mod, f)(); r = r if isinstance(r, tuple) else (r,)
            for q, m in zip(r, n if isinstance(n, tuple) else (n,)):
                if isinstance(q, geo.Piece): D[m] = q
                else: E[m] = "objet Blender"
        except Exception as e: E[str(n)] = "%s : %s" % (type(e).__name__, str(e)[:120])
    for c, k in ((1, "G"), (-1, "D")):
        p, t_, T1 = PC.tirant_porte(c); D["TIRANT_" + k] = p; D["TIGE_" + k] = t_; D["FERRURE_TIRANT_" + k] = PC.ferrures_tirant(c); D["CROCHET_TIRANT_" + k] = PC.crochet_tirant(c)
    return D, E
def triangles(p):
    F = [(f[0], f[i], f[i + 1]) for f in p.f for i in range(1, len(f) - 1)]; q = [k for k, f in enumerate(p.f) for i in range(1, len(f) - 1)]; return p.v[np.array(F)], np.array(q)
if __name__ == "__main__":
    D, E = tout(); print(len(D), "pieces ;", sum(sum(len(f) - 2 for f in p.f) for p in D.values()), "triangles source ;", sum(len(getattr(p, "tubes", [])) for p in D.values()), "tubes balayes"); print("non rejouees :", E)
    G = {n: dict(tri=triangles(p)[0], fin=[p.m[k] for k in triangles(p)[1]], tid=np.array(ids(p))[triangles(p)[1]], tubes=getattr(p, "tubes", []), sens=getattr(p, "sens", False)) for n, p in D.items()}
    pickle.dump(G, open(TR + "sources.pkl", "wb")); print({n: (len(g["tri"]), len(g["tubes"])) for n, g in G.items()})
