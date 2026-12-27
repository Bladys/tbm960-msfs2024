from com import *
import collections
INVIS = ("TBM960_ZONE_DE_CLIC", "TBM960_COLLISION")
def pose_over(g, fr):
    over = collections.defaultdict(dict)
    for a in g.d.get("animations", []):
        f = fr.get(a["name"])
        if f is None: continue
        ch = anim(g, a)
        t0 = min(v[0].min() for v in ch.values()); t1 = max(v[0].max() for v in ch.values()); t = t0 + f * (t1 - t0)
        for (ni, path), (T, V, interp) in ch.items():
            if len(T) == 1 or t <= T[0]: v = V[0]
            elif t >= T[-1]: v = V[-1]
            else:
                j = np.searchsorted(T, t) - 1; u = (t - T[j]) / (T[j+1] - T[j]); v0, v1 = V[j], V[j+1]
                if path == "rotation" and np.dot(v0, v1) < 0: v1 = -v1
                v = v0 if interp == "STEP" else v0 * (1-u) + v1 * u
            if path == "rotation": v = v / np.linalg.norm(v)
            over[ni][path] = v
    return over
class Scene:
    """triangles du monde d'un ensemble de glTF, dans un etat donne"""
    def __init__(s, gs, fr={}, skip=("GPU_CABLE",)):
        X, two, blend, mats, nodes, modi = [], [], [], [], [], []
        for mi, g in enumerate(gs):
            over = pose_over(g, fr); memo = {}
            for i, n in enumerate(g.nodes):
                if "mesh" not in n or g.name(i).startswith(skip): continue
                W = world(g, i, over, memo); sk = n.get("skin")
                if sk is not None:
                    S = g.d["skins"][sk]; ib = g.acc(S["inverseBindMatrices"]).astype(float).reshape(-1, 4, 4).transpose(0, 2, 1)
                    JM = np.array([world(g, j, over, memo) @ ib[k] for k, j in enumerate(S["joints"])])
                for p in g.prims(i):
                    m = g.d["materials"][p["material"]]; nm = m["name"]
                    if nm in INVIS: continue
                    T = g.tri(p)
                    if not len(T): continue
                    P = g.acc(p["attributes"]["POSITION"])[:, :3].astype(float)
                    if sk is not None:
                        J4 = g.acc(p["attributes"]["JOINTS_0"]).astype(int); W4 = g.acc(p["attributes"]["WEIGHTS_0"]).astype(float)
                        if g.d["accessors"][p["attributes"]["WEIGHTS_0"]]["componentType"] in (5121, 5123): W4 = W4 / W4.sum(1)[:, None]
                        Mv = (JM[J4] * W4[:, :, None, None]).sum(1); Q = np.einsum("vij,vj->vi", Mv[:, :3, :3], P) + Mv[:, :3, 3]
                    else: Q = P @ W[:3, :3].T + W[:3, 3]
                    X.append(Q[T]); k = len(T)
                    two.append(np.full(k, bool(m.get("doubleSided")))); blend.append(np.full(k, m.get("alphaMode") == "BLEND"))
                    mats.append(np.full(k, nm)); nodes.append(np.full(k, g.name(i))); modi.append(np.full(k, mi))
        s.X = np.concatenate(X); s.two = np.concatenate(two); s.blend = np.concatenate(blend); s.mat = np.concatenate(mats); s.node = np.concatenate(nodes); s.mod = np.concatenate(modi)
        s.N = np.cross(s.X[:, 1] - s.X[:, 0], s.X[:, 2] - s.X[:, 0])
        s.lo = s.X.min(1); s.hi = s.X.max(1); s.cen = (s.lo + s.hi) / 2; s.rad = np.linalg.norm(s.hi - s.lo, axis=1) / 2
def basis(eye, look):
    f = np.asarray(look, float); f = f / np.linalg.norm(f)
    r = np.cross(f, (0, 1, 0))       # x a gauche, z vers le nez : droite = f x haut
    if np.linalg.norm(r) < 1e-4: r = np.array((-1.0, 0, 0))
    r /= np.linalg.norm(r); u = np.cross(r, f)
    return np.array([r, u, f])
