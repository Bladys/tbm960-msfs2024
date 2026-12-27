# -*- coding: utf-8 -*-
"""Ce que le joueur voit : une suite de points de vue realistes ; pour chaque triangle, nombre de pixels vus de face, et nombre de pixels ou le premier triangle rencontre est vu de DOS (le jeu ne le dessine pas : trou).
python vus.py avant|gauche|helice [etape/total]"""
from outils_rendu import *
from composantes import soude
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import time
def lance2(tri, K, L, H, drap):
    t = scene.ICI + "tmp_v_%d" % os.getpid()
    if not os.path.exists(t + ".tri"): open(t + ".tri", "wb").write(np.int32(len(tri)).tobytes() + tri.reshape(-1, 9).astype(np.float32).tobytes()); np.zeros(len(tri), np.uint8).tofile(t + ".d0"); np.ones(len(tri), np.uint8).tofile(t + ".d1")
    open(t + ".cam", "wb").write(np.int32(1).tobytes() + K.astype(np.float32).tobytes()); place = file_attente.prend("rayon", 2, 300)
    try: p = subprocess.run([EXE, "image", t + ".tri", t + ".d%d" % drap, t + ".im", t + ".cam", "%dx%d" % (L, H), "3", "0"], capture_output=True, text=True, encoding="cp850", creationflags=0x4000); assert p.returncode == 0, p.stderr + p.stdout; return np.fromfile(t + ".im", np.float32).reshape(H, L, 4)
    finally: file_attente.rend(place)
def menage():
    t = scene.ICI + "tmp_v_%d" % os.getpid()
    for e in (".tri", ".d0", ".d1", ".cam", ".im"):
        if os.path.exists(t + e): os.remove(t + e)
def pieces(S):
    """numero de piece (composante) par triangle, tous morceaux confondus, par noeud"""
    lab = []; info = []; par = {}
    for k, s in enumerate(S): par.setdefault((s["module"], s["noeud"]), []).append(k)
    num = np.concatenate([np.full(len(s["V"]), -1) for s in S]); deb = np.cumsum([0] + [len(s["V"]) for s in S])
    for cle, ks in par.items():
        V = np.concatenate([S[k]["V"] for k in ks]); idx = np.concatenate([np.arange(deb[k], deb[k + 1]) for k in ks]); mat = np.concatenate([np.full(len(S[k]["V"]), k) for k in ks]); Y, inv = soude(V.reshape(-1, 3)); J = inv.reshape(-1, 3); e = np.concatenate([J[:, [0, 1]], J[:, [1, 2]]]); G = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(Y), len(Y))); nc, l = connected_components(G, directed=False); lt = l[J[:, 0]]; u, w = np.unique(lt, return_inverse=True); num[idx] = w + len(info)
        for q in range(len(u)): g = w == q; X = V[g].reshape(-1, 3); info.append((cle, int(g.sum()), X.min(0), X.max(0), S[mat[g][0]]["mat"]))
    return num, info
def cercle(c, dist, hauteurs, n=12, dec=0., champ=.5):
    return [regarde((c[0] + dist * np.sin(a), h, c[2] + dist * np.cos(a)), c, champ) for h in hauteurs for a in dec + np.arange(n) * 2 * np.pi / n]
