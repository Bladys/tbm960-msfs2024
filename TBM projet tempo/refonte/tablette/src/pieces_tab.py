# -*- coding: utf-8 -*-
"""Pieces allegees de la tablette et du support, dans le repere du fichier de l'utilisateur : pieces(q) -> liste de (nom, groupe, sommets, faces, matieres, normales par coin).
Le niveau 0 a un vrai depliage et une planche peinte (cuit_tablette.py, peint_tablette.py) : les petites pieces (vis, grilles, prise, reperes, inscriptions) y sont fondues dans le relief. Les niveaux 1 a 3, vus a plus de deux metres, prennent leur couleur dans une rangee de cases en haut de la meme planche."""
import os, re, sys
import numpy as np
import leger as L, pose as P
O, B = P.O, P.B
MATS = sorted(k for k in B["matieres"] if k in {m for o in O.values() for m in o["matieres"]}); EXTRA = {"LOGEMENT": ((.012, .012, .013), 0, .62), "GLISSIERE": ((.30, .31, .32), .85, .34)}      # deux teintes ajoutees pour le logement de la planche
PAL = {m: (tuple(B["matieres"][m]["couleur"][:3]), B["matieres"][m]["metal"], B["matieres"][m]["rugosite"]) for m in MATS}; PAL["Display | Black glass (off)"] = ((.0006, .0006, .0007), 0, .206); PAL.update(EXTRA)
# metal et rugosite reels de chaque matiere (le fichier d'origine melangeait metal et peinture, ce que le jeu rend gris) ; les teintes restent celles de l'utilisateur
REEL = {"Aluminum • controls": (1, .30), "Aluminum • graphite": (1, .32), "Back • brushed aluminum": (1, .36), "Bevel • titanium": (1, .22), "Glass • black bezel": (0, .10), "Lens • highlight": (0, .10), "Lens • sapphire": (0, .06), "Mount | Graphite polymer": (0, .48), "Mount | Gunmetal": (1, .34), "Mount | Jet black": (0, .38), "Mount | Machined hardware": (1, .27), "Mount | Marking": (0, .45),
        "Mount | Recess": (0, .62), "Mount | Red anodized": (1, .30), "Mount | Silicone": (0, .72), "Obsidian • seals": (0, .60), "Trim • anodized red": (1, .27), "GLISSIERE": (1, .34)}
PAL = {m: (c, *REEL.get(m, (me, ru))) for m, (c, me, ru) in PAL.items()}; PAL["ROUGE_PEINT"] = (PAL["Mount | Red anodized"][0], 0, .42); PAL["MOUSSE"] = ((.0130, .0135, .0150), 0, .90); CASE = {m: i for i, m in enumerate(PAL)}
PEINT = ("Release |", "| signal", "Front | accent", "red dash", "Lock_indicator")      # reperes et languette : rouge peint ; les bagues usinees restent en aluminium anodise rouge


def teinte(k, m):
    """matiere reelle d'une piece : repere rouge peint et non metal ; le bord souple des griffes est une mousse"""
    if m == "Mount | Red anodized" and any(w in k for w in PEINT): return "ROUGE_PEINT"
    return "MOUSSE" if m == "Mount | Silicone" and "soft lip" in k else m



TX = TY = 2048; CP = 24; RANG = 28                                                # planche ; cote d'une case ; hauteur reservee en haut de la planche
# petites pieces fondues dans le relief et la couleur de la planche : elles depassent de moins de 1,5 mm de la piece qui les porte
RELIEF = ("Speaker", "Lower grille", "Camera", "USB-C", "mark 1", "mark 2", "|  plus", "|  recess", "Allen recess", "Grip | heel screw", "stud |", "catch |", "fixing |", "spindle | washer", "nut | washer", "| vent", "M_Slide | index", "thumb ridge", "Grip | inset", "| signal", "Front | accent", "Release | grip", "guide slot", "lower relief", "accent line", "M_Arm | channel", "back rail", "red dash", "bevel groove", "Axle_rim", "_Key_", "_Hex_", "_Inset_", "_Bolt_", "_Rivet_", "Tab_grip", "Thumb_rib", "Lock_indicator")
en_relief = lambda k: any(w in k for w in RELIEF) or k in L.TEXTES
COQUE = ("Frame  •  260 × 180", "Back  •  satin panel", "Glass bezel", "Power  |  button", "Volume  |  +", "Volume  |  −")      # refaites par coque.py


DIRU, DIRV = np.array([.61, .37, -.70]), np.array([-.29, .83, .47])


def uv_palette(X, m):
    """UV dans la case de la matiere ; un petit etalement (quelques pixels) garde des tangentes calculables"""
    c = np.array([(CASE[m] + .5) * CP, .5 * CP]); return (c + np.c_[np.tanh(X @ DIRU * 6), np.tanh(X @ DIRV * 6)] * 7) / [TX, TY]


def tolerance(k, g, q):
    """tolerance en metres, ou None si la piece n'existe plus a ce niveau"""
    if k in COQUE or (q == 0 and en_relief(k)): return None
    V = P.sommets(k); t = np.sort(V.max(0) - V.min(0)) * 1000
    if q == 0 and "ball" not in k and any(w in k for w in ("skirt", "socket shell", "Shell", "handle", "collar", "ring", "curved claw", "| cap", "washer", "seat")): return 2e-4      # contours ronds que l'on voit a 50 cm
    if q == 0:
        if g in "CG": return 5e-4 if t[2] < 9 or "ball" in k else 3.3e-4
        if g == "V": return 4.5e-4 if t[2] < 12 or "ball" in k else 3.6e-4 if "Shell" in k or "skirt" in k else 3e-4
        return 4e-4 if "shell" in k else 2.6e-4
    if q == 1: return None if t[2] < 12 or t[1] < 4 else 1.4e-3
    return None


def pieces(q, tol=tolerance):
    """garde le resultat sur disque : il ne depend que des tolerances"""
    import hashlib, inspect, pickle
    f = os.path.join(P.ICI, "..", "travail", "allege_L%d_%s.pkl" % (q, hashlib.md5((inspect.getsource(tol) + repr((RELIEF, sorted(COQUE), PEINT, sorted(PAL))) + open(L.__file__, encoding="utf-8").read()).encode()).hexdigest()[:8]))
    if os.path.exists(f): return pickle.load(open(f, "rb"))
    R = calcule(q, tol); pickle.dump(R, open(f, "wb")); return R


def calcule(q, tol):
    R = []
    for k, o in O.items():
        if k in L.TEXTES or k == "Display | Black glass (off)": continue
        e = tol(k, P.GR[k], q)
        if e is None: continue
        Q, F, M, _ = L.piece(k, o, e); Q, F, M = L.soude(Q, F, M, 1e-6); T = np.array(o["monde"]); X = Q @ T[:3, :3].T + T[:3, 3]
        if np.linalg.det(T[:3, :3]) < 0: F = [f[::-1] for f in F]
        N, _, _ = L.normales(X, F); R.append((k, P.GR[k], X, F, [teinte(k, o["matieres"][m]) for m in M], N))
    return R


if __name__ == "__main__":
    from collections import Counter
    c = Counter(); R = pieces(0)
    for k, g, X, F, M, N in R: c[g] += sum(len(f) - 2 for f in F)
    print("palette", len(PAL), "teintes ; LOD0 avant retrait des faces cachees, sans la coque :", sum(c.values()), dict(c)); big = sorted(((sum(len(f) - 2 for f in F), k) for k, g, X, F, M, N in R), reverse=True)[:30]; print(big); print("fondues dans le relief :", sum(en_relief(k) for k in O), "pieces")
