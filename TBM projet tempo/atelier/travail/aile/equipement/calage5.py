# -*- coding: utf-8 -*-
"""N850BN recale : axe du radome tenu (cabre 2,3 deg, y -4,3), fente et bout de queue supposes symetriques autour de x 178. Donne l'empreinte du corps sur l'intrados."""
from calage3 import *
d = PH["n850"]; d["dir"] = (-.485, -.875); d["_l"] = [(a, f(), u) for a, f, u in d["lignes"]]; D = np.r_[0, .1, .25, .5, .8, 1.2, 1.8, 2.6]
d["_s"] = [(a, np.stack([np.concatenate([G.peau(X, G.a_ba(X) - k - 1e-3, "b") for k in D] + [G.peau(X, G.a_ba(X) - k - 1e-3, "h") for k in D]).reshape(-1, len(X), 3)], 0)[0].transpose(1, 0, 2), u) for a, _, X, u in d["sil"]]
CAB, Y0 = float(sys.argv[1]) if len(sys.argv) > 1 else 2.3, -4.3
c0 = json.load(open(ICI + "/cams.json"))["n850"]; R0 = np.array(c0["R"]); f0 = c0["f"]
FD_, FG_, QD, QG = (1270, 740), (1075, 963), (1414, 990), (1335, 1000)      # fente : bout droit et bout gauche ; coins du bout de queue (pixels de n850_pod)
def err(p, tout=False):
    d["f0"] = f0; o, u, ex, ey, R = radome(Y0, -CAB); cam = dict(R=rv(p[:3]) @ R0, pos=p[3:6], f=f0 * math.exp(p[6]), cx=d["w"] / 2, cy=d["h"] / 2); e = []
    for n, C, U in d["_l"]: e.append(.6 * distl(U, proj(cam, C)))
    S = surf_radome(o, u, ex, ey, R); q = proj(cam, S.reshape(-1, 3)); ce = proj(cam, (o + u * 7)[None])[0]; w_ = q - ce; an = np.arctan2(w_[:, 1], w_[:, 0]); ra = np.linalg.norm(w_, axis=1); r = []
    for z in np.asarray(d["radome"], float):
        w = z - ce; m = np.abs((an - math.atan2(w[1], w[0]) + np.pi) % (2 * np.pi) - np.pi) < .05; r.append(np.linalg.norm(w) - ra[m].max())
    e.append(np.array(r)); C = proj(cam, np.r_[S[0], S[0][:1]]); e.append(distl(d["joint"], C))
    # symetrie : milieu de la fente et milieu du bout sur x = 178 ; fente a -144.5 sur la peau
    X = coupe(cam, np.array([FD_, FG_, QD, QG], float), dans_aile, 60, 260); e.append(20 * np.array([(X[0, 0] + X[1, 0]) / 2 - 178, (X[2, 0] + X[3, 0]) / 2 - 178, X[0, 2] - X[1, 2], (X[0, 2] + X[1, 2]) / 2 + 144.5])); e = [np.nan_to_num(np.asarray(z, float), nan=200) for z in e]
    return (cam, e, X) if tout else np.concatenate(e + [np.array([p[6] * 2])])
s = least_squares(err, np.r_[0, 0, 0, c0["pos"], 0], x_scale=np.r_[.05, .05, .05, 20, 20, 20, .2], loss="soft_l1", f_scale=4.0, max_nfev=200)
cam, e, X = err(s.x, True); print("cout %.0f" % s.cost, "pos", cam["pos"], "f %.0f" % cam["f"]); [print("  ", np.round(z, 1).tolist()) for z in e]; print(X)
L = np.array([(955,425),(985,500),(1050,560),(1100,600),(1150,640),(1200,680),(1270,740),(1320,795),(1370,850),(1410,905),(1440,955),(1440,975),(1414,990),(1335,1000),(1300,998)], float); print("mastic\n", np.c_[L, coupe(cam, L, dans_aile, 60, 260)])
print("vis de la fente", coupe(cam, np.array([(1266, 783), (1144, 944)], float), dans_aile, 60, 260))
C = json.load(open(ICI + "/cams.json")); C["n850"] = dict(R=cam["R"].tolist(), pos=list(cam["pos"]), f=cam["f"], cx=cam["cx"], cy=cam["cy"], w=d["w"], h=d["h"], local="ref/n850_pod.jpg"); json.dump(C, open(ICI + "/cams.json", "w"), indent=1)
