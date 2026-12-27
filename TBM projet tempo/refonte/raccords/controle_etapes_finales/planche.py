from PIL import Image, ImageDraw, ImageChops
import numpy as np, sys, os
E = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/raccords/essai/"
A = E + "base/remplaces/livree_ancienne/texture.RAYSTUDIO_N530VX/"
import glob
cands = [E + "projet/texture.RAYSTUDIO_N530VX/", E + "projet_pose/texture.RAYSTUDIO_N530VX/"]
B = next(c for c in cands if os.path.isdir(c))
N = "AILE_ALBD EMPENNAGE_ALBD EMPENNAGE_COMP ETIQUETTES_ALBD FUSELAGE_AR_ALBD FUSELAGE_AR_COMP FUSELAGE_AV_ALBD MECANISME_AILE_ALBD MECANISME_AILE_COMP OUVRANTS_ALBD OUVRANTS_COMP SOUTE_COMP VOILURE_ALBD VOILURE_COMP".split()
def lit(p):
    return Image.open(p).convert("RGB")
for part, L in enumerate((N[:7], N[7:])):
    S = Image.new("RGB", (1260, 420 * len(L)), (255, 0, 255))
    for i, n in enumerate(L):
        a, b = lit(A + "TBM960_%s.png" % n), lit(B + "TBM960_%s.png" % n)
        if b.size != a.size: print(n, "tailles", a.size, b.size)
        a4, b4 = a.resize((420, 420)), b.resize((420, 420))
        d = np.abs(np.asarray(a.resize((1024, 1024)), np.int16) - np.asarray(b.resize((1024, 1024)), np.int16)).max(2)
        print("%-22s %s->%s  %.2f %% de pixels changes (>12)" % (n, a.size, b.size, 100 * (d > 12).mean()))
        S.paste(a4, (0, 420 * i)); S.paste(b4, (420, 420 * i))
        S.paste(Image.fromarray(((d > 12) * 255).astype(np.uint8)).resize((420, 420)).convert("RGB"), (840, 420 * i))
        ImageDraw.Draw(S).rectangle((0, 420 * i, 330, 420 * i + 16), fill=(0, 0, 0)); ImageDraw.Draw(S).text((3, 420 * i + 2), n + "  avant | apres | difference", fill=(255, 255, 0))
    S.save("planche_%d.jpg" % part, quality=85)
print("nouveau pris dans", B)
