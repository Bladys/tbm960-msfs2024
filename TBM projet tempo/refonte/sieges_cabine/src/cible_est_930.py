from PIL import Image, ImageDraw
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; O = T + "refonte/sieges_cabine/images/"
a = Image.open(T + "pause_2412/retour_2512/cible_10_qualite_des_sieges.png").convert("RGB"); L = [("cible_10 (image de la personne)", a)]
for f in ("30_cabine_table_club.jpg", "21_sieges_arriere_cote.jpg"):
    b = Image.open(T + "cockpit_d/references_930/" + f).convert("RGB"); print(f, b.size); L.append(("930 : " + f, b))
c = Image.open(T + "pause_2412/retour_2512/930_1.png").convert("RGB") if False else None
H = 460; I = []
for n, im in L:
    w = int(im.width * H / im.height); im = im.resize((w, H), Image.LANCZOS); im = im.point(lambda v: min(255, int(255 * (v / 255) ** .62))); D = ImageDraw.Draw(im); D.rectangle((0, 0, 330, 16), fill=(0, 0, 0)); D.text((4, 3), n, fill=(255, 220, 0)); I.append(im)
W = sum(i.width for i in I); P = Image.new("RGB", (W, H)); x = 0
for i in I: P.paste(i, (x, 0)); x += i.width
P = P.resize((1600, int(H * 1600 / W)), Image.LANCZOS); P.save(O + "cible_et_930_cabine.png"); print(P.size)
