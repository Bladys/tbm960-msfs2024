# -*- coding: utf-8 -*-
"""Comme refonte/outils/regarde.py (memes options), avec deux ajouts pour la zone barre_capot :
1. video=934@x0:y0:x1:y1@nom : un detail d'une image de la video, a la meme camera ;
2. les pieces d'un essai de forme (forme_moteur.py) suivent la porte et la barre a N'IMPORTE quel instant de l'animation, avec la geometrie et les lois de mouvement actuelles des sources : etat=capot_g:.95 = image 95 sur 100."""
import sys, os
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); R_ = os.path.dirname(os.path.dirname(ICI)); F_R = os.path.join(R_, "outils", "regarde.py"); T_ = open(F_R, encoding="utf-8").read().replace("\r\n", "\n"); S_ = os.path.join(R_, "avion", "src"); sys.path.insert(0, S_)


def remplace(a, b):
    global T_
    if T_.count(a) != 1: print("ATTENTION regarde.py a change, correction non faite :", a[:70]); return
    T_ = T_.replace(a, b)


remplace('for n in O["video"].split(","):\n        v = Q["vues"][n];', 'for n in O["video"].split(","):\n        n, v = decoupe_vue(Q, n);')
remplace("if j is not None: o.matrix_world = j.matrix_world.copy()", "if j is not None and not mes_poses(o): o.matrix_world = j.matrix_world.copy()\n        elif j is None: mes_poses(o)")


def decoupe_vue(Q, n):
    """video=934@x0:y0:x1:y1@nom : seulement ce rectangle de l'image v934.png, rendu dans r_v934_nom.png."""
    a = n.split("@"); v = dict(Q["vues"][a[0]])
    if len(a) == 1: return n, v
    x0, y0, x1, y1 = (float(x) for x in a[1].split(":")); v.update(x0=v["x0"] + x0 / v["k"], y0=v["y0"] + y0 / v["k"], taille=(x1 - x0, y1 - y0)); return a[0] + "_" + a[2], v


def mes_poses(o):
    """matrice de la piece o (essai de forme) a l'instant demande ; rend faux si la piece n'est pas mobile."""
    import json, pieces_capot as P, articulations as AR
    from mathutils import Matrix
    n = o.name.split(".")[0]; c = 1 if "_G" in n else -1; k = "G" if c > 0 else "D"
    os_ = n if n.startswith(("TIRANT_", "TIGE_", "PALETTE_")) else "PORTE_" + k if n.startswith(("PORTE_", "FERRURE_TIRANT", "VIS_PORTE")) else None
    if os_ is None: return False
    e = {a: float(b) for a, b in (x.split(":") for x in O.get("etat", "").split(",") if x)}; i = 100 * e.get("capot_" + k.lower(), e.get("capot", 0)); o.matrix_world = pose_os(os_, i); return True


def pose_os(os_, i):
    import json, pieces_capot as P, articulations as AR
    from mathutils import Matrix
    if not hasattr(pose_os, "A"):
        D = {}
        for c in (1, -1):
            T = P._tirant(c); D[str(c)] = dict(point=list(map(float, P.charniere(c)[0])), axe=list(map(float, P.charniere(c)[1])), angle=P.OUVERTURE_PORTE, tirant=dict(pivot=list(map(float, T["q"])), axe=list(map(float, T["ax"])), angle=T["ang"], longueur=T["L"], direction=list(map(float, T["d0"])), course=float(T["course"]), palettes=P.palettes(c)[1], **T.get("temps", {})))
        pose_os.A = AR.liste(json.dumps(D))
    M = Matrix(); n = os_
    while n:
        d = pose_os.A[n]; R = d["repos"]; M = R @ AR.mouvement(d, i) @ R.inverted() @ M; n = d["parent"]
    return M


if __name__ == "__main__":
    import pieces_capot, articulations      # avant que regarde.py ne mette devant le dossier fuselage, ou dort un ancien pieces_capot.py
    __file__ = F_R; exec(compile(T_, F_R, "exec"))
