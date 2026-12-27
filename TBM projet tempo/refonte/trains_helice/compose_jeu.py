# -*- coding: utf-8 -*-
"""deux planches de preuve : (1) niveaux du train avant contre la capture du jeu ; (2) notre avion et le 930 dans le jeu"""
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 19); FG = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 21)
J = Image.open("travail/jeuniv_avant.png").convert("RGB"); l = (J.width - 30) // 4; P = [J.crop((k * (l + 10), 32, k * (l + 10) + l, J.height)) for k in range(4)]
H = 560; e = H / P[0].height; Q = [p.resize((int(p.width * e), H), Image.LANCZOS) for p in P]; T = ["Niveau 0 (vu a moins de 2 a 3 m) : 185 240 triangles", "Niveau 1 (jusqu'a 7 a 9 m) : 56 272", "Niveau 2 (au dela, jusqu'a 23 a 33 m) : 13 422", "Capture du joueur, a 13 m : c'est le niveau 2"]
L = sum(q.width for q in Q) + 30; Z = 380; o = Image.new("RGB", (L, H + 34 + Z + 40), (20, 20, 20)); d = ImageDraw.Draw(o); x = 0
for q, t in zip(Q, T): o.paste(q, (x, 34)); d.text((x + 6, 7), t, font=F, fill=(255, 255, 255)); x += q.width + 10
# gros plans : moyeu et pneu, bras a galet ; memes endroits sur le niveau 0, le niveau 2 et la capture (decalage de la capture mesure sur l'axe de roue)
def g(p, b): c = p.crop(b); return c.resize((int(c.width * Z / c.height), Z), Image.LANCZOS)
W = [(P[0], (20, 440, 250, 640)), (P[2], (20, 440, 250, 640)), (P[3], (20, 400, 250, 600)), (P[0], (430, 30, 560, 190)), (P[2], (430, 30, 560, 190)), (P[3], (430, 10, 560, 170))]
x = 0; y = H + 34 + 34; N = ["niveau 0", "niveau 2 : trou dans le pneu, ecrou casse", "capture du jeu", "niveau 0", "niveau 2 : bras casse", "capture du jeu"]; R = [g(*w) for w in W]; k = min(1., (L - 50) / sum(r.width for r in R)); R = [r.resize((int(r.width * k), int(r.height * k)), Image.LANCZOS) for r in R]
for r, t in zip(R, N): o.paste(r, (x, y)); d.text((x + 4, y - 26), t, font=F, fill=(255, 220, 120)); x += r.width + 10
o.crop((0, 0, L, y + R[0].height)).save("cmp_jeu_niveaux.jpg", quality=90); print(o.size)
A = [Image.open("travail/jeu930_%s.png" % n).convert("RGB") for n in ("avant", "principal", "helice")]; h = 470; A = [a.resize((int(a.width * h / a.height), h), Image.LANCZOS) for a in A]; L = max(A[0].width, A[1].width + A[2].width + 12); o = Image.new("RGB", (L, 2 * h + 12), (20, 20, 20)); o.paste(A[0], (0, 0)); o.paste(A[1], (0, h + 12)); o.paste(A[2], (A[1].width + 12, h + 12)); o.save("cmp_jeu_930.jpg", quality=90); print(o.size)
