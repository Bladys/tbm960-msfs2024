# planche : <dossier> <sortie> <colonnes> <largeur> noms... (sans extension)
import sys; from PIL import Image, ImageDraw
D, S, n, w = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); I = []
for q in sys.argv[5:]:
    i = Image.open(D + "/" + q + ".png").convert("RGB"); i = i.resize((w, int(i.height * w / i.width)), 1); d = ImageDraw.Draw(i); d.rectangle((0, 0, 7 * len(q) + 6, 13), fill=(0, 0, 0)); d.text((3, 1), q, fill=(255, 255, 0)); I.append(i)
H = [max(i.height for i in I[a:a + n]) for a in range(0, len(I), n)]; o = Image.new("RGB", (n * w, sum(H)))
for k, i in enumerate(I): o.paste(i, ((k % n) * w, sum(H[:k // n])))
o.save(S, quality=92); print(S, o.size)
