# paire.py <sortie.png> x0,y0,x1,y1 <notre photo_b.png> [haut] : meme cadre de la photo officielle b et de notre image a la meme camera, cote a cote
import sys
from PIL import Image
P = Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/photos/daher_trappe_basse_b.jpg").convert("RGB"); B = tuple(int(v) for v in sys.argv[2].split(",")); Q = Image.open(sys.argv[3]).convert("RGB"); k = Q.width / 1500; H = int(sys.argv[4]) if len(sys.argv) > 4 else 900
a = P.crop(B); b = Q.crop(tuple(int(v * k) for v in B)); w = int(H * (B[2] - B[0]) / (B[3] - B[1])); a, b = (i.resize((w, H), Image.LANCZOS) for i in (a, b)); S = Image.new("RGB", (2 * w + 12, H), (255, 0, 255)); S.paste(a, (0, 0)); S.paste(b, (w + 12, 0)); S.save(sys.argv[1]); print(S.size)
