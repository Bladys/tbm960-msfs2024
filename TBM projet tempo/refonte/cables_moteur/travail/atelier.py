# -*- coding: utf-8 -*-
"""Rejoue mes pieces sans Blender (repris de moteur/travail/sources.py) : triangles, coques ouvertes, bouts libres, ecarts.
python atelier.py <commande> [PIECE,PIECE] [src=essai|avion|avant]      commandes : tri, coques, bouts, ecarts, tubes"""
import sys, os, time, pickle, math
from unittest.mock import MagicMock
sys.dont_write_bytecode = True
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; ZO = T + "refonte/cables_moteur/travail/"; TR = T + "refonte/moteur/travail/"
OPT = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); ARG = [a for a in sys.argv[1:] if "=" not in a]
SRC = {"essai": T + "refonte/essais/cables_moteur/src", "avion": T + "refonte/avion/src"}[OPT.get("src", "essai")]
for m in ("bpy", "bmesh", "mathutils.bvhtree"): sys.modules[m] = MagicMock()
sys.path.insert(0, TR); import mathutils_np; sys.modules["mathutils"] = sys.modules["mathutils.geometry"] = mathutils_np
sys.path.insert(0, SRC)
import numpy as np
import geo, formes
_T, _A, _F = geo.Piece.T, geo.Piece.__add__, geo.Piece.finition
def ids(p): t = getattr(p, "tid", None); return list(t) + [-1] * (len(p.f) - len(t)) if t is not None else [-1] * len(p.f)
def T_(self, M):
    p = _T(self, M); M = np.asarray(M, float); k = abs(np.linalg.det(M[:3, :3])) ** (1 / 3); p.tubes = [dict(t, P=(np.c_[t["P"], np.ones(len(t["P"]))] @ M.T)[:, :3], r=t["r"] * k) for t in getattr(self, "tubes", [])]
    if hasattr(self, "sens"): p.sens = self.sens
    p.tid = ids(self); return p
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
LISTE = [("M", PM, f, n) for f, n in (("arbre_helice", "ARBRE_HELICE"), ("nez_reducteur", "NEZ_REDUCTEUR"), ("carter_reducteur", "CARTER_REDUCTEUR"), ("boulons_bride_a", "BOULONS_BRIDE_A"), ("couvercles_lateraux", "COUVERCLES_LATERAUX"), ("brides_reducteur", "BRIDES_REDUCTEUR"), ("bride_arriere", "BRIDE_ARRIERE"), ("capteurs_beta", "CAPTEURS_BETA"), ("regulateur_helice", "REGULATEUR_HELICE"), ("capteur_couple", "CAPTEUR_COUPLE"), ("balais_degivrage", "BALAIS_DEGIVRAGE"), ("detecteur_limaille", "DETECTEUR_LIMAILLE"), ("conduit", "CONDUIT_ECHAPPEMENT"), ("cone_interne", "TURBINE_PUISSANCE"), ("ferrures_conduit", "FERRURES_CONDUIT"), ("bride_c", "BRIDE_C"), ("carter_gaz", "CARTER_GAZ"), ("injecteurs", ("INJECTEURS", "RAMPES_CARBURANT")), ("allumeurs", "ALLUMEURS"), ("cloison_1", "CLOISON_MOTEUR_1"), ("cloison_2", "CLOISON_MOTEUR_2"), ("cloison_3", "CLOISON_MOTEUR_3"), ("anneau_fixation", "ANNEAU_FIXATION"), ("vis_anneau", "VIS_ANNEAU"), ("carter_compresseur", "CARTER_COMPRESSEUR"), ("bossage_p3", "PRISE_P3"), ("vanne_decharge", "VANNE_DECHARGE"), ("joints_bleus", ("JOINT_ENTREE_AV", "JOINT_ENTREE_AR")), ("grille", "GRILLE_ENTREE"), ("entree_air", "ENTREE_AIR"), ("reservoir", "RESERVOIR_HUILE"), ("voyant", "VOYANT_HUILE"), ("platines_droites", "PLATINES_DROITES"), ("bouchon_huile", "BOUCHON_HUILE"), ("boitier_accessoires", "BOITIER_ACCESSOIRES"), ("regulateur_carburant", "REGULATEUR_CARBURANT"), ("echangeur_huile", "ECHANGEUR_HUILE"), ("pompe_recuperation", "POMPE_RECUPERATION"), ("tubes_huile", "TUBES_HUILE"), ("tubes_droite", "TUBES_DROITE"), ("raccords_superieurs", "RACCORDS_SUPERIEURS"), ("harnais", ("FAISCEAUX", "COLLIERS", "CONNECTEURS")), ("boitier_allumage", "BOITIER_ALLUMAGE"))]
LISTE += [("N", PA, f, n) for f, n in (("bati_moteur", ("BATI_MOTEUR", "SILENTBLOCS")), ("rubans_bati", "RUBANS_BATI"), ("plenum", ("PLENUM", "PLENUM_RACCORD")), ("tubes_prelevement", "TUBES_PRELEVEMENT"), ("colliers_prelevement", "COLLIERS_PRELEVEMENT"), ("vannes_prelevement", "VANNES_PRELEVEMENT"), ("ferrures_vertes", "FERRURES_VERTES"), ("caisson", ("CAISSON_ISOLE", "CAISSON_FERRURES")), ("alternateur_secours", "ALTERNATEUR_SECOURS"), ("compresseur_clim", "COMPRESSEUR_CLIM"), ("bras_tendeur", "BRAS_TENDEUR"), ("demarreur_generateur", "DEMARREUR_GENERATEUR"), ("courroies", "COURROIES"), ("durites", ("GAINES_ANTIFEU", "GAINES_ANNELEES", "TRESSES", "COLLIERS_DURITES")), ("faisceaux_cloison", "FAISCEAUX_CLOISON"), ("boitiers_divers", "BOITIERS_DIVERS"), ("vanne_cloison", "VANNE_CLOISON"), ("radiateur_huile", "RADIATEUR_HUILE"), ("climatisation_droite", "CONDENSEUR_CLIM"), ("conduit_admission", ("CONDUIT_ADMISSION", "CONDUIT_BRIDES")), ("tuyere", "TUYERE_ADMISSION"), ("equipements_prise", "EQUIPEMENTS_PRISE"), ("degivrage_levre", "DEGIVRAGE_LEVRE"), ("separateur", ("VOLETS_SEPARATEUR", "VERIN_SEPARATEUR")), ("sorties_separateur", "SORTIES_SEPARATEUR"), ("cloison_pare_feu", "CLOISON_PAREFEU"), ("longeron", "POUTRE_CENTRALE"))]

