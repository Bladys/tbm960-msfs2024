"""Poids d'os reels du maillage CAB_CABLE_28V et boites utiles (mm, repere du chariot) a cable 0 et 1. blender --background --python verif_poids.py -- cable.blend"""
import sys
sys.dont_write_bytecode = True; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun"]
import chemin, file_attente
import bpy, numpy as np
import mouvement as K, mouv_gb23_cable as C, cotes_gb23 as G
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
def pts(o): c = np.zeros(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); M = np.array(o.matrix_world); c = c @ M[:3, :3].T + M[:3, 3]; return c[:, [0, 2, 1]] * [1, 1, -1] / .0254
P = pts(bpy.data.objects["CAB_CABLE_28V"]); w = K.poids("CABLE", P); s = (w * np.arange(24)).sum(1); print("POIDS sommets", len(P), "valeurs distinctes", len(np.unique(np.round(s, 5))), "attendues", len(C.OS_ANNEAUX), "ecart maxi a une valeur d'anneau", np.abs(s[:, None] - C.OS_ANNEAUX[None]).min(1).max(), "os par sommet au plus", (w > 1e-6).sum(1).max(), "somme", w.sum(1).min(), w.sum(1).max())
mm = lambda q: "x %d..%d  h %d..%d  a %d..%d" % tuple(np.round(np.c_[q.min(0), q.max(0)].ravel() * 25.4).astype(int))
for v in (0.0, 1.0):
    G_ = K.etat(cable=v); F = np.vstack([pts(o) for o in bpy.data.objects if o.get("os") == "FICHE" and o.type == "MESH"]); F = F @ np.asarray(G_["FICHE"])[:3, :3].T + np.asarray(G_["FICHE"])[:3, 3]; Q = K.deforme("CABLE", v, P); Q = Q[Q[:, 2] < G.BOUCHE[2] - .2]
    print("BOITE cable %.0f fiche  %s" % (v, mm(F))); print("BOITE cable %.0f cable dehors  %s" % (v, mm(Q)))
R = np.vstack([pts(o) for o in bpy.data.objects if o.name in ("CAB_ROULEAU_HAUT", "CAB_ROULEAU_FOND")]); print("BOITE rouleau du grand bac ", mm(R)); R = np.vstack([pts(o) for o in bpy.data.objects if o.name.startswith("CAB_ALT")]); print("BOITE cable alternatif ", mm(R)); R = np.vstack([pts(o) for o in bpy.data.objects if o.name.startswith("CAB_LOGE")]); print("BOITE logement ", mm(R)); R = np.vstack([pts(o) for o in bpy.data.objects if o.name.startswith("CAB_CAPUCHON")]); print("BOITE capuchon ", mm(R)); R = np.vstack([pts(o) for o in bpy.data.objects if o.name.startswith("CAB_PASSE")]); print("BOITE passe-cable ", mm(R))
