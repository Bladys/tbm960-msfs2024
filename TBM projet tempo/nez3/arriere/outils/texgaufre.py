import sys, os; ICI = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere'; sys.path.insert(0, ICI + '/src'); sys.dont_write_bytecode = True
import peindre_moteur as M, numpy as np
from PIL import Image
M.SORTIE = ICI + '/t/tex'; M.gaufre(); L = [Image.open(M.SORTIE + '/TBM960_GAUFRE_%s.png' % k).convert('RGB') for k in ('ALBD', 'COMP', 'NORM')]; o = Image.new('RGB', (1536 + 512, 512))
for i, a in enumerate(L): o.paste(a, (i * 512, 0))
# eclairage d'essai : reflet d'un ciel clair au-dessus de 15 degres, sol sombre au-dessous, camera a hauteur +8 degres ; flanc vertical a gauche, talus de 35 degres a droite
N = np.asarray(L[2], float) / 127.5 - 1; N[..., 1] *= -1; N /= np.linalg.norm(N, axis=-1, keepdims=True); im = np.zeros((512, 512))
for k, (x0, x1, t) in enumerate(((0, 256, 0), (256, 512, 35))):
    c, s = np.cos(np.radians(t)), np.sin(np.radians(t)); ny, nz = N[..., 1] * c + N[..., 2] * s, -N[..., 1] * s + N[..., 2] * c; V = np.array([.2, np.sin(np.radians(8)), 1.0]); V /= np.linalg.norm(V); d = N[..., 0] * V[0] + ny * V[1] + nz * V[2]; ry = 2 * d * ny - V[1]; im[:, x0:x1] = (1 / (1 + np.exp(-(ry - .42) / .10)))[:, x0:x1]
o.paste(Image.fromarray(np.clip(30 + 220 * im, 0, 255).astype(np.uint8)).convert('RGB'), (1536, 0)); o.save(ICI + '/img/gaufre_tuile.png')
