import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open("camb3.py", encoding="utf-8").read())
from pbr import *
from PIL import Image
R = rot(p[3:6]) @ B0; Kc = camera(p[:3], R[2], R[0], 500.5 / np.exp(p[6]))
S = charge_pbr(["TRAIN_GAUCHE", "AILE_GAUCHE"], dict(TRAIN_GAUCHE=dict(AMORTISSEUR_PRINCIPAL_G=1.667 * s / .1651)))
im, Q, mc, ma, F = rp(S, Kc, 1500, 1001, MOI + "p15_photo_b_nous.png", soleil=(-.3, .8, .9), ombre=False)
a = np.asarray(Image.open(MOI + "p15_photo_b_nous.png").convert("RGB")).astype(float); b = np.asarray(Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/photos/daher_trappe_basse_b.jpg").convert("RGB")).astype(float)
Image.fromarray(((a + b) / 2).astype(np.uint8)[60:960, 560:1300]).save(MOI + "p15_melange.png"); print(a.shape, b.shape)
cote(MOI + "p15_photo_b_nous.png", "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/photos/daher_trappe_basse_b.jpg", MOI + "cmp_principal_meme_camera.jpg", 760, ("NOUS, camera calee sur la photo (ecart 1,3 pixel)", "Photo officielle Daher (version non precisee)"))
