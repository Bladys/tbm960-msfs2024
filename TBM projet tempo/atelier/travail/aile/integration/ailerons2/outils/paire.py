# avant / apres cote a cote : <dossier vues> <sortie> <noms...> ; option h=<hauteur>
import sys; from PIL import Image
V, S = sys.argv[1:3]; N = [x for x in sys.argv[3:] if "=" not in x]; R = []
for n in N:
    a, b = [Image.open(V + d + n + ".png").convert("RGB") for d in ("/avant/", "/")]; P = Image.new("RGB", (a.width + b.width + 8, a.height), (255, 0, 0)); P.paste(a, (0, 0)); P.paste(b, (a.width + 8, 0)); R.append(P)
W = max(r.width for r in R); P = Image.new("RGB", (W, sum(r.height + 8 for r in R)), (255, 0, 0)); y = 0
for r in R: P.paste(r, (0, y)); y += r.height + 8
k = min(1, 2000 / P.width); P = P.resize((int(P.width * k), int(P.height * k)), Image.LANCZOS); P.save(S); print(P.size)
