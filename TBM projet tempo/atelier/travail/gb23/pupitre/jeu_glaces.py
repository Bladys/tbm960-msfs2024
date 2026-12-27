# distance des aiguilles à la glace et au fond du cadran, mesurée le long de la normale de la face, à toutes les positions : blender --background --python jeu_glaces.py -- <blend> <CO> <FD>
import sys
sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]; sys.path[:0] = [A[1], A[2]]
import chemin, file_attente, bpy, numpy as np, mouvement as K, cotes_gb23 as G, mouv_gb23_pupitre as MV
bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; N = np.array(G.N_FACE); O = np.array(G.face(0, 0))
def som(n): o = bpy.data.objects[n]; c = np.array([o.matrix_world @ v.co for v in o.data.vertices]); return np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN
d = lambda P: (P - O) @ N * 25.4; g = som("PUP_GLACES"); g = d(g[g[:, 1] > 21.5])
for k in MV.CADRANS:
    a = som("PUP_AIGUILLE_" + k); L = []; c = {"VDC": "v_dc", "ADC": "a_dc", "VAC": "v_ac", "HZ": "hz"}[k]
    for t in np.linspace(0, 1, 11): M = K.etat(**{c: float(t)}); q = np.c_[a, np.ones(len(a))] @ M["AIGUILLE_" + k].T; L += [d(q[:, :3]).min(), d(q[:, :3]).max()]
    print("JEU %-4s aiguille de %.2f à %.2f mm devant la face ; fond du cadran %.2f, glace %.2f à %.2f : %.2f mm libres devant, %.2f derrière" % (k, min(L), max(L), MV.D_FOND, g.min(), g.max(), g.min() - max(L), min(L) - MV.D_FOND))
M = K.etat(dc=1.0, ac=1.0); print("JEU voyants solidaires des boutons :", np.allclose(M["VOYANT_DC"], M["BOUTON_DC"]), np.allclose(M["VOYANT_AC"], M["BOUTON_AC"]), "; course %.2f mm" % (np.linalg.norm(M["BOUTON_DC"][:3, 3]) * 25.4))
