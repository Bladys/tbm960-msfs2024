import sys, os; SF, OUT, PH = sys.argv[1:4]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from superpose import *; import hublot_neuf as H
n, cam, w = PHO[PH]; im = Image.open(P0 + "images/" + n).convert("RGB"); e = max(1, 2400 / im.width); im = im.resize((int(im.width * e), int(im.height * e)), Image.LANCZOS); d = ImageDraw.Draw(im); k0 = im.width / w
def trace(P, coul, ep=2):
    uv, z = proj(cam, P); uv = uv * k0; q = [tuple(x) for x in uv]; q = q + q[:1]; zz = np.r_[z, z[:1]]
    for i in range(len(q) - 1):
        if zz[i] > 3 and zz[i + 1] > 3 and all(-3000 < v < 9000 for v in q[i] + q[i + 1]): d.line([q[i], q[i + 1]], fill=coul, width=ep)
for h in ("F1", "F2", "F3", "R1", "R2", "R3", "R4"):
    k, C = H.bord_interieur(h); trace(k.point(C, H.D_TEINTE), (255, 0, 60)); R = H.ouverture_conge(h, C); trace(k.point(R, -2.6), (0, 170, 255))
im.save(OUT, quality=93); print(OUT, im.size)
