import sys, runpy, numpy as np
U = sys.argv[1]; sys.argv = [sys.argv[0], U]; P = runpy.run_path(U + "/pitot_cal.py"); proj, yb = P["proj"], P["yb"]
from PIL import Image, ImageDraw, ImageFont
f13 = ImageFont.truetype("arial.ttf", 14); R = []
for n, h in (("riat_g", 34), ("fbnv_d", 34), ("n850", 38)):
    im, f = proj(n); X = np.array([[147.2, 0, -164.6]]); X[0, 1] = yb(X)[0] - 1.6; c = f(X)[0]; b = [int(c[0] - h), int(c[1] - h), int(c[0] + h), int(c[1] + h)]; z = 13; q = im.crop(b).resize((2 * h * z, 2 * h * z), Image.BICUBIC); a = np.asarray(q, float); lo, hi = np.percentile(a, [1, 99.5]); q = Image.fromarray(np.uint8(np.clip((a - lo) / (hi - lo), 0, 1) ** .8 * 255)); d = ImageDraw.Draw(q)
    for i in range(b[0] - b[0] % 5 + 5, b[2], 5): u = (i - b[0]) * z; d.line([(u, 0), (u, q.height)], fill=(255, 0, 0) if i % 10 == 0 else (150, 60, 60), width=1); (d.text((u + 2, 2), str(i), fill=(255, 255, 0), font=f13) if i % 10 == 0 else None)
    for i in range(b[1] - b[1] % 5 + 5, b[3], 5): v = (i - b[1]) * z; d.line([(0, v), (q.width, v)], fill=(255, 0, 0) if i % 10 == 0 else (150, 60, 60), width=1); (d.text((2, v + 2), str(i), fill=(255, 255, 0), font=f13) if i % 10 == 0 else None)
    q.save(U + "/ref/pz_%s.png" % n); print(n, b, q.size)