def tout(choix=None):
    D, E = {}, {}
    for a, mod, f, n in LISTE:
        noms = n if isinstance(n, tuple) else (n,)
        if f == 'joints_bleus' and not hasattr(mod, f): f, noms = 'joint_bleu', ('JOINT_ENTREE_AV',)
        if not hasattr(mod, f): continue                                                       # fonction retiree de la source
        if choix and not set(noms) & set(choix): continue
        try:
            r = getattr(mod, f)(); r = r if isinstance(r, tuple) else (r,)
            for q, m in zip(r, noms):
                if isinstance(q, geo.Piece): D[m] = q
                else: E[m] = "objet Blender"
        except Exception as e:
            import traceback; E[str(n)] = "%s : %s" % (type(e).__name__, str(e)[:200]); print(traceback.format_exc()[-900:])
    return D, E
def triangles(p):
    F = [(f[0], f[i], f[i + 1]) for f in p.f for i in range(1, len(f) - 1)]; q = [k for k, f in enumerate(p.f) for i in range(1, len(f) - 1)]; return (p.v[np.array(F)], np.array(q)) if F else (np.zeros((0, 3, 3)), np.zeros(0, int))
MIENNES = "ALTERNATEUR_SECOURS COMPRESSEUR_CLIM BRAS_TENDEUR COURROIES DEMARREUR_GENERATEUR TRESSES FAISCEAUX_CLOISON BOITIERS_DIVERS VANNE_CLOISON CLOISON_PAREFEU POUTRE_CENTRALE".split() + [m for a, mod, f, n in LISTE if a == "M" for m in (n if isinstance(n, tuple) else (n,))]
BUDGET = dict(CABLES=("TRESSES FAISCEAUX FAISCEAUX_CLOISON CONNECTEURS", 28500), DEMARREUR=("DEMARREUR_GENERATEUR BOITIER_ALLUMAGE BRAS_TENDEUR REGULATEUR_CARBURANT", 19000), ALT_CLIM=("ALTERNATEUR_SECOURS COMPRESSEUR_CLIM", 26000), CLOISON=("CLOISON_PAREFEU", 17000),
    M_ARRIERE=("CARTER_COMPRESSEUR PRISE_P3 VANNE_DECHARGE JOINT_ENTREE_AV JOINT_ENTREE_AR ENTREE_AIR RESERVOIR_HUILE VOYANT_HUILE PLATINES_DROITES BOITIER_ACCESSOIRES REGULATEUR_CARBURANT ECHANGEUR_HUILE POMPE_RECUPERATION RACCORDS_SUPERIEURS BOITIER_ALLUMAGE", 19000),
    M_AVANT=("NEZ_REDUCTEUR CARTER_REDUCTEUR BOULONS_BRIDE_A COUVERCLES_LATERAUX BRIDES_REDUCTEUR BRIDE_ARRIERE CAPTEURS_BETA REGULATEUR_HELICE CAPTEUR_COUPLE BALAIS_DEGIVRAGE DETECTEUR_LIMAILLE FERRURES_CONDUIT BRIDE_C", 1000), M_GENERATEUR=("CARTER_GAZ INJECTEURS RAMPES_CARBURANT ALLUMEURS CLOISON_MOTEUR_1 CLOISON_MOTEUR_2 CLOISON_MOTEUR_3 ANNEAU_FIXATION VIS_ANNEAU", 12000), M_FAISCEAUX=("TUBES_HUILE TUBES_DROITE FAISCEAUX COLLIERS CONNECTEURS", 16000))
