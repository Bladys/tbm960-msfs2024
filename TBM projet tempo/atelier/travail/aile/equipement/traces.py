# projette le bord, le pli et le filet de l'oreille (tables du source) sur les quatre photos, agrandies
import io, contextlib, re, os, sys
with contextlib.redirect_stdout(io.StringIO()): from lignes import *
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
src = open(os.environ["FDW"] + "/pieces_aile_equipement.py", encoding="utf8").read()
def tab(n): return np.array(eval(re.search(r"^%s = np\.array\((\[.*?\])\)" % n, src, re.M | re.S).group(1)), float)
B, P, F = tab("_BORD"), tab("_PLI"), tab("_LIGNE"); R = float(sys.argv[1]) if len(sys.argv) > 1 else 5.88
cy = lambda T, r=R: np.stack([r * np.sin(np.radians(T[:, 0])), r * np.cos(np.radians(T[:, 0])), T[:, 1]], 1)
def fin(L, n=60): q = np.linspace(0, 1, len(L)); return np.stack([pchip(q, L[:, i])(np.linspace(0, 1, n)) for i in range(3)], 1)
from scipy.interpolate import PchipInterpolator as pchip
I = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/"
import json
S = {"hegm": ("TBM910_F-HEGM_2018-05-28_radome_boudin_cloison_5760.jpg", (3200, 1230, 3640, 1770), 1.8), "eb554": ("TBM960_F-HAHF_2023-05_EBACE_EB237554_3840.jpg", (1590, 1165, 1710, 1265), 7), "n694": ("TBM900_N694PB_air_to_air_2015-07-21.jpg", (2925, 1925, 3015, 2055), 7.4), "a980": ("TBM980_AOPA_260115-3_air_dessus_avant_droite_4000.jpg", (3255, 680, 3365, 780), 8)}
from local_eb import a as sa, b as sb
im = []
for k, (f, (x0, y0, x1, y1), z) in S.items():
    c = Image.open(I + f).convert("RGB").crop((x0, y0, x1, y1)).resize((int((x1 - x0) * z), int((y1 - y0) * z)), Image.LANCZOS); d = ImageDraw.Draw(c)
    for L, col in ((fin(B), (255, 0, 0)), (fin(cy(P)), (0, 255, 0)), (fin(cy(F)), (255, 0, 255)), (np.array([cy(P)[-1], B[-1]]), (255, 160, 0)), (np.array([cy(P)[0], B[0]]), (255, 160, 0))):
        q = pix(k, L)
        if k == "eb554": w = ((q[:, 0] + 1j * q[:, 1]) - sb) / sa; q = np.stack([w.real, w.imag], 1)
        d.line([tuple(((p[0] - x0) * z, (p[1] - y0) * z)) for p in q], fill=col, width=1)
    im.append(c); print(k, c.size)
W = max(im[0].width + im[1].width, im[2].width + im[3].width) + 10; H0 = max(im[0].height, im[1].height); O = Image.new("RGB", (W, H0 + 10 + max(im[2].height, im[3].height))); O.paste(im[0], (0, 0)); O.paste(im[1], (im[0].width + 10, 0)); O.paste(im[2], (0, H0 + 10)); O.paste(im[3], (im[2].width + 10, H0 + 10)); O.save("vues/traces.png"); print(O.size)
