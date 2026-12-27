"""zc.py <dossier des rendus> <sortie.jpg> <vue> x0 y0 x1 y1 <zoom> [clair=1.0] : le vrai a gauche, notre rendu a droite, meme cadre en pixels de l'image png"""
import sys
from PIL import Image, ImageEnhance
O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); A = [a for a in sys.argv[1:] if "=" not in a]; D, S, v = A[:3]; b = tuple(int(x) for x in A[3:7]); z = float(A[7]); R = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/"
a = Image.open(R + "outils/video_moteur/v%s.png" % v).convert("RGB"); r = Image.open(D + "/r_v%s.png" % v).convert("RGB").resize(a.size, Image.LANCZOS); w, h = int((b[2] - b[0]) * z), int((b[3] - b[1]) * z); T = Image.new("RGB", (2 * w + 10, h), "white")
for i, q in enumerate((a, r)): T.paste(ImageEnhance.Brightness(q.crop(b).resize((w, h), Image.LANCZOS)).enhance(float(O.get("clair", 1)) * (float(O.get("nous", 1)) if i else 1)), (i * (w + 10), 0))
T.save(S, quality=92); print(S, T.size)
