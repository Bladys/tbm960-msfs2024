from PIL import Image, ImageOps
D = "../../pause_2412/retour_2512/"; A = Image.open(D + "user_1.png").convert("RGB"); B = Image.open(D + "930_1_profil_gauche.png").convert("RGB")
def c(im, b, k): q = im.crop(b); return q.resize((q.width * k, q.height * k), Image.NEAREST)
P = c(A, (755, 560, 875, 660), 8); Q = c(B, (700, 610, 800, 710), 8); o = Image.new("RGB", (P.width + Q.width + 10, 800)); o.paste(P, (0, 0)); o.paste(Q, (P.width + 10, 0)); o.save("travail/jeu_zoom_principal.png"); print(o.size)
P = c(A, (700, 560, 830, 640), 7); P = ImageOps.autocontrast(P, cutoff=1); P.save("travail/jeu_zoom_haut.png")
Q = c(A, (715, 690, 815, 745), 10); R = c(B, (650, 770, 760, 825), 10); o = Image.new("RGB", (Q.width + R.width + 10, 550)); o.paste(Q, (0, 0)); o.paste(R, (Q.width + 10, 0)); o.save("travail/jeu_zoom_pneu.png")
