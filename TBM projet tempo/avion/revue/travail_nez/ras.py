import numpy as np, json, os
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
from gl import G, D
I = .0254
def rq(q):
    x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
class M:
    def __init__(s, f):
        s.g = G(f); s.j = s.g.j; s.J = s.j["nodes"]; s.par = {c: i for i, n in enumerate(s.J) for c in n.get("children", [])}; s.trs = {}
    def anim(s, nom, fr):
        for a in s.j.get("animations", []):
            if a["name"] != nom: continue
            for c in a["channels"]:
                sm = a["samplers"][c["sampler"]]; t = s.g.acc(sm["input"]).ravel(); v = s.g.acc(sm["output"]).astype(float); x = t[0] + fr * (t[-1] - t[0]); k = min(max(np.searchsorted(t, x) - 1, 0), len(t) - 2) if len(t) > 1 else 0; u = (x - t[k]) / max(t[min(k + 1, len(t) - 1)] - t[k], 1e-9) if len(t) > 1 else 0
                p, q = v[k], v[min(k + 1, len(t) - 1)]
                if c["target"]["path"] == "rotation" and p @ q < 0: q = -q
                r = p + (q - p) * u; s.trs[(c["target"]["node"], c["target"]["path"])] = r / np.linalg.norm(r) if c["target"]["path"] == "rotation" else r
    def W(s, i):
        n = s.J[i]; m = np.eye(4); q = s.trs.get((i, "rotation"), n.get("rotation", [0, 0, 0, 1])); m[:3, :3] = rq(q) * np.array(s.trs.get((i, "scale"), n.get("scale", [1, 1, 1])), float); m[:3, 3] = s.trs.get((i, "translation"), n.get("translation", [0, 0, 0]))
        return s.W(s.par[i]) @ m if i in s.par else m
    def pieces(s, sans=()):
        out = []
        for i, n in enumerate(s.J):
            if "mesh" not in n or n["name"] in sans: continue
            for p in s.j["meshes"][n["mesh"]]["primitives"]:
                a = p["attributes"]; P = s.g.acc(a["POSITION"]).astype(float); N = s.g.acc(a["NORMAL"]).astype(float); F = s.g.acc(p["indices"]).reshape(-1, 3).astype(int)
                if "skin" in n:
                    sk = s.j["skins"][n["skin"]]; B = s.g.acc(sk["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1); K = np.stack([s.W(k) @ b for k, b in zip(sk["joints"], B)]); jt = s.g.acc(a["JOINTS_0"]).astype(int); w = s.g.acc(a["WEIGHTS_0"]).astype(float); w = w / w.sum(1, keepdims=True); T = np.einsum("ij,ijkl->ikl", w, K[jt]); P = np.einsum("ijk,ik->ij", T[:, :3, :3], P) + T[:, :3, 3]; N = np.einsum("ijk,ik->ij", T[:, :3, :3], N)
                else:
                    T = s.W(i); P = P @ T[:3, :3].T + T[:3, 3]; N = N @ T[:3, :3].T
                mt = s.j["materials"][p["material"]]; tx = mt.get("pbrMetallicRoughness", {}).get("baseColorTexture"); im = s.j["images"][s.j["textures"][tx["index"]]["source"]]["uri"] if tx else None
                out.append((n["name"], mt["name"], P / I, N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None], F, s.g.acc(a["TEXCOORD_0"]), im, mt.get("doubleSided", False), mt.get("alphaMode", "OPAQUE")))
        return out
_T = {}
def tex(u):
    if u not in _T:
        im = Image.open(os.path.join(D, u)); _T[u] = np.asarray(im.convert("RGBA"))
    return _T[u]
def rendu(ps, oeil, cible, fov, w, h, sortie, dos="cache", up=(0, 1, 0), fond=(150, 170, 190)):
    """dos : cache (comme le simulateur) ou rouge (faces vues de dos peintes en magenta)"""
    e = np.array(oeil, float); f = np.array(cible, float) - e; f /= np.linalg.norm(f); r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f); k = w / 2 / np.tan(np.radians(fov) / 2)
    Z = np.full(w * h, np.inf); C = np.tile(np.array(fond, float), (w * h, 1)); ID = np.full(w * h, -1); L = np.array([.35, .8, .45]); L /= np.linalg.norm(L); L2 = -f
    for ip, (nom, mat, P, N, F, U, im, ds, al) in enumerate(ps):
        Q = P - e; V = np.stack([Q @ r, Q @ u, Q @ f], 1); zf = V[F][:, :, 2]; ok = (zf > .5).all(1); F1 = F[ok]
        if not len(F1): continue
        S = np.stack([w / 2 + k * V[:, 0] / np.maximum(V[:, 2], .01), h / 2 - k * V[:, 1] / np.maximum(V[:, 2], .01)], 1); s = S[F1]; mn, mx = s.min(1), s.max(1); ok = (mx[:, 0] > 0) & (mn[:, 0] < w) & (mx[:, 1] > 0) & (mn[:, 1] < h); F1, s = F1[ok], s[ok]
        ar = (s[:, 1, 0] - s[:, 0, 0]) * (s[:, 2, 1] - s[:, 0, 1]) - (s[:, 2, 0] - s[:, 0, 0]) * (s[:, 1, 1] - s[:, 0, 1]); devant = ar < 0
        if dos == "cache" and not ds: F1, s, devant = F1[devant], s[devant], devant[devant]
        if not len(F1): continue
        T = tex(im) if im else np.full((4, 4, 4), 180, np.uint8); th, tw = T.shape[:2]; e3 = np.stack([np.linalg.norm(s[:, a] - s[:, b], axis=1) for a, b in ((1, 2), (2, 0), (0, 1))], 1); ka = e3.argmin(1); F1 = np.stack([F1[np.arange(len(F1)), (ka + d) % 3] for d in range(3)], 1); G_ = np.array([1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 96, 128, 192, 256, 384, 512, 768, 1024, 1536, 2048, 3000])
        nl = G_[np.minimum(np.searchsorted(G_, np.sort(e3, 1)[:, 2] * 1.3), len(G_) - 1)]; nc = G_[np.minimum(np.searchsorted(G_, e3.min(1) * 1.3), len(G_) - 1)]; cle = nl * 10000 + nc
        for q in np.unique(cle):
            t = np.nonzero(cle == q)[0]; i, jj = np.meshgrid((np.arange(q // 10000) + .5) / (q // 10000), (np.arange(q % 10000) + .5) / (q % 10000), indexing="ij"); i, jj = i.ravel(), jj.ravel(); b = np.stack([1 - i, i * (1 - jj), i * jj], 1); pas = max(1, 2000000 // len(b))
            for z0 in range(0, len(t), pas):
                tt = t[z0:z0 + pas]; ff = F1[tt]; pv = np.einsum("pb,tbk->tpk", b, V[ff]).reshape(-1, 3); x = w / 2 + k * pv[:, 0] / pv[:, 2]; y = h / 2 - k * pv[:, 1] / pv[:, 2]; m = (x >= 0) & (x < w) & (y >= 0) & (y < h)
                if not m.any(): continue
                pix = y[m].astype(int) * w + x[m].astype(int); z = pv[m, 2]; uv = np.einsum("pb,tbk->tpk", b, U[ff].astype(float)).reshape(-1, 2)[m]; nn = np.einsum("pb,tbk->tpk", b, N[ff]).reshape(-1, 3)[m]; dv = np.repeat(devant[tt], len(b))[m]
                o = np.argsort(z, kind="stable"); pix, z, uv, nn, dv = pix[o], z[o], uv[o], nn[o], dv[o]; pp, fi = np.unique(pix, return_index=True); z, uv, nn, dv = z[fi], uv[fi], nn[fi], dv[fi]; g2 = z < Z[pp] - 1e-5; pp, z, uv, nn, dv = pp[g2], z[g2], uv[g2], nn[g2], dv[g2]
                if not len(pp): continue
                c = T[np.clip((uv[:, 1] % 1) * th, 0, th - 1).astype(int), np.clip((uv[:, 0] % 1) * tw, 0, tw - 1).astype(int)].astype(float)
                if al != "OPAQUE":
                    g3 = c[:, 3] > 110; pp, z, uv, nn, dv, c = pp[g3], z[g3], uv[g3], nn[g3], dv[g3], c[g3]
                nn = nn / np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]; sh = .42 + .5 * np.clip(nn @ L, 0, 1) + .28 * np.clip(nn @ L2, 0, 1); cc = c[:, :3] * sh[:, None]; cc[~dv] = [255, 0, 255]; Z[pp] = z; C[pp] = cc; ID[pp] = ip
    Image.fromarray(np.clip(C, 0, 255).astype(np.uint8).reshape(h, w, 3)).save(sortie); return ID.reshape(h, w), Z.reshape(h, w)
