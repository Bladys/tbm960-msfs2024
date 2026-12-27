import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from essai_detail import *
c = Image.open(T + "pause_2412/retour_2512/cible_10_qualite_des_sieges.png").convert("RGB"); a = np.asarray(c).astype(float) @ [.2126, .7152, .0722]
B = {"face du flanc": (60, 400, 260, 500), "dessus, avant (au-dessus des points)": (120, 308, 330, 330), "dessus, milieu": (420, 322, 560, 345), "dessus, arriere": (740, 375, 850, 398), "assise du fond, flanc": (420, 180, 640, 240), "dossier, flanc droit": (1150, 170, 1240, 260), "dossier, devant": (930, 60, 1010, 200), "bourrelet clair": (540, 385, 720, 440)}
for k, b in B.items(): print("%-40s contraste %.1f %%  clarte %.0f" % (k, contraste(c, b), a[b[1]:b[3], b[0]:b[2]].mean()))
im = c.crop((100, 295, 900, 460)).resize((1600, 330), Image.LANCZOS).point(lambda v: min(255, int(255 * (v / 255) ** .6))); no = Image.open(O + "tmp_dens_noir_avec.png").convert("RGB").crop((280, 262, 940, 398)).resize((1600, 330), Image.LANCZOS).point(lambda v: min(255, int(255 * (v / 255) ** .6))); W = Image.new("RGB", (1600, 666), "white"); W.paste(im, (0, 0)); W.paste(no, (0, 336)); W.save(O + "tmp_dessus.png")
