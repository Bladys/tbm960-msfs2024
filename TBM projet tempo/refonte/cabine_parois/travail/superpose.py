# pose des lignes du modele (repere H, pouces) sur les photos calees de la cabine. usage : superpose.py <SF> <sortie> <photo> [essai]
import sys, os, json
SF, OUT, PH = sys.argv[1:4]; sys.path[:0] = [SF, os.path.dirname(SF)]
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation as Rot
import cotes_fuselage as F, surface_fuselage as S, tolerie as T
P0 = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/"
CF, CM = json.load(open(P0 + "travail/cabine_cam.json")), json.load(open(P0 + "travail/mr_cam.json"))
PHO = {"02": ("02_fhahf_paroi_droite.jpg", CF["EB237652"], 6720.), "01": ("01_fhahf_vers_avant.jpg", CF["EB237653"], 4480.), "03": ("03_fhahf_dossier_ruban.jpg", CF["EB237654"], 4480.),
       "04": ("04_n960mr_vers_avant.jpg", CM["M1"], 1000.), "05": ("05_n960mr_vers_arriere.jpg", CM["M2"], 1000.), "06": ("06_n960mr_table_oblique.jpg", CM["M3"], 1000.), "07": ("07_n960mr_table_face.jpg", CM["M4"], 1000.)}
S0 = np.diag([-1., -1., 1.])
def proj(c, P):
    c = np.asarray(c, float); R = Rot.from_rotvec(c[3:6]).as_matrix() @ S0; Q = (np.atleast_2d(P) - c[:3]) @ R.T; z = np.maximum(Q[:, 2], 1e-3); X, Y = Q[:, 0] / z, Q[:, 1] / z; r2 = X * X + Y * Y; g = 1 + c[9] * r2 + c[10] * r2 * r2
    return np.stack([c[7] + c[6] * X * g, c[8] + c[6] * Y * g], 1), Q[:, 2]
RECUL = {"": -.60, "F3": -.80}; L_C = {"": (.45, 1.75, 1.50, .90), "R4": (.45, 1.75, 1.50, .65)}
def bord(nom, d=-2.20, monte=.80, recul=None):
    k, c = F.contour(nom); m = c.mean(0); y = k.point(np.array([m, m + [.5, 0]]), d)[:, 1]; return k, T.serre(c, 2.4, 4.9) + [.5 * monte / (y[1] - y[0]), RECUL.get(nom, RECUL[""]) if recul is None else recul]
def larg(nom, W, l=None):
    h, f = F.cote(nom) * W[:, 0], W[:, 1]; l = l or L_C.get(nom, L_C[""]); return (np.where(h > 0, l[0], l[1]) * h * h + np.where(f > 0, l[2], l[3]) * f * f) / (h * h + f * f)
if __name__ == "__main__":
    n, cam, w = PHO[PH]; im = Image.open(P0 + "images/" + n).convert("RGB"); k0 = im.width / w; e = float(sys.argv[5]) if len(sys.argv) > 5 else max(1, 2400 / im.width); im = im.resize((int(im.width * e), int(im.height * e)), Image.LANCZOS); d = ImageDraw.Draw(im); k0 *= e
    def trace(P, coul, ep=2, ferme=True):
        uv, z = proj(cam, P); uv = uv * k0; q = [tuple(x) for x in uv]; q = q + q[:1] if ferme else q; zz = np.r_[z, z[:1]]
        for i in range(len(q) - 1):
            if zz[i] > 3 and zz[i + 1] > 3 and all(-3000 < v < 9000 for v in q[i] + q[i + 1]): d.line([q[i], q[i + 1]], fill=coul, width=ep)
    for h in ("F1", "F2", "F3", "R1", "R2", "R3", "R4"):
        k, C = bord(h); trace(k.point(C, -2.20), (255, 60, 60)); W = T._dehors(C); trace(k.point(C + larg(h, W)[:, None] * W, -2.6), (255, 200, 0))
        for dd, mo, re, co in ((-1.1, .40, -.30, (0, 220, 60)), (-1.1, .8, None, (0, 220, 255)), (-1.6, .58, -.44, (255, 0, 255))): k, C = bord(h, dd, mo, re); trace(k.point(C, dd), co)
        k, c = F.contour(h); trace(k.point(c, 0.), (255, 255, 255), 1)
    im.save(OUT, quality=93); print(OUT, im.size)
