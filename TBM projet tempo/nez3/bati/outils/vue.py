"""agrandit une zone d'une image (redressee) avec une grille de coordonnees : python vue.py <image> x0 y0 x1 y1 k sortie [modele=dossier]"""
import sys; sys.path.insert(0, 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/relecture_nez/moteur')
from tri import *
from PIL import ImageDraw, ImageFont
def fond(n):
    if n in C2: return Image.open(D + '/w%s.png' % n).convert('RGB')
    w, h = CAM[n]['taille']; return Image.fromarray(np.clip(redresse(n, 0, 0, w, h, 1.0), 0, 255).astype(np.uint8))
def zoom(n, x0, y0, x1, y1, k, grille=True, pas=None):
    if n in C2: a = fond(n).crop((round(x0), round(y0), round(x1), round(y1))).resize((round((x1 - x0) * k), round((y1 - y0) * k)), Image.LANCZOS)
    else: a = Image.fromarray(np.clip(redresse(n, x0, y0, x1, y1, k), 0, 255).astype(np.uint8))
    if grille:
        d = ImageDraw.Draw(a); f = ImageFont.load_default(13); pas = pas or (50 if (x1 - x0) > 260 else 20)
        for x in range(int(np.ceil(x0 / pas) * pas), int(x1) + 1, pas): X = (x - x0) * k; d.line([(X, 0), (X, 7)], fill=(255, 0, 255), width=2); d.text((X + 2, 6), str(x), fill=(255, 0, 255), font=f)
        for y in range(int(np.ceil(y0 / pas) * pas), int(y1) + 1, pas): Y = (y - y0) * k; d.line([(0, Y), (7, Y)], fill=(255, 0, 255), width=2); d.text((9, Y - 7), str(y), fill=(255, 0, 255), font=f)
    return a
def modele_z(dos, n, x0, y0, x1, y1, k):
    c = CAM[n]; M = np.asarray(Image.open(dos + '/m_%s.png' % n).convert('RGB'), float); kx, ky = M.shape[1] / c['taille'][0], M.shape[0] / c['taille'][1]; w, h = round((x1 - x0) * k), round((y1 - y0) * k)
    X, Y = np.meshgrid(x0 + (np.arange(w) + .5) / k, y0 + (np.arange(h) + .5) / k); return Image.fromarray(np.clip(np.stack([map_coordinates(M[..., i], [Y * ky - .5, X * kx - .5], order=1, cval=255) for i in range(3)], -1), 0, 255).astype(np.uint8))
if __name__ == '__main__':
    n = sys.argv[1]; x0, y0, x1, y1, k = map(float, sys.argv[2:7]); a = zoom(n, x0, y0, x1, y1, k); o = dict(z.split('=', 1) for z in sys.argv[8:])
    if 'modele' in o:
        b = modele_z(o['modele'], n, x0, y0, x1, y1, k); c = Image.new('RGB', (a.width + b.width + 6, a.height) if a.width < 1000 else (a.width, 2 * a.height + 6), 'white'); c.paste(a, (0, 0)); c.paste(b, (a.width + 6, 0) if a.width < 1000 else (0, a.height + 6)); a = c
    a.save(sys.argv[7], quality=92); print(a.size)
