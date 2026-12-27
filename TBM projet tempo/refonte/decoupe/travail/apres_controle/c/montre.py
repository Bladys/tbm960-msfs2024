import sys, json
from raster import *
from voir import image
from campagne import ETATS, ret
from PIL import Image, ImageDraw
def montre(liste, sortie, W=500):
    """liste : (etat, eye, look, tan)"""
    cache = {}; rows = []
    for k, (et, e, d, tan) in enumerate(liste):
        if et not in cache: cache[et] = (Scene(refg(), ETATS[et]), Scene(newg(), ETATS[et]))
        r, n = cache[et]
        zr, ir = render(r, e, d, tan, W, W, mask=~r.blend); zn, inn = render(n, e, d, tan, W, W, mask=~n.blend)
        zm, _ = render(r, e, d, tan, W, W, mask=ret)
        h = holes(zm, zn, .002)
        two = r.two; r.two = np.ones(len(r.X), bool); _, i2 = render(r, e, d, tan, W, W, mask=~r.blend); r.two = two
        t = i2.copy(); back = np.zeros(t.shape, bool); m = t >= 0; back[m] = np.einsum("ij,ij->i", r.N[t[m]], r.X[t[m], 0] - np.asarray(e)) >= 0
        a = image(r, ir); b = image(n, inn, h); c = image(n, inn)
        row = Image.new("RGB", (3 * W, W)); row.paste(a, (0, 0)); row.paste(c, (W, 0)); row.paste(b, (2 * W, 0))
        dr = ImageDraw.Draw(row); dr.text((4, 4), "%d %s oeil %s vers %s ; dos vus %.0f%%" % (k, et, np.round(e, 2), np.round(np.asarray(d) / np.linalg.norm(d), 2), 100 * back.mean()), fill=(255, 0, 0))
        rows.append(row)
        ids, cnt = np.unique(zr[h] if False else render(r, e, d, tan, W, W, mask=ret)[1][h], return_counts=True)
        o = np.argsort(-cnt)[:5]
        print(k, et, "pixels", int(h.sum()), "dos %.2f" % back.mean(), [(str(r.node[i]), str(r.mat[i]), r.X[i].mean(0).round(3).tolist(), int(v)) for i, v in zip(ids[o], cnt[o])])
    im = Image.new("RGB", (3 * W, W * len(rows)))
    for k, row in enumerate(rows): im.paste(row, (0, k * W))
    im.save(sortie)
def pires(etat, n=4, labs=None):
    d = json.load(open("camp_%s.json" % etat)); 
    cams = {}
    from campagne import cameras
    r = np.random.default_rng(100 + list(ETATS).index(etat)); C = cameras(r, 230)
    res = sorted(d["res"], key=lambda x: -x[2])
    out = []
    for lab, k, c in res:
        if labs and not any(lab.startswith(l) for l in labs): continue
        out.append((etat, C[k][1], C[k][2], C[k][3]))
        if len(out) >= n: break
    return out, [x for x in res if x[2] > 4]
if __name__ == "__main__":
    etat = sys.argv[1]; L, res = pires(etat, int(sys.argv[2]))
    print(res)
    montre(L, "pires_%s.png" % etat)
