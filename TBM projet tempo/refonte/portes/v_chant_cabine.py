from cale_vrai import *
f = T + "fuselage/recherche/portes/v910_chant.jpg"; im0 = Image.open(f).convert("RGB"); L, H = im0.size
R = np.array(D, float)[:3, :3]; c = np.array((.580, .112, -6.055)); oeil = c + np.array((.175, -.02, -.574)); haut = np.array((np.sin(.40), np.cos(.40), 0))
K = vers(np.array(va(D, oeil)), np.array(va(D, c)), tuple(R @ haut), .172)
X = np.array([va(D, (.580, .190, -6.058)), va(D, (.574, .088, -6.055)), va(D, (.578, .038, -6.050)), va(D, (.621, .171, -5.977))]); print(projette(K, X, L, H).round(0).tolist(), "photo", [(785, 275), (440, 1130), (235, 1580), (190, 352)])
S = charge(["FUSELAGE"]); w = 800; h = round(w * H / L); im, Q = rend(S, K, w, h, None, soleil=tuple(R @ np.array((.5, .35, -.8))), force=1.2); noms(S, Q, .005)
cote(im, im0.resize((w, h), Image.LANCZOS), ICI + "cote_vrai_chant_cabine.png", ("nous (rendu)", "TBM 910, meme porte (video)"))