def render(s, eye, look, tan, W, H, mask=None, near=.02):
    """z-buffer : profondeur (inf si rien) et numero du triangle"""
    B = basis(eye, look); eye = np.asarray(eye, float)
    rel = s.cen - eye; c = rel @ B.T; tx, ty = tan, tan * H / W
    vis = (c[:, 2] > -s.rad) & (np.abs(c[:, 0]) - c[:, 2] * tx <= s.rad * np.sqrt(1 + tx * tx)) & (np.abs(c[:, 1]) - c[:, 2] * ty <= s.rad * np.sqrt(1 + ty * ty))
    if mask is not None: vis &= mask
    vis &= s.two | (np.einsum("ij,ij->i", s.N, s.X[:, 0] - eye) < 0)
    ids = np.nonzero(vis)[0]
    V = (s.X[ids] - eye) @ B.T
    beh = V[:, :, 2] < near; nb = beh.sum(1)
    tris = [V[nb == 0]]; tid = [ids[nb == 0]]
    for k in (1, 2):
        sel = np.nonzero(nb == k)[0]
        if not len(sel): continue
        T = V[sel]; b = beh[sel]
        lone = np.argmax(b if k == 1 else ~b, axis=1)
        order = np.stack([lone, (lone + 1) % 3, (lone + 2) % 3], 1)
        T = np.take_along_axis(T, order[:, :, None], 1); a, q, r = T[:, 0], T[:, 1], T[:, 2]
        ip = lambda p0, p1: p0 + (p1 - p0) * ((near - p0[:, 2]) / (p1[:, 2] - p0[:, 2]))[:, None]
        aq, ar = ip(a, q), ip(a, r)
        if k == 1:   # a derriere
            tris += [np.stack([aq, q, r], 1), np.stack([aq, r, ar], 1)]; tid += [ids[sel], ids[sel]]
        else:        # a devant
            tris += [np.stack([a, aq, ar], 1)]; tid += [ids[sel]]
    V = np.concatenate(tris); tid = np.concatenate(tid)
    iz = 1.0 / V[:, :, 2]
    sx = (V[:, :, 0] * iz / tx + 1) * W / 2; sy = (1 - V[:, :, 1] * iz / ty) * H / 2
    x0 = np.clip(np.ceil(sx.min(1) - .5), 0, W).astype(np.int64); x1 = np.clip(np.floor(sx.max(1) - .5) + 1, 0, W).astype(np.int64)
    y0 = np.clip(np.ceil(sy.min(1) - .5), 0, H).astype(np.int64); y1 = np.clip(np.floor(sy.max(1) - .5) + 1, 0, H).astype(np.int64)
    bw = x1 - x0; bh = y1 - y0
    area = (sx[:, 1] - sx[:, 0]) * (sy[:, 2] - sy[:, 0]) - (sx[:, 2] - sx[:, 0]) * (sy[:, 1] - sy[:, 0])
    ok = (bw > 0) & (bh > 0) & (np.abs(area) > 1e-10)
    sx, sy, iz, x0, y0, bw, bh, area, tid = (a[ok] for a in (sx, sy, iz, x0, y0, bw, bh, area, tid))
    zb = np.zeros(W * H); ib = np.full(W * H, -1, np.int64)
    n = bw * bh; cum = np.cumsum(n); start = 0
    while start < len(n):
        base = cum[start - 1] if start else 0
        end = max(start + 1, np.searchsorted(cum, base + 1_200_000, "right"))
        k = n[start:end]; t = np.repeat(np.arange(start, end), k)
        off = np.arange(k.sum()) - np.repeat(np.cumsum(k) - k, k)
        px = x0[t] + off % bw[t]; py = y0[t] + off // bw[t]
        cx = px + .5; cy = py + .5
        w0 = (sx[t, 2] - sx[t, 1]) * (cy - sy[t, 1]) - (sy[t, 2] - sy[t, 1]) * (cx - sx[t, 1])
        w1 = (sx[t, 0] - sx[t, 2]) * (cy - sy[t, 2]) - (sy[t, 0] - sy[t, 2]) * (cx - sx[t, 2])
        ar = area[t]; w0 /= ar; w1 /= ar; w2 = 1 - w0 - w1
        ins = (w0 >= -1e-7) & (w1 >= -1e-7) & (w2 >= -1e-7)
        t, px, py, w0, w1, w2 = (a[ins] for a in (t, px, py, w0, w1, w2))
        d = w0 * iz[t, 0] + w1 * iz[t, 1] + w2 * iz[t, 2]
        pi = py * W + px
        np.maximum.at(zb, pi, d)
        win = d >= zb[pi]
        ib[pi[win]] = tid[t[win]]
        start = end
    z = np.where(zb > 0, 1.0 / np.maximum(zb, 1e-30), np.inf)
    return z.reshape(H, W), ib.reshape(H, W)
def holes(zr, zn, tol=.003):
    with np.errstate(invalid="ignore"):
        h = np.isfinite(zr) & ~(zn <= zr + tol)
    b = h[:-1, :-1] & h[1:, :-1] & h[:-1, 1:] & h[1:, 1:]      # au moins 2 x 2 pixels : ignore les aretes
    full = np.zeros_like(h); 
    for dy in (0, 1):
        for dx in (0, 1): full[dy:dy + b.shape[0], dx:dx + b.shape[1]] |= b
    return full
def refg(k=0): return [lod("FUSELAGE", k, REF)]
def newg(ks=(0,0,0,0)): return [lod(m, k, PK + "/attachments/Rays/TBM960_%s/model" % m.capitalize()) for m, k in zip(MODS, ks)]
