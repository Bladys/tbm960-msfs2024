# -*- coding: utf-8 -*-
"""rayures.py <pieces.npz> <prefixe> <vue,vue|tout> [modes=gris,zebre,zebre2,maille,facette] [sans=H,N,U] [taille=1100x760] : controle de forme sans Blender.
gris : relief ; zebre : rayures de reflet en hauteur ; zebre2 : en azimut ; maille : aretes ; facette : ecart face / normale lissee.  Une planche par vue : images/<prefixe>_<vue>.png, modes cote a cote."""
import sys, os, re, subprocess, numpy as np
sys.dont_write_bytecode = True; ICI = os.path.dirname(os.path.abspath(__file__)); T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "pause_2412/retour_2512")
import scene, file_attente; from scene import EXE
from PIL import Image
a = [x for x in sys.argv[1:] if "=" not in x]; O = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x); Z = np.load(a[0]); P, N, K, noms = Z["P"].astype(float), Z["N"].astype(float), Z["K"], [str(x).split("|") for x in Z["noms"]]; sans = O.get("sans", "").split(","); L, H = (int(x) for x in O.get("taille", "1100x760").split("x"))
V = {m.group(1): m.group(2).split(";") for m in re.finditer(r'^V\[(\w+)\]="([^"]+)"', open(os.path.join(ICI, "vues.sh"), encoding="utf-8").read(), re.M)}
V.update({"queue": ["0,55,-350", "1,.12,.25", "130"], "queue_ar": ["0,40,-365", ".8,.3,-.85", "120"], "stab_dessus": ["50,27,-370", ".1,1,.05", "110"], "stab_ba": ["50,27,-356", ".25,.45,1", "100"], "stab_dessous": ["50,24,-370", ".15,-1,.1", "110"], "direction": ["0,65,-375", "1,.05,-.35", "90"], "corne": ["93,31,-370", ".8,.6,.35", "22"], "corne_dir": ["0,98,-378", "1,.3,.3", "26"], "cone_g": ["3,18,-385", "1,.1,.1", "42"], "cone_dessous": ["0,14,-385", ".5,-1,-.2", "42"], "pied_derive": ["0,32,-320", "1,.45,.3", "46"], "nez_dir": ["0,50,-346", "1,.1,1", "24"]})
keep = np.array([n[1] not in sans for n in noms])[K]
if "seul" in O: keep &= np.array([n[0].startswith(tuple(O["seul"].split(","))) for n in noms])[K]
P, N, K = P[keep], N[keep], K[keep]; G = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); G /= np.linalg.norm(G, axis=1)[:, None] + 1e-20
t = os.path.join(ICI, "tmp_%d" % os.getpid()); open(t + ".tri", "wb").write(np.int32(len(P)).tobytes() + (P * .0254).reshape(-1, 9).astype(np.float32).tobytes()); np.ones(len(P), np.uint8).tofile(t + ".drap"); pal = np.random.default_rng(5).uniform(.45, .95, (len(noms), 3))


def lance(o, d, r, tg):
    open(t + ".cam", "wb").write(np.int32(1).tobytes() + np.r_[o * .0254, d, r, tg].astype(np.float32).tobytes()); q = file_attente.prend("rayon", 2, 300)
    try: p = subprocess.run([EXE, "image", t + ".tri", t + ".drap", t + ".im", t + ".cam", "%dx%d" % (L, H), "3", "0"], capture_output=True, text=True, encoding="cp850", creationflags=0x4000); assert p.returncode == 0, p.stderr + p.stdout; return np.fromfile(t + ".im", np.float32).reshape(H, L, 4).copy()
    finally: file_attente.rend(q)


for x in O.get("vue", "").split("/"):                                              # vue=nom:cx,cy,ca;dx,dy,da;large/nom2:...
    if x: V[x.split(":")[0]] = x.split(":")[1].split(";"); a[2] += "," + x.split(":")[0]
