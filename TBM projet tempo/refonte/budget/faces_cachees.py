# -*- coding: utf-8 -*-
"""Quels triangles ne peuvent JAMAIS etre vus ? Rayons partis de la face de chaque triangle vers le ciel (portes fermees, puis tout ouvert), puis vues tirees dans la cabine et le poste.
Usage : faces_cachees.py fuite ferme|ouvert MODULE...   |   faces_cachees.py dedans ferme|ouvert   |   faces_cachees.py bilan
Resultats partiels dans travail/ (bits « vu » par module)."""
import sys, os, subprocess, time; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512")
from scene import *
MOI = T + "refonte/budget/"; TR = MOI + "travail/"
E = dict(ferme=dict(), ouvert=dict(FUSELAGE=dict(PORTE_CABINE=6.67, PORTE_PILOTE=5.33, PORTE_COFFRE=3.33, TRAPPE_GPU=2., TRAPPE_OXYGENE=2., ISSUE_SECOURS=4.), COCKPIT=dict(POR_013=5.33), TABLETTE=dict(TAB_PORTE=5.33), AILE_GAUCHE=dict(VOLET_G=11.33, AILERON_G=0.), AILE_DROITE=dict(VOLET_D=11.33, AILERON_D=0.)))
MODS = ["FUSELAGE", "CAPOT", "HELICE", "AILE_GAUCHE", "AILE_DROITE", "TRAIN", "TRAIN_GAUCHE", "TRAIN_DROIT", "COCKPIT"]
def scene(etat):
    S = [s for s in charge(MODS, E[etat]) if not s["noeud"].startswith(("IMMAT", "GPU_CABLE", "CABLE_PP"))]; return S
def lancer(mode, S, cibles, suite, nom):
    tri = np.concatenate([s["V"] for s in S]).astype(np.float32); d = np.concatenate([np.full(len(s["V"]), (1 if s["deux"] else 0) | (2 if s["trou"] else 0) | (4 if s["module"] in cibles else 0), np.uint8) for s in S]); t = TR + "tmp_%s_%d" % (nom, os.getpid())
    open(t + ".tri", "wb").write(np.int32(len(tri)).tobytes() + tri.tobytes()); d.tofile(t + ".drap"); place = file_attente.prend("rayon", 2, 300)
    try: p = subprocess.run([EXE, mode, t + ".tri", t + ".drap", t + ".sor"] + suite(t), capture_output=True, text=True, encoding="cp850", creationflags=0x4000); assert p.returncode == 0, p.stderr + p.stdout; print("  ", nom, p.stdout.strip())
    finally: file_attente.rend(place)
    return t
def vers(S, vu, module):
    k = 0; o = []
    for s in S:
        n = len(s["V"])
        if s["module"] == module: o.append(vu[k:k + n])
        k += n
    return np.concatenate(o)
def menage(t):
    for e in (".tri", ".drap", ".sor", ".cam", ".sor.cam", ".sor.trou"):
        if os.path.exists(t + e): os.remove(t + e)
if __name__ == "__main__":
    t0 = time.time(); m = sys.argv[1]
    if m == "fuite":
        S = scene(sys.argv[2]); c = sys.argv[3:]; t = lancer("fuite", S, c, lambda t: ["12", "60", "4"], "fuite_" + sys.argv[2]); R = np.fromfile(t + ".sor", np.uint16).reshape(-1, 2); vu = R.sum(1) > 0; menage(t)
        for q in c: x = vers(S, vu, q); np.save(TR + "vu_fuite_%s_%s.npy" % (sys.argv[2], q), x); print(q, len(x), "vus de dehors %.1f %%" % (100 * x.mean()))
    if m == "dedans":
        S = scene(sys.argv[2]); g = np.random.default_rng(5 if sys.argv[2] == "ferme" else 11); n = 260; z = g.uniform(-5.95, -2.55, n); o = np.c_[g.uniform(-.42, .42, n), g.uniform(-.05, .95, n), z]; a = g.normal(size=(n, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; h = np.tile([0., 1, 0], (n, 1)); h[abs(a[:, 1]) > .98] = (0, 0, 1); r = np.cross(a, h); r /= np.linalg.norm(r, axis=1)[:, None]; K = np.c_[o, a, r, np.full(n, .8)].astype(np.float32)
        def suite(t): open(t + ".cam", "wb").write(np.int32(n).tobytes() + K.tobytes()); return [t + ".cam", "420", "4"]
        t = lancer("vues", S, [], suite, "dedans_" + sys.argv[2]); V = np.fromfile(t + ".sor", np.int32); menage(t)
        for q in MODS: np.save(TR + "vu_dedans_%s_%s.npy" % (sys.argv[2], q), vers(S, V > 0, q))
    print(round(time.time() - t0, 1), "s")
