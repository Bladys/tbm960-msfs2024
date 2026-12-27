from PIL import Image, ImageDraw, ImageFont
d = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/travail/images/"; F = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 26)
L = [("Avant : N530VX gravé, le même pour tous les joueurs", "plaque_avant"), ("Après, joueur F-HAHF : le jeu écrira le numéro du joueur (image d'essai)", "plaque_FHAHF"), ("Après, numéro long de 8 signes, D-EABC12 (image d'essai)", "plaque_DEABC123")]
W = Image.new("RGB", (1280, 3 * 528), (24, 26, 30)); q = ImageDraw.Draw(W)
for i, (t, n) in enumerate(L): q.text((16, 528 * i + 7), t, font=F, fill=(230, 230, 230)); W.paste(Image.open(d + n + ".png").convert("RGB"), (0, 528 * i + 48))
W.save(d + "avant_apres_immatriculation.jpg", quality=92)
