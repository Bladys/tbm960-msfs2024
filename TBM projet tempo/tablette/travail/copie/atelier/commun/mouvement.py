# -*- coding: utf-8 -*-
"""Articulation d'une famille de pieces : reunit la cinematique commune (cotes_<famille>.GROUPES et etat) et celle de chaque module (mouv_<famille>_<module>.py). numpy seul, sans Blender.

Un module qui a des pieces mobiles ecrit mouv_<famille>_<module>.py :
  GROUPES = {"PORTE": dict(anim="porte", parent=RACINE, origine=(x, y, a)), ...}      # origine : un point de l'axe de rotation, etat de repos ; anim : la commande principale
  def pose(M, e): return {"PORTE": matrice 4x4, ...}      # M : matrices deja calculees ; e : dict des commandes ; identite quand toutes les commandes sont au repos
La matrice d'un groupe est absolue dans le repere H de la famille : position = matrice @ position de l'etat de repos.
CHAINES (facultatif) : cables souples a plusieurs os, voir articulation.py. Avec parent="GROUPE", les poses sont donnees PAR RAPPORT a ce groupe (comme s'il etait au repos) et la chaine le suit."""
import chemin, os, importlib
import numpy as np
import famille as FA
COTES = importlib.import_module("cotes_" + FA.NOM); MODULES = list(FA.MODULES); CLES = dict(FA.CLES)
GROUPES = {FA.RACINE: dict(anim=None, parent=None, origine=(0, 0, 0)), **getattr(COTES, "GROUPES", {})}
CHAINES = {}; _MODS = []
for m in MODULES:
    if os.path.exists(os.path.join(chemin.DOSSIER, "mouv_%s_%s.py" % (FA.NOM, m))):
        try:
            q = importlib.import_module("mouv_%s_%s" % (FA.NOM, m)); _MODS.append((m, q)); GROUPES.update(getattr(q, "GROUPES", {})); CHAINES.update(getattr(q, "CHAINES", {}))
        except Exception as x:                    # un voisin en cours d'ecriture ne doit pas bloquer les autres
            print("mouvement du module", m, "illisible :", repr(x)[:200])


def etat(**e):
    """matrices 4x4 de tous les groupes."""
    inconnu = set(e) - set(CLES); assert not inconnu, inconnu; e = {**CLES, **e}; M = {FA.RACINE: np.eye(4)}
    if hasattr(COTES, "etat"): M.update(COTES.etat(e))
    for m, q in _MODS:
        if not hasattr(q, "pose"): continue
        try:
            M.update(q.pose(M, e))
        except Exception as x:
            print("pose du module", m, ":", repr(x)[:200])
    for g in GROUPES:
        if g not in M: M[g] = np.eye(4)
    return M


def lit(texte):
    """'porte:1,volets:.5' -> dict."""
    return {k.strip(): float(v) for k, v in (q.split(":") for q in texte.split(",") if q)}


def deforme(nom, v, P, M=None):
    """points P (n, 3) d'une chaine souple a l'etat v : melange lineaire des deux os voisins, comme le simulateur ; M : matrices des groupes, pour une chaine portee par un groupe mobile."""
    c = CHAINES[nom]; R0 = np.asarray(c["repos"], float); R = np.asarray(c["poses"](v), float); W = poids(nom, P); D = R @ np.linalg.inv(R0); h = np.c_[P, np.ones(len(P))]; Q = np.einsum("nk,kij,nj->ni", W, D[:, :3], h); g = c.get("parent")
    return Q @ M[g][:3, :3].T + M[g][:3, 3] if g and M is not None else Q


def poids(nom, P):
    """poids (n, os) : chaque sommet suit les deux os qui l'encadrent, selon son abscisse le long de la chaine au repos."""
    c = CHAINES[nom]; O = np.asarray(c["repos"], float)[:, :3, 3]; P = np.asarray(P, float); n = len(O); D = np.diff(O, axis=0); L = (D ** 2).sum(1); meilleur = np.full(len(P), 1e18); s = np.zeros(len(P))
    for i in range(n - 1):
        t = ((P - O[i]) @ D[i]) / L[i]; tc = np.clip(t, 0, 1); d = ((P - O[i] - tc[:, None] * D[i]) ** 2).sum(1); g = d < meilleur; meilleur[g] = d[g]; s[g] = i + tc[g]
    if "abscisse" in c: s = np.asarray(c["abscisse"](P, s), float)                # une chaine repliee sur elle-meme donne sa propre abscisse (0 a n - 1)
    k = np.clip(s.astype(int), 0, n - 2); f = s - k; W = np.zeros((len(P), n)); W[np.arange(len(P)), k] = 1 - f; W[np.arange(len(P)), k + 1] = f; return W


if __name__ == "__main__":
    M = etat(); print(len(GROUPES), "groupes ;", "tous a l'identite au repos" if all(np.abs(m - np.eye(4)).max() < 1e-9 for m in M.values()) else ["HORS REPOS"] + [g for g, m in M.items() if np.abs(m - np.eye(4)).max() >= 1e-9])
    for n, c in CHAINES.items(): d = np.abs(np.asarray(c["poses"](CLES[c["cle"]])) - np.asarray(c["repos"])).max(); print("chaine", n, len(c["repos"]), "os, ecart au repos %.4f" % d)
