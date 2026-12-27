"""mosa.py <sortie> <n par ligne> <largeur> <fichiers de vues/ sans extension ...> : mosaique de rendus."""
import sys; from PIL import Image, ImageDraw
V = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction/vues/"; so, n, la = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); T = []
for a in sys.argv[4:]:
    im = Image.open(V + a + ".png").convert("RGB"); im = im.resize((la, round(im.height * la / im.width)), Image.LANCZOS); ImageDraw.Draw(im).text((8, 6), a, fill=(255, 255, 0)); T.append(im)
L = [T[i:i + n] for i in range(0, len(T), n)]; H = [max(i.height for i in l) for l in L]; W = Image.new("RGB", (n * la + 6 * (n - 1), sum(H) + 6 * (len(H) - 1)), "white"); y = 0
for l, h in zip(L, H):
    for j, i in enumerate(l): W.paste(i, (j * (la + 6), y))
    y += h + 6
W.save(V + so, quality=90); print(W.size)
