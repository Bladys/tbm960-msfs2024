# controle de la charniere arriere : la plaque sort-elle sous la peau ou dans la fente ? volumes fermes ?
import sys, math
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src")
import bpy, bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import pieces_train_trappes as P, pieces_train_roue as R
from geo import *
from formes import *
import cotes_train as K
from peau_ventre import y_peau
c = 1; a0, l = P.CH[2][0], P.CH[2][0] - P.CH[2][1]
A = lambda p: P.pose(p, c, a0, "UDV", (0, 0, 0), False)
pl = A(bloc([(.21, .03), (.757, .03), (.94, -.153), (.94, .153 - l), (.757, -l - .03), (.21, -l - .03)], .128, .182, c=.018, fin="soute_blanc"))
V = np.array(pl.v); print("plaque u", round(float((P.xch(-84) - c * V[:, 0]).min()), 3), round(float((P.xch(-84) - c * V[:, 0]).max()), 3), "v", [round(float(q[1] - y_peau(q[0], q[2])), 3) for q in V])
q = P.lames(1); print("lames : sommets", len(q.v), "faces", len(q.f)); from collections import Counter; print(Counter(q.m))
# fermeture
def ferme(p, nom):
    o = objet(p, nom); bm = bmesh.new(); bm.from_mesh(o.data); b = [e for e in bm.edges if len(e.link_faces) != 2]; print(nom, "faces", len(bm.faces), "aretes ouvertes ou multiples", len(b), "volume", round(bm.calc_volume() / IN ** 3, 3)); bm.free(); return o
ferme(P.lames(1), "L1"); ferme(P.lames(-1), "L-1"); ferme(R.pneu(), "pneu")
