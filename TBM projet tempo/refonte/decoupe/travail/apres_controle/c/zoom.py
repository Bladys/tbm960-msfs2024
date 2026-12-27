import sys, json
from raster import *
from voir import image
from campagne import ETATS, ret
from PIL import Image, ImageDraw
POSTE = lambda: lod("POSTE", 0, PK + "/attachments/Rays/TBM960_Poste/model")
_c = {}
def scenes(et):
    if et not in _c:
        _c.clear()
        rp = Scene(refg() + [POSTE()], ETATS[et]); m = np.zeros(len(rp.X), bool); m[:len(ret)] = ret
        _c[et] = (rp, Scene(newg() + [POSTE()], ETATS[et]), m)
    return _c[et]
def zoome(liste, sortie, W=900, S=420):
    rows = []
    for k, (et, e, d, tan) in enumerate(liste):
        r, n, rm = scenes(et)
        zr, ir = render(r, e, d, tan, W, W, mask=~r.blend); zn, inn = render(n, e, d, tan, W, W, mask=~n.blend); zm, im_ = render(r, e, d, tan, W, W, mask=rm)
        h = holes(zm, zn, .002)
        ys, xs = np.nonzero(h)
        if len(ys):
            # plus grand amas : autour de la mediane
            cy, cx = int(np.median(ys)), int(np.median(xs)); half = int(max(60, min(W//2, max(np.percentile(xs,90)-np.percentile(xs,10), np.percentile(ys,90)-np.percentile(ys,10)))))
        else: cy = cx = W//2; half = W//2
        box = (max(cx-half,0), max(cy-half,0), min(cx+half,W), min(cy+half,W))
        a = image(r, ir); c = image(n, inn); b = image(n, inn, h)
        row = Image.new("RGB", (4*S, S))
        full = image(r, ir); dr = ImageDraw.Draw(full); dr.rectangle(box, outline=(255,0,0), width=4); row.paste(full.resize((S,S)), (0,0))
        for j, x in enumerate((a, c, b)): row.paste(x.crop(box).resize((S,S), Image.NEAREST), ((j+1)*S, 0))
        ImageDraw.Draw(row).text((4,4), "%d %s oeil %s" % (k, et, np.round(e,3)), fill=(255,0,0))
        rows.append(row)
        ids, cnt = np.unique(im_[h], return_counts=True); o = np.argsort(-cnt)[:3]
        print(k, et, "px", int(h.sum()), [(str(r.node[i]), str(r.mat[i]), r.X[i].mean(0).round(3).tolist(), int(v)) for i, v in zip(ids[o], cnt[o])])
    im = Image.new("RGB", (4*S, S*len(rows)))
    for k, row in enumerate(rows): im.paste(row, (0, k*S))
    im.save(sortie)
