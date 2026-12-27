# flanc du caisson redresse : 60 px par pouce ; photos 877 et 906, memes bornes
from atelier import *
def redresse(vue, im, x, s0, s1, y0, y1, k=60):
    W, H = int((s1 - s0) * k), int((y1 - y0) * k); S, Y = np.meshgrid(s0 + (np.arange(W) + .5) / k, y1 - (np.arange(H) + .5) / k); P = np.c_[np.full(S.size, x), Y.ravel(), S.ravel()]
    q, z = pix(vue, P); f = im.width / Image.open(VD + "v%s.png" % vue).width; q = q * f; a = np.asarray(im.convert("RGB"), float); u = np.clip(q[:, 0] - .5, 0, im.width - 1.01); v = np.clip(q[:, 1] - .5, 0, im.height - 1.01); i, j = u.astype(int), v.astype(int); du, dv = (u - i)[:, None], (v - j)[:, None]
    o = a[j, i] * (1 - du) * (1 - dv) + a[j, i + 1] * du * (1 - dv) + a[j + 1, i] * (1 - du) * dv + a[j + 1, i + 1] * du * dv
    ok = (q[:, 0] >= 0) & (q[:, 1] >= 0) & (q[:, 0] < im.width) & (q[:, 1] < im.height); o[~ok] = 60; return Image.fromarray(o.reshape(H, W, 3).clip(0, 255).astype(np.uint8))
if __name__ == "__main__":
    D = [redresse(v, Image.open(VD + "v%s.png" % v), 22.68, 55.6, 63.4, -5.6, 1.7, 100) for v in ("877", "906")] + [redresse("877", Image.open("refonte/tuyaux/images/avant_r_v877.png"), 22.68, 55.6, 63.4, -5.6, 1.7, 100)]
    W = sum(i.width for i in D) + 20; o = Image.new("RGB", (W, D[0].height), "white"); x = 0
    for i in D: o.paste(i, (x, 0)); x += i.width + 10
    o.save(REF + "flanc.jpg", quality=92); print(o.size)
