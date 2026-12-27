from lev3 import *
from PIL import Image, ImageDraw
V = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/porte_pilote/vues/"
im = Image.open(V + "hls_bas.jpg").convert("RGB"); k = 2; im = im.resize((im.width * k, im.height * k), 3); D = ImageDraw.Draw(im)
def cer(c, r, coul, n=(-1, 0, 0), a0=0, a1=360):
    n = np.array(n, float); u = np.cross([0, 1.0, 0], n); u /= np.linalg.norm(u); v = np.cross(n, u); t = np.radians(np.linspace(a0, a1, 73)); P = np.array(c) + r * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * v); q = phc(P) * k; D.line([tuple(p) for p in q], fill=coul, width=2)
def lig(P, coul): D.line([tuple(p) for p in phc(np.array(P, float)) * k], fill=coul, width=2)
cer((23.3, 5.97, -132.40), .98, "red"); cer((23.58, 6.05, -124.45), .565, "lime"); cer((23.58, 6.05, -124.45), .92, "lime"); cer((23.9, 6.05, -124.45), .92, "cyan")
cer(tuple(NEZ_P), 1.05, "yellow", NEZ_N); cer(tuple(NEZ_P), 1.42, "orange", NEZ_N)
for a0 in np.arange(-140, -117, 1.0): lig([(x_fond(a0), 6, a0), (x_fond(a0), 6.3, a0)], "white")
lig([(x_fond(a), 6.0, a) for a in np.linspace(-140, -118, 60)], "white")
z = [(-132.4 + 1.0 * 0 + math.cos(math.radians(7)) * t, 5.97 + math.sin(math.radians(7)) * t) for t in (-.545, 5.35)]; lig([(22.4, y, a) for a, y in z], "magenta")
im.crop((350 * k, 330 * k, 1350 * k, 1100 * k)).resize((1500, 1155), 3).save(V + "sup1.jpg", quality=88)
