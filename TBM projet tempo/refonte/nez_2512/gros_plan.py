import bpy, sys, os
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle")
import numpy as np, assemble as AS, grains as GR, rendu as RE
IM = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/nez_2512/"
Z, d = AS.reunit(["planche_cotes"]); AS.textes(Z)
M = [o for o in Z["planche_cotes"] if o.type == "MESH"]; print("noms", [o.name for o in M if any(k in o.name.upper() for k in ("TRAIN", "GEAR", "LDG"))][:20])
def centre(o): P = np.array([o.matrix_world @ __import__("mathutils").Vector(c) for c in o.bound_box]); return P.mean(0)
L = [o for o in M if any(k in o.name.upper() for k in ("TRAIN", "GEAR", "LDG"))]; c = centre(L[0]); print("levier", L[0].name, c)
h = np.array([c[0], c[2], -c[1]]) / .0254 if abs(c).max() < 20 else c; print("H", h)
def vues(s):
    AS.habille(Z); RE.prepare("jour", 48)
    RE.vise(h + np.array([.6, 1.6, 0]), IM + "train_%s.png" % s, d=190, cap=-22, site=14, champ=34)
vues("avant"); GR.pose("planche_cotes", {"PANNEAU": ["planche", "planche_satin"]}, Z["planche_cotes"]); vues("apres")