def coques(p):
    """Liste des coques : (faces, aretes de bord, retournee ?, centre, finitions)."""
    q = np.round(p.v, 5); u, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.ravel(); par = list(range(len(p.f))); A = {}
    F = [[int(inv[i]) for i in f] for f in p.f]; F = [[a for j, a in enumerate(f) if a != f[j - 1]] for f in F]
    def rac(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for k, f in enumerate(F):
        if len(f) < 3: continue
        for a, b in zip(f, f[1:] + f[:1]): A.setdefault((min(a, b), max(a, b)), []).append((k, a < b))
    for e, L in A.items():
        if len(L) == 2: par[rac(L[0][0])] = rac(L[1][0])
    G = {}
    for k, f in enumerate(F):
        if len(f) >= 3: G.setdefault(rac(k), []).append(k)
    bord, sens, multi = {}, {}, {}
    for e, L in A.items():
        g = rac(L[0][0])
        if len(L) == 1: bord[g] = bord.get(g, 0) + 1
        elif len(L) == 2 and L[0][1] == L[1][1]: sens[g] = sens.get(g, 0) + 1
        elif len(L) > 2:
            for k, _ in L: multi[rac(k)] = multi.get(rac(k), 0) + 1
    R = []
    for g, L in G.items():
        X = u[[i for k in L for i in F[k]]]; c = X.mean(0); vol = 0.0
        for k in L:
            P = u[F[k]] - c
            for i in range(1, len(P) - 1): vol += float(np.dot(P[0], np.cross(P[i], P[i + 1]))) / 6
        R.append(dict(n=len(L), bord=bord.get(g, 0), sens=sens.get(g, 0), multi=multi.get(g, 0), vol=vol, c=c, d=np.ptp(X, axis=0), fin=sorted({p.m[k] for k in L}), tri=sum(len(F[k]) - 2 for k in L)))
    return R
st = lambda c: "(%.2f ; %.2f ; s %.2f)" % (c[0], c[1], -3.85 - c[2])
if __name__ == "__main__":
    t0 = time.time(); cmd = ARG[0]; choix = ARG[1].split(",") if len(ARG) > 1 else None
    if cmd == "tri":
        D, E = tout(choix or MIENNES); N = {n: sum(len(f) - 2 for f in p.f) for n, p in D.items()}
        for n in sorted(N, key=lambda n: -N[n]): print("%-24s %6d" % (n, N[n]))
        if not choix:
            for g, (l, m) in BUDGET.items(): k = sum(N.get(x, 0) for x in l.split()); print("budget %-14s %6d / %6d  %s" % (g, k, m, "" if k <= m else "DEPASSE"))
        print("total", sum(N.values()), "non rejouees", E, "%.0f s" % (time.time() - t0))
    if cmd == "coques":
        D, E = tout(choix or MIENNES)
        for n, p in D.items():
            R = coques(p); O = [r for r in R if r["bord"]]; I = [r for r in R if not r["bord"] and r["vol"] < 0]; S = [r for r in R if r["sens"]]
            print("%-24s %4d coques ; %3d ouvertes (%d tri) ; %d fermees a l'envers ; %d au sens incoherent" % (n, len(R), len(O), sum(r["tri"] for r in O), len(I), len(S)))
            if choix or OPT.get("detail"):
                for r in O + I: print("     %s %4d tri bord %3d vol %8.3f taille %.2f %.2f %.2f %s %s" % ("OUVERTE" if r["bord"] else "ENVERS ", r["tri"], r["bord"], r["vol"], *r["d"], st(r["c"]), ",".join(r["fin"])))
    if cmd == "tubes":
        D, E = tout(choix or MIENNES)
        for n, p in D.items():
            for t in getattr(p, "tubes", []): P = t["P"]; print("%-20s l.%-4d r %.3f n %2d %-14s %s -> %s  long %.1f  %d pts" % (n, t["qui"][0][1], t["r"][0], t["n"], t["fin"], st(P[0]), st(P[-1]), np.linalg.norm(np.diff(P, axis=0), axis=1).sum(), len(P)))
    if cmd == "sauve":
        D, E = tout(None); G = {n: dict(tri=triangles(p)[0], fin=[p.m[k] for k in triangles(p)[1]], tid=np.array(ids(p))[triangles(p)[1]], tubes=getattr(p, "tubes", [])) for n, p in D.items()}; pickle.dump(G, open(T + "refonte/essais/cables_moteur/sources_cm.pkl", "wb")); print(len(G), "pieces", E, "%.0f s" % (time.time() - t0))
