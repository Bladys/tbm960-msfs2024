from planche import *
K = Image.open(T + "ailes/recherche/photos_videos/TBM960_N330KT_2024-04-09_6000.jpg").convert("RGB")
R = Image.open(T + "ailes/recherche/photos_videos/TBM960_N961PG_2024-04-13_avant_droite_6000.jpg").convert("RGB")
N = Image.open(T + "fuselage/recherche/empennage/photos/aero25_833_960.jpg").convert("RGB")
def z(im, c, f, n):
    a = im.crop(c); a = a.resize((int(a.size[0] * f), int(a.size[1] * f)), Image.LANCZOS); a.save(W + n); print(n, a.size)
z(R, (4640, 2060, 4740, 2100), 8, "zoom_loquet_pg.png")
z(N, (3400, 620, 4000, 1000), 2, "zoom_nx_bec.png")
