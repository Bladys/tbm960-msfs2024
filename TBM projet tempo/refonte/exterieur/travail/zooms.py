from planche import *
R = Image.open(T + "ailes/recherche/photos_videos/TBM960_N961PG_2024-04-13_avant_droite_6000.jpg").convert("RGB")
a = R.crop((1110, 990, 1400, 1160)); a = a.resize((a.size[0] * 4, a.size[1] * 4), Image.LANCZOS); a.save(W + "zoom_derive_h_vrai.png"); print(a.size)
b = R.crop((4640, 2040, 5110, 2260)); b = b.resize((b.size[0] * 5 // 2, b.size[1] * 5 // 2), Image.LANCZOS); b = b.point([min(255, int(255 * (i / 255) ** .55)) for i in range(256)] * 3); b.save(W + "zoom_ecope_vrai.png"); print(b.size)
