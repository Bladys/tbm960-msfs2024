from planche import *
import glob
R = Image.open(T + "fuselage/recherche/empennage/photos/aero25_833_960.jpg").convert("RGB"); print("N14NX", R.size)
K = Image.open(T + "ailes/recherche/photos_videos/TBM960_N330KT_2024-04-09_6000.jpg").convert("RGB"); print("N330KT", K.size)
w, h = R.size
# haut de derive N14NX : cadre large pour reperer
a = R.crop((int(w * .50), int(h * .03), int(w * .80), int(h * .22))); a.thumbnail((1200, 900), Image.LANCZOS); a.save(W + "zoom_nx_haut.png"); print(a.size)
b = K.crop((4650, 980, 5350, 1500)); b.save(W + "zoom_kt_haut.png"); print(b.size)
