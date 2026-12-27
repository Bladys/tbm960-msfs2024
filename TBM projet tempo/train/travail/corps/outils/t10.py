from trace import *
J = json.load(open(TR + "/cameras.json")); print(list(J.keys())); v = json.load(open(TR + "/vues.json"))["gar_haut"]; print(v); c = J[v["photo"]]
R, t = np.array(c["R"], float), np.array(c["t"], float); T = K.T2H; Rt = T[:3, :3].T
def rayon(u, w):
    X = np.array([(u - c["c"][0]) / c["f"], (w - c["c"][1]) / c["f"], 1.0]); C = -R.T @ t; d = R.T @ X; return Rt @ (C - T[:3, 3]), Rt @ (d / np.linalg.norm(d))
def sur(u, w, ax, val):
    C, d = rayon(u, w); i = "XYZ".index(ax); return C + d * (val - C[i]) / d[i]
def cyl(u, w, r, cy=21.95, cz=2.55):                      # rencontre avec le cylindre d'axe X
    C, d = rayon(u, w); a = d[1] ** 2 + d[2] ** 2; b = 2 * ((C[1] - cy) * d[1] + (C[2] - cz) * d[2]); q = (C[1] - cy) ** 2 + (C[2] - cz) ** 2 - r * r; D = b * b - 4 * a * q
    return None if D < 0 else C + d * (-b - D ** .5) / (2 * a)
print("oeil", rayon(200, 100)[0])
for r in (.95, 1.0, 1.05): print("boulon petite oreille r", r, cyl(221.3, 122.3, r))
for n, q in dict(haut=(222, 119.5), g=(218, 119.8), d=(226, 119.8), trou=(228.3, 129.5), trouh=(228.3, 124.5), troub=(228.3, 134.5)).items(): print(n, "Z=2.55", sur(*q, "Z", 2.55).round(2), "X=1.45", sur(*q, "X", 1.45).round(2), "X=1.1", sur(*q, "X", 1.1).round(2))
print("grande oreille", {k: sur(*q, "Z", 2.55).round(2).tolist() for k, q in dict(hg=(184, 117.5), hd=(196, 117.5)).items()})
im = Image.open(TR + "/garantie.png").convert("RGB"); b = (165, 90, 285, 200); im.crop(b).resize((120 * 14, 110 * 14), Image.LANCZOS).save(TR + "/travail/corps/ref/gar_zoom.jpg", quality=92)
