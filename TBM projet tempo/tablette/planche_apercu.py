from PIL import Image, ImageDraw, ImageFont
D = "H:/TBM 980/TBM 960/TBM projet tempo/tablette/images/"; F = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n)
L = [("apres_pilote_vfr.jpg", "Vue pilote par défaut : aucun bouton ni écran caché"), ("apres_tablette.jpg", "Vue « Tablette » : l'écran relié aux systèmes"), ("apres_dehors.jpg", "De l'extérieur : support à ventouses sur la vitre du pilote"), ("rangee_logement_pres.jpg", "Masquée : rangée dans le logement vide, au-dessus du PFD 2")]
w, h, t, m = 1200, 675, 58, 18; P = Image.new("RGB", (2 * w + 3 * m, 2 * (h + t) + 3 * m), (18, 20, 26)); d = ImageDraw.Draw(P)
for i, (f, x) in enumerate(L):
    X, Y = m + (i % 2) * (w + m), m + (i // 2) * (h + t + m); P.paste(Image.open(D + f).convert("RGB").resize((w, h), Image.LANCZOS), (X, Y + t)); d.text((X + 6, Y + 10), x, font=F(30), fill=(240, 240, 240))
P.save("H:/TBM 980/TBM 960/rendus/apercu_tablette_cockpit.jpg", quality=90); print(P.size)
