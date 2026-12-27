from planche import *
N = Image.open(T + "fuselage/recherche/empennage/photos/aero25_833_960.jpg").convert("RGB")
R = Image.open(T + "ailes/recherche/photos_videos/TBM960_N961PG_2024-04-13_avant_droite_6000.jpg").convert("RGB")
def z(im, c, f, n):
    a = im.crop(c); a = a.resize((int(a.size[0] * f), int(a.size[1] * f)), Image.LANCZOS); a.save(W + n); print(n, a.size)
z(N, (2650, 550, 3500, 1150), 1.4, "zoom_nx_vis.png")
z(R, (1190, 1110, 1420, 1260), 5, "zoom_pg_vis.png")
