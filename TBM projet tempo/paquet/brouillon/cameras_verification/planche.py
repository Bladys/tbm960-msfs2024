# Assemble les images de rendu_cameras.py en une planche. Outil de verification, a ne pas mettre dans le paquet.
import glob, sys
from PIL import Image
f = sorted(glob.glob(sys.argv[1] + "/cam_*.png")); L, H, N = 720, 405, int(sys.argv[2]) if len(sys.argv) > 2 else 2
P = Image.new("RGB", (L * N, H * ((len(f) + N - 1) // N)), (255, 255, 255))
for i, p in enumerate(f):
    P.paste(Image.open(p).resize((L, H), Image.LANCZOS), ((i % N) * L, (i // N) * H))
P.save(sys.argv[1] + "/planche.png")
