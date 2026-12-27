# redresse une photo et le rendu fait sous la meme camera dans le plan d'un bloc (phare ou feu) : mesure directe en pouces
# plan_photo.py <etude> <vues> <vue> <photo> <sortie> <phare|feu> z u0 u1 v0 v1 ech [pas]
import sys, json, math, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, sys.argv[1])
e, vues, nom, photo, sortie, bloc = sys.argv[1:7]; z, u0, u1, v0, v1, k = map(float, sys.argv[7:13]); pas = float(sys.argv[13]) if len(sys.argv) > 13 else .5
J = json.load(open(e + "/photos_saumon.json")); q = J["vues"][nom]; c = J["cameras"][q["photo"]]; R, pos, f, W, H = np.array(c["R"]), np.array(c["pos"]), c["f"], c["w"], c["h"]
if bloc == "phare":
    P = np.array([238.073, 3.910, -137.254]); l, s, r = [math.radians(a) for a in (1.92, -1.05, 7.39)]
    src = open(e + "/partie3.py", encoding="utf-8").read(); g = {}; i = src.index("def rep_phare"); j = src.index("\n\n", i); exec("import math\nimport numpy as np\nRAD=math.pi/180\nC_PHARE, LACET, SITE, ROULIS = np.array([238.073, 3.910, -137.254]), 1.92 * RAD, -1.05 * RAD, 7.39 * RAD\n" + src[i:j], g); M = g["rep_phare"]()
else:
    M = np.eye(4); M[:3, :3] = [[.00155, -.14019, .99012], [-.05332, .98871, .14007], [-.99858, -.05301, -.00594]]; M[:3, 3] = [241.563, 4.396, -138.725]
nu, nv = int((u1 - u0) * k), int((v1 - v0) * k); U, V = np.meshgrid(u0 + (np.arange(nu) + .5) / k, v1 - (np.arange(nv) + .5) / k)
X = np.stack([U, V, np.full_like(U, z)], -1) @ M[:3, :3].T + M[:3, 3]; L = (X - pos) @ R.T; x, y = f * L[..., 0] / L[..., 2] + W / 2, f * L[..., 1] / L[..., 2] + H / 2
def lit(im, x, y):
    a = np.asarray(im.convert("RGB")).astype(float); x, y = np.clip(x, 0, a.shape[1] - 1.01), np.clip(y, 0, a.shape[0] - 1.01); i, j = x.astype(int), y.astype(int); s, t = (x - i)[..., None], (y - j)[..., None]
    return ((a[j, i] * (1 - s) + a[j, i + 1] * s) * (1 - t) + (a[j + 1, i] * (1 - s) + a[j + 1, i + 1] * s) * t).clip(0, 255).astype(np.uint8)
im = Image.open(photo); kx = im.width / W; A = Image.fromarray(lit(im, x * kx, y * kx)); r = Image.open(vues + "/r_%s.png" % nom); s = r.width / q["w"]; B = Image.fromarray(lit(r, (x - q["x0"]) * s, (y - q["y0"]) * s))
for I in (A, B):
    d = ImageDraw.Draw(I)
    for a in np.arange(math.ceil(u0 / pas) * pas, u1, pas): d.line([((a - u0) * k, 0), ((a - u0) * k, nv)], fill=(255, 60, 0) if abs(a) > 1e-6 else (255, 255, 0)); d.text(((a - u0) * k + 2, 2), "%.4g" % a, fill=(0, 255, 0))
    for a in np.arange(math.ceil(v0 / pas) * pas, v1, pas): d.line([(0, (v1 - a) * k), (nu, (v1 - a) * k)], fill=(255, 60, 0) if abs(a) > 1e-6 else (255, 255, 0)); d.text((2, (v1 - a) * k + 2), "%.4g" % a, fill=(0, 255, 0))
Q = Image.new("RGB", (nu, nv * 2 + 10), (255, 0, 255)); Q.paste(A, (0, 0)); Q.paste(B, (0, nv + 10)); Q.save(sortie, quality=93); print(sortie, Q.size)