for n in (list(V) if a[2] == "tout" else [x for x in a[2].split(",") if x in V]):
    c, d, l = V[n][:3]; c = np.array([float(x) for x in c.split(",")]); d = np.array([float(x) for x in d.split(",")]); d /= np.linalg.norm(d); l = float(l); f = float(O.get("focale", 70)); o = c + d * l * f / 36; v = -d; r = np.cross(v, (0, 1.0, 0)) if abs(v[1]) < .98 else np.cross(v, (0, 0, 1.0)); r /= np.linalg.norm(r); h = np.cross(r, v); tg = 18 / f * H / L
    X = lance(o, v, r, tg); I = X[..., 0].astype(int); ok = I >= 0; yy, xx = np.mgrid[0:H, 0:L]; R = v + r * (((xx + .5) / L * 2 - 1) * tg * L / H)[..., None] + h * ((1 - (yy + .5) / H * 2) * tg)[..., None]; R /= np.linalg.norm(R, axis=2)[..., None]
    i = I[ok]; u, w = X[..., 1][ok], X[..., 2][ok]; W = np.c_[1 - u - w, u, w]; m = np.einsum("pk,pkc->pc", W, N[i]); m /= np.linalg.norm(m, axis=1)[:, None] + 1e-20; g = G[i]; V_ = R[ok]; dos = (g * V_).sum(1) > 0; f_ = (m * V_).sum(1)[:, None]; q = V_ - 2 * f_ * m; ims = []
    for mo in O.get("modes", "gris,zebre,maille").split(","):
        if mo == "gris": s = np.array([.45, .8, .4]); s /= np.linalg.norm(s); C = (.18 + .62 * np.clip(m @ s, 0, 1) + .18 * np.clip(-(m * V_).sum(1), 0, 1) + .9 * np.clip(q @ s, 0, 1) ** 60)[:, None] * pal[K[i]] ** .35
        elif mo == "zebre": C = np.where(np.sin(np.arctan2(q[:, 1], np.hypot(q[:, 0], q[:, 2])) * 14 * 2 * np.pi / 1.6) > 0, .92, .05)[:, None] * np.ones(3)
        elif mo == "zebre2": C = np.where(np.sin(np.arctan2(q[:, 0], q[:, 2]) * 30) > 0, .92, .05)[:, None] * np.ones(3)
        elif mo == "maille": J = np.where(ok, I, -1); e = np.zeros((H, L), bool); e[:, 1:] |= J[:, 1:] != J[:, :-1]; e[1:] |= J[1:] != J[:-1]; C = (.35 + .5 * np.clip(-(g * V_).sum(1), 0, 1))[:, None] * pal[K[i]] ** .5; C[e[ok]] = .03
        else: e = np.degrees(np.arccos(np.clip((m * g).sum(1), -1, 1))); C = np.stack([np.clip(e / 20, 0, 1), np.clip(1 - np.abs(e - 8) / 8, 0, 1) * .7, np.clip(1 - e / 6, 0, 1) * .5], 1)
        C = np.where(dos[:, None], np.array([.85, 0, .5]), C); B = np.full((H, L, 3), (.62, .66, .7)); B[ok] = C; ims.append(np.clip(B, 0, 1))
    k = int(O.get("cols", 2)); ims += [np.ones_like(ims[0])] * (-len(ims) % k); Image.fromarray((np.concatenate([np.concatenate(ims[j:j + k], 1) for j in range(0, len(ims), k)]) * 255).astype(np.uint8)).save(os.path.join(os.path.dirname(ICI), "images", "%s_%s.png" % (a[1], n))); print("image", n, int(ok.sum()), "dos", int(dos.sum()), sorted({noms[z][0] for z in np.unique(K[i][dos])})[:8])
for e in (".tri", ".drap", ".cam", ".im"):
    if os.path.exists(t + e): os.remove(t + e)
