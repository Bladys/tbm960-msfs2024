# banc du dernier niveau, hors de Blender : fabrique la silhouette des quatre modules avec divers reglages et compte, sur des images prises tout autour de l'avion, ce qui manque (ciel ou surface plus profonde de 25 cm)
#   python banc_dernier.py cle=valeur ...      chaque argument est un essai : bord=3,pas=.06
import sys, os, time, subprocess
sys.path.insert(0, "refonte/decoupe"); sys.path.insert(0, "refonte/decoupe/travail")
from essai_niveaux import *
import vues as VU
g = geo(); g.M = np.unique(g.atlas, return_inverse=True)[1].reshape(-1); px = np.load(D + "/loin.npy")[0]; D2 = D + "/tmp_dernier"; os.makedirs(D2, exist_ok=True); axe = np.array([0, 6 * .0254, 0]); dens = LO.reperes(g, px); OUTIL = os.path.abspath("refonte/decoupe/images.exe")
OP = ~np.isin(g.atlas, list("LEIJUHN")); REF = g.X[g.vu & OP]; k = 40; i = np.arange(k) + .5; ph = np.pi * (1 + 5 ** .5) * i; y = 1 - 2 * i / k; s = np.sqrt(1 - y * y); DIR = np.stack([s * np.cos(ph), y, s * np.sin(ph)], 1); CI = np.array([0, .6, -5.8]); CAM = np.array([VU.camera((CI + 200 * d)[None], CI[None], 6.2 / 200)[0] for d in DIR]); L = 620      # 2 cm par pixel sur 12,4 m


def images(X, C):
    f = [os.path.join(D2, "b%d.%s" % (os.getpid(), e)) for e in ("tri", "drap", "sortie", "cam")]; open(f[0], "wb").write(np.array([len(X)], "<i4").tobytes() + np.ascontiguousarray(X, "<f4").tobytes()); np.zeros(len(X), np.uint8).tofile(f[1]); open(f[3], "wb").write(np.array([len(C)], "<i4").tobytes() + np.ascontiguousarray(C, "<f4").tobytes())
    r = subprocess.run([OUTIL, "image"] + f + ["%dx%d" % (L, L), "6", "0"], capture_output=True, text=True); assert r.returncode == 0, r.stdout + r.stderr; a = np.fromfile(f[2], "<f4").reshape(len(C), L, L, 4); [os.remove(x) for x in f if os.path.exists(x)]; return np.where(a[..., 0] >= 0, a[..., 3], 1e6)


def erode(m, n):
    for _ in range(n): m = m & np.roll(m, 1, 1) & np.roll(m, -1, 1) & np.roll(m, 1, 2) & np.roll(m, -1, 2)
    return m


def fabrique(**opt):
    S = {}
    for m in DC.MODELES:
        md = g.modele == m; c = g.X.mean(1) - axe; c[:, 2] = 0; v = (g.atlas == "V") & md & ((g.normale * c).sum(1) > 0) & (g.aire > 1e-7); t = md & ~np.isin(g.atlas, list("VLEIJUHN")); r = LO.dernier(g, t | v, px, dens, 480, D2, v, dit=lambda *a, **k: None, **opt); S[m] = r["P"][r["T"]].astype(float); r["n"] = len(r["P"])
    return S


if __name__ == "__main__":
    A = images(REF, CAM); plein = A < 1e5; print("temoin : %d triangles, %.2f %% de l'image occupee" % (len(REF), 100 * plein.mean()), flush=True)
    for a in sys.argv[1:] or ["bord=.3"]:
        opt = {x.split("=")[0]: float(x.split("=")[1]) for x in a.split(",")}; h = time.time(); S = fabrique(**opt); X = np.concatenate(list(S.values())); B = images(X, CAM); trou = plein & (B > A + .25); ciel = plein & (B > 1e5); trop = ~plein & (B < 1e5); g5, g10 = erode(trou, 4), erode(trou, 8)
        print("%-34s %s triangles ; manque %.3f %% (ciel %.3f), trous de plus de 16 cm %.3f %%, de plus de 32 cm %.3f %% ; en trop %.3f %% ; pire vue %.2f %% ; %.0f s" % (a, [len(x) for x in S.values()], 100 * trou.sum() / plein.sum(), 100 * ciel.sum() / plein.sum(), 100 * g5.sum() / plein.sum(), 100 * g10.sum() / plein.sum(), 100 * trop.sum() / plein.sum(), 100 * (g5.sum((1, 2)) / plein.sum((1, 2))).max(), time.time() - h), flush=True); np.savez(D2 + "/%s.npz" % a.replace(",", "_"), **S)
