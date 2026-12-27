"""mosaique.py dossier sortie largeur colonnes nom,nom,... : images d'un dossier en grille, nom ecrit"""
import sys; from PIL import Image, ImageDraw
d, s, W, c, N = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5].split(",")
A = []
for n in N: i = Image.open(d + "/" + n + ".png").convert("RGB"); i = i.resize((W, round(i.height * W / i.width)), Image.LANCZOS); ImageDraw.Draw(i).text((6, 4), n, fill=(255, 60, 0)); A.append(i)
H = [max(i.height for i in A[k:k + c]) for k in range(0, len(A), c)]; O = Image.new("RGB", (c * (W + 6), sum(H) + 6 * len(H)), (60, 60, 60)); y = 0
for r in range(len(H)):
    for k, i in enumerate(A[r * c:r * c + c]): O.paste(i, (k * (W + 6), y))
    y += H[r] + 6
O.save(s, quality=93); print(O.size)
