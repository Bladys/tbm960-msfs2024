from cale_vrai import *
f = T + "fuselage/recherche/portes/cab960_porte.jpg"; im0 = Image.open(f).convert("RGB"); L, H = im0.size
S = charge(["FUSELAGE", "COCKPIT"], {})
def bte(n): V = np.concatenate([s["V"].reshape(-1, 3) for s in S if s["noeud"] == n]); return V.min(0), V.max(0)
lo, hi = bte("PC_LEVIER_INT_MESH"); print("levier ferme", lo.round(3), hi.round(3)); lb, hb = bte("PC_BOUTON_INT_MESH"); print("bouton interieur", lb.round(3), hb.round(3)); l3, h3 = bte("VITRE_HUBLOT_F3"); l2, h2 = bte("VITRE_HUBLOT_F2"); print("hublots F3", l3.round(3), h3.round(3), "F2", l2.round(3), h2.round(3))
y = (lo[1] + hi[1]) / 2; X = [(0.595, 0.252, -5.206), (0.596, 0.253, -5.12), (0.573, 0.25, -5.739), (lo[0], y, hi[2]), (lo[0], y, lo[2] + .03), (.575, .330, -4.928), (.55, .235, -5.15)]
Y = [(465, 640), (541, 655), (135, 522), (385, 575), (205, 550), (825, 480), (650, 738)]
K = cale(X[:6], Y[:6], L, H, (-.25, .55, -4.8), (.58, .25, -5.3), champ0=.45, poids=.8)
np.save(ICI + "cam_cab960.npy", K); w = 1100; h = round(w * H / L); im, Q = rend(S, K, w, h, None, soleil=(-.5, .8, .2), force=.7); noms(S, Q, .01); cote(im, im0.resize((w, h), Image.LANCZOS), ICI + "cote_vrai960_cabine_dedans.png", ("nous, porte cabine fermee, dedans (rendu)", "vrai TBM 960 (image officielle Daher)"))
