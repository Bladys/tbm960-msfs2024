# -*- coding: utf-8 -*-
"""Noeuds animes du fuselage, deduits de la cinematique (mouvement_fus.py) : quel groupe bouge avec quel ouvrant, dans quel repere, sur quelles images. numpy seul, sans Blender.

Une animation par commande : porte de cabine (avec son escalier et sa main courante), porte pilote (avec son marchepied), coffre, trappe de prise de parc, issue de secours, porte a
oxygene, et les quatre mouvements des gouvernes. Ouvrants : image 0 = ferme, derniere image = grand ouvert. Gouvernes : image 0 = butee basse, 50 = neutre, 100 = butee haute.
Un groupe qui obeit a deux commandes (compensateur qui suit aussi la gouverne) devient deux noeuds emboites. Un cable qui s'allonge devient une peau a deux os."""
import numpy as np
import mouvement_fus as K, cotes_fuselage as F

ANIMS = dict(cabine=("PORTE_CABINE", 200), pilote=("PORTE_PILOTE", 160), soute=("PORTE_COFFRE", 100), gpu=("TRAPPE_GPU", 60), issue=("ISSUE_SECOURS", 120), oxygene=("TRAPPE_OXYGENE", 60),
             direction=("GOUVERNE_DIRECTION", 100), profondeur=("GOUVERNE_PROFONDEUR", 100), tab_dir=("COMPENSATEUR_DIRECTION", 100), tab_prof=("COMPENSATEUR_PROFONDEUR", 100))
GOUV = ("direction", "profondeur", "tab_dir", "tab_prof")


def valeur(cle, i):
    """valeur de la commande a l'image i de son animation."""
    n = ANIMS[cle][1]
    if cle not in GOUV: return i / n
    lo, hi = F.GOUVERNES[cle]; u = i / n; return lo * (1 - 2 * u) if u <= .5 else hi * (2 * u - 1)


def images(cle):
    n = ANIMS[cle][1]; return list(range(0, n + 1)) if cle not in GOUV else list(range(0, n + 1, 5))


def repos_image(cle): return 0 if cle not in GOUV else ANIMS[cle][1] // 2


_CACHE = {}


def etat(**e):
    k = tuple(sorted(e.items()))
    if k not in _CACHE: _CACHE[k] = K.etat(**e)
    return _CACHE[k]


def _pere(g): return K.GROUPES[g]["parent"]


def relatif(g, **e):
    """mouvement du groupe par rapport a son pere, dans H, a l'etat e."""
    M = etat(**e); p = _pere(g); return M[g] if p in (None, "FUSELAGE") else np.linalg.inv(M[p]) @ M[g]


NOEUDS, ETIRES, FIXES = {}, {}, []                       # nom du noeud -> dict(parent, cle, origine, groupe) ; groupes etires ; groupes sans mouvement propre


def _prepare():
    faits = {"FUSELAGE": None}; reste = [g for g in K.GROUPES if g != "FUSELAGE"]
    while reste:
        n0 = len(reste)
        for g in list(reste):
            p = _pere(g)
            if p not in faits: continue
            reste.remove(g); cles = []; etire = False
            for c in ANIMS:
                D = [relatif(g, **{c: valeur(c, i)}) for i in images(c)[::max(1, len(images(c)) // 40)] + [images(c)[-1]]]
                if max(np.abs(d - np.eye(4)).max() for d in D) > 1e-7: cles.append(c)
                if max(np.abs(d[:3, :3].T @ d[:3, :3] - np.eye(3)).max() for d in D) > 1e-5: etire = True
            if not cles:
                faits[g] = faits[p]; FIXES.append(g); continue
            if etire:
                assert len(cles) == 1, (g, cles); ETIRES[g] = dict(parent=faits[p], cle=cles[0]); faits[g] = faits[p]; continue
            pere = faits[p]; o = np.asarray(K.GROUPES[g].get("origine", (0, 0, 0)), float)
            for j, c in enumerate(cles):
                n = g if j == len(cles) - 1 else "%s__%s" % (g, c.upper()); NOEUDS[n] = dict(parent=pere, cle=c, origine=o, groupe=g); pere = n
            faits[g] = g
        assert len(reste) < n0, reste
    return faits


PORTEUR = _prepare()                                      # groupe -> noeud qui porte ses pieces (None : le fuselage)


def T_(o): M = np.eye(4); M[:3, 3] = o; return M


def local(n, v):
    """matrice locale (H, pouces) du noeud n quand sa commande vaut v : repere d'axes H pose a son origine."""
    d = NOEUDS[n]; op = NOEUDS[d["parent"]]["origine"] if d["parent"] else np.zeros(3); return T_(-op) @ relatif(d["groupe"], **{d["cle"]: v}) @ T_(d["origine"])


def monde(n, e):
    """matrice absolue (H, pouces) du noeud n a l'etat e, par la chaine des noeuds."""
    M = np.eye(4)
    while n: M = local(n, e.get(NOEUDS[n]["cle"], 0.0)) @ M; n = NOEUDS[n]["parent"]
    return M


def axe_etire(g):
    """direction (H) d'allongement du groupe g, dans l'etat ferme."""
    c = ETIRES[g]["cle"]; pire, u = 0, None
    for i in images(c):
        D = relatif(g, **{c: valeur(c, i)})[:3, :3]; w, V = np.linalg.eigh(D.T @ D); j = int(np.argmax(np.abs(np.sqrt(w) - 1)))
        if abs(np.sqrt(w[j]) - 1) > pire: pire, u = abs(np.sqrt(w[j]) - 1), V[:, j]
    return u


def bouts(g, v, pA, pB):
    """matrices rigides (par rapport au pere) des deux bouts pA et pB du cable g quand sa commande vaut v ; un sommet a la fraction w de A vers B suit (1-w) A + w B."""
    D = relatif(g, **{ETIRES[g]["cle"]: v}); U, s, W = np.linalg.svd(D[:3, :3]); R = U @ W; out = []
    for p in (pA, pB): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = D[:3, :3] @ p + D[:3, 3] - R @ p; out.append(M)
    return out


def verifie():
    """la chaine de noeuds redonne-t-elle la cinematique, meme quand plusieurs commandes se combinent ?"""
    pire = (0, None); rng = np.random.default_rng(3)
    for k in range(40):
        e = {c: valeur(c, float(rng.uniform(0, ANIMS[c][1]))) for c in ANIMS if rng.random() < .5}; M = etat(**e)
        for g in K.GROUPES:
            n = PORTEUR.get(g)
            if g == "FUSELAGE" or g in ETIRES or n is None: continue
            A, B = monde(n, e), M[g] @ T_(NOEUDS[n]["origine"]); d = np.abs(A - B).max()
            if d > pire[0]: pire = (d, g, {a: round(b, 2) for a, b in e.items()})
    return pire


if __name__ == "__main__":
    for n, d in NOEUDS.items(): print("%-28s pere %-22s %s" % (n, d["parent"], d["cle"]))
    print("cables etires :", {g: np.round(axe_etire(g), 3).tolist() for g in ETIRES}); print("groupes fixes :", FIXES); print("ecart le plus grand entre noeuds et cinematique :", verifie())
