# vue de face du voyant d'huile, redressee depuis les photos calees : u = vers l'arriere, v = vers le haut le long de la plaque
import sys; sys.path.insert(0, 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/relecture_nez/moteur')
from tri import *
from outils import photo
from PIL import Image, ImageDraw
OUT = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/moteur/m/'
A0, TH, R = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]); th = np.radians(TH)
c = np.array([R * np.cos(th), R * np.sin(th), A0]); v = np.array([-np.sin(th), np.cos(th), 0]); u = np.array([0, 0, -1.0])
PPI = 90; U0, U1, V0, V1 = -2.2, 2.6, -3.6, 4.4; W_, H_ = int((U1 - U0) * PPI), int((V1 - V0) * PPI)
X, Y = np.meshgrid(U0 + (np.arange(W_) + .5) / PPI, V1 - (np.arange(H_) + .5) / PPI); P = c + X[..., None] * u + Y[..., None] * v
ims = []
W0 = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/video/'
for n in ('880', '892', '872'):
    q = pr(n, P.reshape(-1, 3)); 
    # images 872, 880, 892 : gauche + droite de la video ; voir pile du relecteur
    im = Image.open('C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/relecture_nez/moteur/w%s.png' % n).convert('RGB'); a = np.asarray(im, float)
    if n == '880' and len(ims) == 0: print(n, im.size)
    x, y = q[:, 0], q[:, 1]; s = np.stack([map_coordinates(a[..., i], [y - .5, x - .5], order=1, cval=255) for i in range(3)], -1).reshape(H_, W_, 3)
    o = Image.fromarray(s.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(o)
    for k in range(-2, 3): d.line(((k - U0) * PPI, 0, (k - U0) * PPI, 8), fill=(255, 0, 255)); d.text(((k - U0) * PPI + 2, 0), str(k), fill=(255, 0, 255))
    for k in range(-3, 5): d.line((0, (V1 - k) * PPI, 8, (V1 - k) * PPI), fill=(255, 0, 255)); d.text((10, (V1 - k) * PPI - 5), str(k), fill=(255, 0, 255))
    ims.append(o)
L = Image.new('RGB', (sum(i.width for i in ims) + 10 * len(ims), H_), 'white'); x = 0
for i in ims: L.paste(i, (x, 0)); x += i.width + 10
L.save(OUT + 'voyant_redresse.png'); print(L.size)
