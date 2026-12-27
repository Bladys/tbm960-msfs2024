import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from PIL import Image, ImageDraw
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; O = T + "refonte/sieges_cabine/images/"; R = T + "cockpit_d/references_930/"
L = [("NOUS, vers l'arriere", O + "cabine_allee_ar.png"), ("930 d'Asobo (niveau de detail)", R + "18_cabine_sieges_arriere.jpg"), ("NOUS, vers le poste", O + "cabine_allee_av.png"), ("930 d'Asobo (niveau de detail)", R + "22_cabine_vers_poste.jpg")]; F = Image.new("RGB", (1500, 940), "white"); D = ImageDraw.Draw(F)
for i, (t, f) in enumerate(L):
    im = Image.open(f).convert("RGB"); w, h = im.size; r = 746 / 466; c = min(w, h * r); im = im.crop((int((w - c) / 2), int((h - c / r) / 2), int((w + c) / 2), int((h + c / r) / 2))).resize((746, 466), Image.LANCZOS); x, y = (i % 2) * 754, (i // 2) * 474; F.paste(im, (x, y)); D.rectangle((x, y, x + 230, y + 16), fill="black"); D.text((x + 4, y + 3), t, fill="yellow")
F.save(O + "comp_cabine_930.png"); print(F.size)
