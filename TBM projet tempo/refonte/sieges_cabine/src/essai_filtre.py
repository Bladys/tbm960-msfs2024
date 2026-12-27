# -*- coding: utf-8 -*-
"""La tuile de cuir vue comme le jeu la verra : a 2,06 px/mm (notre vue), 16 px/mm sont reduits environ 8 fois (niveau 3 de l'image). Contraste du grain selon le niveau, force 1,0 (maximum permis)."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from essai_detail import *
def reduit(A, n):
    q = A.astype(float) / 255 * 2 - 1
    for _ in range(n): q = (q[::2, ::2] + q[1::2, ::2] + q[::2, 1::2] + q[1::2, 1::2]) / 4
    return np.clip((q + 1) * 127.5, 0, 255)
if __name__ == "__main__":
    nom = sys.argv[1]; mm = float(sys.argv[2]) if len(sys.argv) > 2 else 64.; UVS = 4096 / 3.75 / mm; NIV = [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else [0, 2, 3]; A, C = (np.asarray(Image.open(O + "%s_%s.png" % (nom, q))) for q in ("NORM", "COMP"))
    for n in (0, 1, 2, 3, 4):
        q = reduit(A, n) / 127.5 - 1; print("niveau %d (%4d px) : pente efficace %.1f deg" % (n, q.shape[0], np.degrees(np.arctan(np.sqrt((q[..., :2] ** 2).sum(-1).mean())))))
    for t, f in ((noir, "noir"), (None, "beige")):
        for n in NIV:
            a, c = reduit(A, n), reduit(C, n); im, _, _ = rend(S, K, 1247, 871, None, x2=2, teinte=t, force=.25 if t else .6, detail=lambda s: dict(norm=a, comp=c, uvscale=UVS, scale=1., masque=cuir)); im.save(O + "tmp_%s_%s_%d.png" % (nom, f, n)); print(f, "niveau", n, {k: round(contraste(im, z), 1) for k, z in Z.items()})
