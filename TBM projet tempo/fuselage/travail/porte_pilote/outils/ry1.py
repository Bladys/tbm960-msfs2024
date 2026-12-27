import sys, os
from relief_test import *
VB3 = np.array([[1, 0, 0], [0, 0, -1.], [0, 1, 0]]); ICI = os.path.dirname(os.path.abspath(__file__))
def tire(o, d, blend="pv", motifs=""):
    """premier objet touche par des rayons (repere H) dans un .blend de travail"""
    import subprocess
    o, d = np.atleast_2d(o).astype(float), np.atleast_2d(d).astype(float); o = np.broadcast_to(o, d.shape) if len(o) == 1 else o; d = np.broadcast_to(d, o.shape) if len(d) == 1 else d
    f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/porte_pilote/"; np.savez(f + "ray.npz", o=o, d=d, VB3=VB3, IN=.0254)
    env = dict(os.environ, BLENDER_SYSTEM_SCRIPTS="", PYTHONDONTWRITEBYTECODE="1"); r = subprocess.run(["C:/Program Files/Blender Foundation/Blender 5.2/blender.exe", "--background", "--factory-startup", "--disable-autoexec", "-noaudio", "--offline-mode", "--python-exit-code", "7", "--python", f + "outils/rayons.py", "--", f + blend + ".blend", f + "ray.npz", motifs], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=env)
    if "fait" not in r.stdout: print(r.stdout[-1500:], r.stderr[-1500:]); raise SystemExit(1)
    z = np.load(f + "ray_h.npz"); return z["t"], z["nom"], z["p"]
if __name__ == "__main__":
    # sections de l'embrasure du voisin le long des lignes q = cste (poignee) et d'autres lignes
    L = []; I = []
    for q in (-3.0, .8, 2.7, 4.6, 7.0):
        for v in np.arange(-1.6, 1.8, .2): L.append((15.0, 22.2 - .588 * q + .809 * v, -129.2 + .809 * q + .588 * v)); I.append((q, v))
    t, n, p = tire(np.array(L), (1.0, 0, 0), "pv", "VITRE_PILOTE_CADRE"); r = REL(np.nan_to_num(p, nan=20.0)); I = np.array(I)
    for q in np.unique(I[:, 0]): k = (I[:, 0] == q) & (n != ""); print("q %.1f" % q, " ".join("v%.1f:w%.2f,d%.2f" % (I[i, 1], r[4][i], r[2][i]) for i in np.nonzero(k)[0]))