SOL = -1.372
def scenes(quoi):
    """liste de (nom, S, cameras)"""
    R = []
    if quoi == "avant":
        base = ["FUSELAGE", "CAPOT", "MOTEUR", "TRAIN"]; COMP = ("ENTOURAGE", "MOTEUR_ARRIERE", "MOTEUR_AVANT", "MOTEUR_FAISCEAUX", "MOTEUR_GENERATEUR", "BOUCHON", "TAMIS")
        def sans(S, etat="ferme"): x = dict(ferme=COMP, ouvert=("MOTEUR_PUITS",), rentre=COMP + ("MOTEUR_PUITS",))[etat]; return [s for s in net(S) if s["noeud"] != "ROUE_FLOUE" and not s["noeud"].startswith(x)]
        c = np.array((0., -.75, -1.45)); K = cercle(c, 1.3, (SOL + .30, SOL + .9), 8) + cercle(np.array((0., -.55, -1.7)), .75, (SOL + .12,), 8, .2, .6) + cercle(np.array((0, -1.1, -1.2)), .7, (SOL + .4,), 6, .1, .5)
        R.append(("sorti", sans(charge(base, FERME)), K))
        c = np.array((0., -.55, -1.7)); R.append(("rentre", sans(charge(base, dict(TRAIN=dict(TRAIN_AVANT=0.))), "rentre"), cercle(c, 1.2, (-1.4,), 8, .1, .5) + [regarde((0.02, -1.9, -1.75), c, .5)]))
        c = np.array((0., -.40, -1.7)); R.append(("capot ouvert", sans(charge(base, dict(CAPOT=dict(CAPOT_PORTE_G=3.33, CAPOT_PORTE_D=3.33))), "ouvert"), cercle(c, 1.4, (.3,), 10, .13, .5)))
    if quoi == "gauche":
        base = ["FUSELAGE", "AILE_GAUCHE", "TRAIN_GAUCHE"]; c = np.array((1.94, -.85, -4.05)); pos = dict(TRAIN_GAUCHE=dict(AMORTISSEUR_PRINCIPAL_G=1.07))
        K = cercle(c, 1.2, (SOL + .35,), 14) + cercle(np.array((1.6, -.45, -4.0)), .8, (SOL + .12,), 10, .2, .6)
        R.append(("sorti", net(charge(base, pos)), K)); c = np.array((1.5, -.45, -4.0)); R.append(("rentre", net(charge(base, dict(TRAIN_GAUCHE=dict(TRAIN_PRINCIPAL_G=6.6667)))), cercle(c, 1.1, (-1.4,), 8, .1, .5) + [regarde((1.5, -1.9, -4.02), c, .5)]))
        mi = net(charge(base, dict(TRAIN_GAUCHE=dict(TRAIN_PRINCIPAL_G=3.3, AMORTISSEUR_PRINCIPAL_G=0.)))); R.append(("a mi-course", mi, cercle(np.array((1.6, -.55, -4.0)), 1.1, (-1.5,), 6, .1, .5)))
    if quoi == "helice":
        base = ["CAPOT", "HELICE"]; c = np.array((0., 0., .05)); f = lambda S, x: [s for s in S if s["noeud"] not in x]; A = net(charge(base, FERME))
        def cone(d, el, n, ch): return [regarde((c[0] + d * np.sin(a) * np.cos(e), c[1] + d * np.sin(e), c[2] + d * np.cos(a) * np.cos(e)), c, ch) for e in el for a in np.linspace(-2.3, 2.3, n)]
        for nom, t in (("drapeau", 3.9 / 360 * 12), ("petit pas", 70.5 / 360 * 12)):
            S = f(net(charge(base, dict(HELICE=dict(PROPELLER_PITCH=t)))), ("PROP_ROTATION_MESH", "CONE_OMBRE")); R.append((nom, S, cone(.9, (-.45, .35), 8, .5) + cone(1.8, (0.,), 6, .6)))
    return R
if __name__ == "__main__":
    quoi = sys.argv[1]; seul = sys.argv[2] if len(sys.argv) > 2 else None; MESURE = dict(avant=("TRAIN",), gauche=("TRAIN_GAUCHE", "AILE_GAUCHE"), helice=("HELICE",))[quoi]; L, H = 900, 700
    for nom, S, K in scenes(quoi):
        if seul and nom != seul: continue
        T0 = time.time(); tri = np.concatenate([s["V"] for s in S]); mo = np.concatenate([np.full(len(s["V"]), s["module"] in MESURE) for s in S]); vu = np.zeros(len(tri), int); dos = np.zeros(len(tri), int); ou = np.full(len(tri), -1)
        for i, k in enumerate(K):
            X = lance2(tri, k, L, H, 0); t = X[..., 0].astype(int); t = t[t >= 0]; vu += np.bincount(t, minlength=len(tri)); Y = lance2(tri, k, L, H, 1); q = Y[..., 0].astype(int); v = q >= 0; q = q[v]; N = np.cross(tri[q, 1] - tri[q, 0], tri[q, 2] - tri[q, 0]); o = k[:3]; de = (N * (tri[q, 0] - o)).sum(1) > 0; b = np.bincount(q[de], minlength=len(tri)); ou[(b > dos) & (b > 0)] = i; dos = np.maximum(dos, b)
        menage(); num, info = pieces(S); np.savez_compressed(MOI + "travail/vus_%s_%s.npz" % (quoi, nom.replace(" ", "_")), vu=vu, dos=dos, ou=ou, num=num, mo=mo, K=np.array(K), noeud=np.array([i[0][1] for i in info]), module=np.array([i[0][0] for i in info]), nb=np.array([i[1] for i in info]), lo=np.array([i[2] for i in info]), hi=np.array([i[3] for i in info]), mat=np.array([i[4] for i in info]))
        print("%s / %s : %d vues, %d triangles, %.0f s" % (quoi, nom, len(K), len(tri), time.time() - T0), flush=True)
