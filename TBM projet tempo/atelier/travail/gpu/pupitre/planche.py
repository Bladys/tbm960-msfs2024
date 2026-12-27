# assemble des rendus en une planche : planche.py <dossier> <sortie> <colonnes> nom1 nom2 ...
import sys
from PIL import Image
d, s, c, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4:]; I = [Image.open(f"{d}/{k}.png").convert("RGB") for k in n]; w, h = I[0].size
S = Image.new("RGB", (c * w, ((len(I) + c - 1) // c) * h))
for i, k in enumerate(I): S.paste(k.resize((w, h)), ((i % c) * w, (i // c) * h))
S.save(f"{d}/{s}.png"); print(S.size)
