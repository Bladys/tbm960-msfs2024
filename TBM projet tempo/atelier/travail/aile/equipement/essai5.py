from trc import *
np.set_printoptions(precision=2, suppress=True, linewidth=190)
c = cam("hegm")
def pose_uv(P):
    """pixels -> (x, v) sur la peau par moindres carres, depart en grille"""
    X = np.linspace(170, 192, 111); V = np.linspace(-9, 12, 211); g = np.stack(np.meshgrid(X, V, indexing="ij"), -1).reshape(-1, 2); S = G.PEAU.point(np.stack([-g[:, 0], g[:, 1]], 1)); N = G.PEAU.normale(np.stack([-g[:, 0], g[:, 1]], 1)); vis = ((c["pos"] - S) * N).sum(1) > 0; q = proj(c, S); r = []
    for p in np.asarray(P, float):
        d = np.linalg.norm(q - p, axis=1) + np.where(vis, 0, 1e6); i = np.argsort(d)[:3]; r.append([*g[i[0]], *S[i[0]], d[i[0]]])
    return np.array(r)
print("oreille : x, v, (x y a), ecart px"); print(pose_uv([(3405,1730),(3415,1725),(3425,1670),(3460,1550),(3500,1440),(3525,1380),(3590,1275)]))
print("vis grise"); print(pose_uv([(3555,1392)]))
print("bouts des boudins : bord du boudin externe"); print(pose_uv([(3670,1366),(3560,1550),(3500,1700),(3495,1760),(3540,1850),(3610,1912)]))
print("mastic"); print(pose_uv([(3407,1745),(3440,1840),(3500,1900),(3600,1950),(3750,1980),(3900,1988),(4090,1985),(4240,1990),(4335,2005)]))
