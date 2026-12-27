import bpy, sys, numpy as np; sys.dont_write_bytecode = True
sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"]
import cotes_aile as G
np.set_printoptions(suppress=True, precision=2, linewidth=170)
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1])
def H(o):
    M = np.array(o.matrix_world); V = np.array([v.co for v in o.data.vertices]); V = ((M[:3, :3] @ V.T).T + M[:3, 3]) / .0254; return np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1)
for n in ("MVOLET_CARENAGE_FIXE_I", "MVOLET_CARENAGE_FIXE_C", "MVOLET_CARENAGE_FIXE_E", "MVOLET_CARENAGE_MOBILE_I"):
    o = bpy.data.objects.get(n)
    if not o: print(n, "absent"); continue
    V = H(o); R = G.RAILS[n[-1]]; A = B = 0.0; C = {}
    for p in o.data.polygons:
        q = V[list(p.vertices)]; c = q.mean(0); nn = np.cross(q[1] - q[0], q[2] - q[0]); ar = np.linalg.norm(nn) / 2; t = float((c - np.array(R.pt(0, 0, 0))) @ G.U_VOLET) * 25.4; m = o.data.materials[p.material_index].name if o.data.materials else "?"; k = ("interieur" if t < 5 else "exterieur", m, "bas" if nn[1] < 0 else "haut"); C[k] = C.get(k, 0) + ar
    print(n, len(o.data.polygons), {str(k): round(v, 1) for k, v in sorted(C.items())})
# qui est pres de la bande de peau x 29,7-30,6, a -170..-176, au-dessous de la peau
for o in bpy.data.objects:
    if o.type != "MESH": continue
    V = H(o); g = (V[:, 0] > 29.7) & (V[:, 0] < 30.9) & (V[:, 2] < -169) & (V[:, 2] > -177); 
    if g.any():
        d = G.y_bas(V[g, 0], V[g, 2]) - V[g, 1]
        if d.max() > .02 and not o.name.startswith("AILE_"): print("  pres de la bande :", o.name, o.get("module"), "x", V[g, 0].min(), V[g, 0].max(), "a", V[g, 2].min(), V[g, 2].max(), "saillie", d.max())
