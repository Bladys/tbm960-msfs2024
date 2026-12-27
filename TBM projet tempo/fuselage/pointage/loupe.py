"""Loupe : agrandit une zone d'une photo avec une grille graduee en pixels de la photo ENTIERE, et montre les points deja releves.
python loupe.py <photo sans .jpg> x0 y0 largeur [hauteur] [sortie.png] [points=1] [gamma=1.6] [taille=1700]
Les coordonnees lues sur la grille sont celles de la photo entiere (x vers la droite, y vers le bas)."""
import sys, os, json
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
ICI = os.path.dirname(os.path.abspath(__file__))
A = [a for a in sys.argv[1:] if "=" not in a]; O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
n, x0, y0, w = A[0], float(A[1]), float(A[2]), float(A[3]); h = float(A[4]) if len(A) > 4 else w * .7
s = A[5] if len(A) > 5 else os.path.join(ICI, "vues", n, "loupe.png"); os.makedirs(os.path.dirname(os.path.abspath(s)), exist_ok=True)
im = Image.open(os.path.join(ICI, "photos", n + ".jpg")).convert("RGB"); z = float(O.get("taille", 1700)) / max(w, h * 1.0)
c = im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))); g = float(O.get("gamma", 1))
if g != 1: c = c.point([int(255 * (i / 255) ** (1 / g)) for i in range(256)] * 3)
c = c.resize((int(w * z), int(h * z)), Image.LANCZOS if z < 4 else Image.BICUBIC); d = ImageDraw.Draw(c, "RGBA"); f = ImageFont.truetype("arial.ttf", 13)
pas = next(p for p in (1, 2, 5, 10, 20, 50, 100, 200, 500) if p * z >= 55)
k = int(x0 // pas + 1) * pas
while k < x0 + w:
    X = (k - int(x0)) * z; d.line([(X, 0), (X, c.height)], fill=(255, 255, 0, 70 if k % (5 * pas) else 150)); d.text((X + 2, 1), str(k), fill=(255, 255, 0), font=f, stroke_width=1, stroke_fill=(0, 0, 0)); k += pas
k = int(y0 // pas + 1) * pas
while k < y0 + h:
    Y = (k - int(y0)) * z; d.line([(0, Y), (c.width, Y)], fill=(0, 255, 255, 70 if k % (5 * pas) else 150)); d.text((2, Y + 1), str(k), fill=(0, 255, 255), font=f, stroke_width=1, stroke_fill=(0, 0, 0)); k += pas
p = os.path.join(ICI, "releves", n + ".json")
if O.get("points", "1") == "1" and os.path.exists(p):
    J = json.load(open(p, encoding="utf8"))
    for q, v in J.get("points", {}).items():
        X, Y = (v[0] - int(x0)) * z, (v[1] - int(y0)) * z
        if 0 <= X < c.width and 0 <= Y < c.height: d.line([(X - 9, Y), (X + 9, Y)], fill=(255, 0, 255)); d.line([(X, Y - 9), (X, Y + 9)], fill=(255, 0, 255)); d.text((X + 6, Y + 4), q, fill=(255, 120, 255), font=f, stroke_width=1, stroke_fill=(0, 0, 0))
    for q, L in J.get("courbes", {}).items():
        P = [((a - int(x0)) * z, (b - int(y0)) * z) for a, b in (u[:2] for u in L)]; d.line(P, fill=(0, 255, 0, 200), width=1); [d.ellipse((a - 2, b - 2, a + 2, b + 2), outline=(0, 255, 0)) for a, b in P]
c.save(s); print(s, c.size, "zoom %.2f" % z, "grille %d px" % pas)
