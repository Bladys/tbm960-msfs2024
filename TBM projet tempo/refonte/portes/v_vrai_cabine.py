from cale_vrai import *
f = T + "fuselage/recherche/portes/hahf_portes.jpg"; im0 = Image.open(f).convert("RGB"); L, H = im0.size; i = .0254
S = charge(["FUSELAGE", "COCKPIT", "CAPOT", "AILE_GAUCHE"])
def ctr(n): V = np.concatenate([s["V"].reshape(-1, 3) for s in S if s["noeud"] == n]); return (V.min(0) + V.max(0)) / 2
X = [H3[0], H3[1], H3[2], va(E, (.566, -.0635, -3.584)), (.566, -.0635, -3.584), va(E, (.541, .587, -3.724)), va(E, (.62, .302, -3.711)), ctr("VITRE_HUBLOT_F1"), ctr("VITRE_HUBLOT_F2"), ctr("VITRE_HUBLOT_F3"), (25.75 * i, -12.04 * i, -135.14 * i), (25.75 * i, -11.69 * i, -142.04 * i), (25.75 * i, -11.53 * i, -148.63 * i)]
Y = [(1137, 175), (1251, 200), (1347, 217), (177, 710), (432, 666), (149, 470), (128, 579), (607, 457), (806, 467), (1068, 283), (395, 747), (453, 745), (510, 742)]
K = cale(X, Y, L, H, (9., .6, -3.6), (.6, .1, -4.4), champ0=.2)
np.save(ICI + "cam_hahf_portes.npy", K)
# recadrage : memes pixels de la photo, rendus agrandis
def cadre(K, L, H, x0, y0, x1, y1):
    """camera decalee equivalente au recadrage (x0, y0, x1, y1) : on rend plus grand puis on coupe."""
    return K
x0, y0, x1, y1 = 880, 55, 1410, 420; g = 2.2; im, Q = rend(S, K, round(L * g), round(H * g), None, soleil=(.75, .6, .3), force=1.1, sur=1); noms(S, Q, .01)
a = im.crop(tuple(round(v * g) for v in (x0, y0, x1, y1))); b = im0.crop((x0, y0, x1, y1)).resize(a.size, Image.LANCZOS); cote(a, b, ICI + "cote_vrai960_porte_cabine.png", ("nous (rendu)", "vrai TBM 960 F-HAHF (photo Wikimedia)"))
im.resize((L, H), Image.LANCZOS).save(ICI + "nous_hahf_portes.png")
