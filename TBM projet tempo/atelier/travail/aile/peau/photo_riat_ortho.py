"""photo XO125 redressee dans le cadre exact de la vue droite r_riat.png (meme direction, meme largeur), puis demi-teinte et cote a cote"""
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/peau")
from sup_riat import *
from scipy.ndimage import map_coordinates
c, d, large, W, H = np.array([120., -14., -155.]), np.array([.8576, -.4248, -.29]), 190., 1700, int(1700 * .72)
v3 = lambda q: np.array([q[0], -q[2], q[1]])      # H -> Blender
z = v3(d) / np.linalg.norm(d); x = np.cross([0, 0, 1.], z); x /= np.linalg.norm(x); y = np.cross(z, x); h3 = lambda q: np.stack([q[..., 0], q[..., 2], -q[..., 1]], -1)
u, v = np.meshgrid((np.arange(W) + .5 - W / 2) / W * large, (H / 2 - np.arange(H) - .5) / W * large); X = h3(v3(c) + u[..., None] * x + v[..., None] * y); zz = h3(z[None])[0]
# rayon -> plan moyen de l'intrados (dièdre) : pour la fleche de l'aile en vol
s = np.zeros(u.shape)
for _ in range(6): Q = X + s[..., None] * zz; yb = G.y_bas(np.full(Q[..., 0].size, 0.) + np.clip(Q[..., 0].ravel(), 29.7, 239), np.full(Q[..., 0].size, -155.)).reshape(u.shape); s += (yb - Q[..., 1]) / zz[1] * .9
Q = X + s[..., None] * zz; q = proj(Q.reshape(-1, 3)); im = np.asarray(ImageOps.autocontrast(Image.open(P).convert("RGB"), cutoff=1), float); o = np.stack([map_coordinates(im[..., k], [q[:, 1], q[:, 0]], order=1, mode="constant").reshape(H, W) for k in range(3)], -1); o = np.clip((o / 255) ** .6 * 255, 0, 255).astype("uint8"); Image.fromarray(o).save(M + "vues/r_riat_photo.jpg", quality=92); print("ecrit", o.shape)
import os
R = M + "vues/r_riat.png"
if os.path.exists(R):
    r = np.asarray(Image.open(R).convert("RGB").resize((W, H)), float); Image.fromarray((.5 * r + .5 * o).astype("uint8")).save(M + "vues/r_riat_mix.jpg", quality=92); g = lambda a: a.mean(-1); e = np.stack([g(r), g(o.astype(float)), g(o.astype(float))], -1); Image.fromarray(e.astype("uint8")).save(M + "vues/r_riat_rc.jpg", quality=92)
