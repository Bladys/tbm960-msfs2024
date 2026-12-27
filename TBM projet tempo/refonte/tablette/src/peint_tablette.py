# -*- coding: utf-8 -*-
"""Peint la planche de la tablette (niveau 0) a partir des cartes de cuit_tablette.py : couleur 2048, occlusion-rugosite-metal et relief 1024 ou 2048.
python peint_tablette.py <dossier texture> [travail=<dossier>] [reduit=1024]
Matieres de l'utilisateur, grain fin propre a chacune, objet neuf : ni crasse ni nuage. Les creux (grilles, prise, fentes, empreintes six pans) sont enfonces dans le relief. La rangee du haut garde une case unie par matiere pour les niveaux 1 a 3."""
import os, pickle, sys, time
import numpy as np
from PIL import Image
from scipy import ndimage as ND
S = sys.argv[1]; O = dict(a.split("=", 1) for a in sys.argv[2:]); T = O.get("travail", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "travail")); RED = int(O.get("reduit", 1024)); T0 = time.time()
Z = pickle.load(open(os.path.join(T, "a_cuire.pkl"), "rb")); PAL, CASE = Z["pal"], Z["case"]; NOMS = list(PAL); TX, CP, RANG = Z["planche"]; AX = np.asarray(Z["axes"][0]); lis = lambda n: np.load(os.path.join(T, n + ".npy")); ID = lis("tab_id")[..., 0].astype(np.int16) - 1; TA = ID.shape[0]; K = TA // TX; LIN = lambda s: np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4); SR = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
U = np.load(os.path.join(T, "uv_tablette.npz")); a3 = a2 = 0.0
for n in ("TAB_SUPPORT", "TAB_GRIFFES", "TAB_CORPS"):
    V, u = U[n + "_V"], U[n + "_U"]; a3 += np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1).sum(); a2 += np.abs(np.cross(u[:, 1] - u[:, 0], u[:, 2] - u[:, 0])).sum()
MM = np.sqrt(a2 / a3) * TA / 1000                                                  # pixels de cuisson par mm
c = LIN(lis("tab_coul").astype(np.float32) / 255).astype(np.float32); rm = lis("tab_rm").astype(np.float32) / 255; rug, met = rm[..., 0].copy(), rm[..., 1].copy(); del rm; plein = ID >= 0; ao = np.asarray(Image.fromarray(lis("tab_ao")[..., 0]).resize((TA, TA), Image.BILINEAR), np.float32) / 255; nor = lis("tab_norm").astype(np.float32) * 2 - 1
est = lambda *N: np.isin(ID, [NOMS.index(n) for n in N if n in NOMS]); rng = np.random.default_rng(5)


def grain(mm, graine):
    """bruit fin et regulier, ecart type 1, taille du motif en mm"""
    b = ND.gaussian_filter(np.random.default_rng(graine).standard_normal((TA, TA)).astype(np.float32), max(.5, mm * MM / 2.4), mode="wrap"); return b / b.std()


couche = plein & (nor[..., 2] < .60); plat = ND.binary_dilation(couche & est("Mount | Silicone"), iterations=2) & est("Mount | Silicone"); nor[plat] = (0, 0, 1); couche &= ~plat; t_ = nor[couche][:, :2]; t_ /= np.maximum(np.linalg.norm(t_, axis=1, keepdims=True), 1e-6); nor[couche] = np.c_[t_ * .8, np.full(len(t_), .6)]; print("   normales couchees : %.1f %% redressees a 53 degres, %.1f %% de silicone remises a plat" % (100 * couche.sum() / plein.sum(), 100 * plat.sum() / plein.sum()))      # au pied d'une piece, le rayon de cuisson touche la voisine et rapporte sa normale : c'etaient les pointilles des filets et les points brillants
H = np.zeros((TA, TA), np.float32)                                                 # relief ajoute, en mm
# aluminium anodise : microbille tres fine, a peine satine ; polymere : grain de moule ; silicone : peau mate
alu = est("Aluminum • graphite", "Back • brushed aluminum", "Mount | Gunmetal", "Mount | Red anodized", "Aluminum • controls"); g = grain(.22, 1); rug += alu * .012 * g; c *= (1 + alu * .008 * g)[..., None]; H += alu * .0010 * g
pol = est("Mount | Graphite polymer", "Mount | Jet black", "ROUGE_PEINT"); g = grain(.42, 2); rug += pol * .018 * g; H += pol * .0034 * g; c *= (1 + pol * .014 * g)[..., None]
sil = est("Mount | Silicone"); g = grain(.40, 3); rug += sil * .012 * g; H += sil * .0030 * g
mou = est("MOUSSE"); g = grain(.75, 4); g = np.minimum(g, .6); H += mou * .030 * g; c *= (1 + mou * .16 * g)[..., None]; del g                         # mousse a cellules : petits creux sombres
# reliefs francs : stries de caoutchouc des griffes et des pattes, stries de la languette rouge, signes des boutons
def tertre(m, h, l): d = ND.distance_transform_edt(m) / MM; return h * np.sqrt(np.clip(1 - (1 - np.clip(d / l, 0, 1)) ** 2, 0, 1)) * m
e, n_ = ND.label(sil); t_ = np.bincount(e.ravel()); au_bord = np.bincount(e.ravel(), weights=ND.binary_dilation(~plein, iterations=2).ravel()) > 0; H += tertre(sil & (t_[e] < 60 * MM ** 2) & ~au_bord[e], .34, .55)      # seulement les stries posees sur une autre matiere
bout = est("Aluminum • controls"); signe = est("Obsidian • seals") & ND.binary_dilation(ND.binary_erosion(bout, iterations=3), iterations=14); epais = ND.distance_transform_edt(~signe) / MM; f = np.clip(1 - (epais - .07) / .06, 0, 1) * bout; noir = np.array([.0022, .0024, .0030]); c = c * (1 - f[..., None]) + noir * f[..., None]; rug += (.62 - rug) * f; met *= 1 - f; H -= .05 * f
P = lis("tab_pos"); lang = est("ROUGE_PEINT")
def face(p):                                                                       # direction de la face sous chaque pixel, dans les axes de la tablette
    a, b = np.gradient(p.astype(np.float32), axis=(0, 1)); f = np.cross(a, b); return np.abs(f / np.maximum(np.linalg.norm(f, axis=-1, keepdims=True), 1e-14))
gr = lambda a: np.repeat(np.repeat(a, 2, 0), 2, 1)[:TA, :TA] if a.shape[0] * 2 == TA else a
j, i_ = np.nonzero(lang); w = slice(max(0, j.min() // 2 - 4), j.max() // 2 + 5), slice(max(0, i_.min() // 2 - 4), i_.max() // 2 + 5); Fa = np.zeros(P.shape, np.float32); Fa[w] = face(P[w] @ AX); print("   languette : part des faces vers x, y, z de la tablette", [round(float((gr(Fa[..., k])[lang] > .9).mean()), 2) for k in range(3)])
x_ = gr((P @ AX[:, 0]).astype(np.float32)) * 1000; dessus = lang & (gr(Fa[..., 0]) < .5); dedans = np.clip((ND.distance_transform_edt(dessus) / MM - 1.0) / .5, 0, 1); H += .30 * dedans * np.clip(.5 + .9 * np.cos(2 * np.pi * x_ / 2.6), 0, 1); del x_, Fa      # stries de prise, tous les 2,6 mm
q = np.repeat(np.repeat((P @ AX[:, [0, 2]]).astype(np.float32) * 1000, 2, 0), 2, 1)[:TA, :TA] if P.shape[0] * 2 == TA else (P @ AX[:, [0, 2]]).astype(np.float32) * 1000; dos = est("Back • brushed aluminum")
# dos : brossage tres leger le long de la tablette
l = np.random.default_rng(9).standard_normal((512, 4096)).astype(np.float32); l = ND.gaussian_filter(l, (6, .9), mode="wrap"); l /= l.std(); b = ND.map_coordinates(l, [(q[..., 0][dos] * 1.1 + 200) % 511, (q[..., 1][dos] * 9 + 1500) % 4095], order=1); rug[dos] += .016 * b; c[dos] *= (1 + .012 * b)[:, None]; del P, q
# creux : trous des grilles, prise, fentes, six pans ; bord franc de 0,15 mm, fond noir
trou = est("Obsidian • seals", "Mount | Recess"); e, n_ = ND.label(trou); taille = np.bincount(e.ravel()); petit = trou & (taille[e] < (14 * MM) ** 2); d = ND.distance_transform_edt(petit) / MM; H -= np.clip(d, 0, .16) * 1.0; f = np.clip(d / .30, 0, 1); ao *= 1 - .55 * f * petit; c *= (1 - .45 * f * petit)[..., None]
# inscriptions : encre mate, sans epaisseur ; gravures brillantes
sy, sx = np.gradient(H * MM); m = (np.abs(sx) + np.abs(sy) > 1e-5) & plein; n = nor[m]; r = n[:, :2] / np.maximum(n[:, 2:], .15) - np.stack([sx[m], sy[m]], 1); r = np.c_[r, np.ones(len(r))]; nor[m] = r / np.linalg.norm(r, axis=1, keepdims=True); mauvais = plein & (np.linalg.norm(nor, axis=-1) < .5); nor[mauvais] = (0, 0, 1); lisses = est("Bevel • titanium", "Trim • anodized red", "Glass • black bezel", "Mount | Red anodized"); nor[lisses] = (0, 0, 1)      # biseau, filet et tour du verre : la forme est deja dans la maille, une bande d'un millimetre ne supporte pas une carte de relief; nor[..., 2] = np.maximum(nor[..., 2], .05)
ao = np.clip(ao, 0, 1); c *= (.80 + .20 * ao)[..., None]; rug = np.clip(rug, .06, .92)
i = ND.distance_transform_edt(~plein, return_distances=False, return_indices=True); vide = ~plein                                          # couleur prolongee hors des ilots
for a in (c, rug, met, ao, nor): a[vide] = a[i[0][vide], i[1][vide]]
R = RANG * K; c[:R], rug[:R], met[:R], ao[:R], nor[:R] = 0, .5, 0, 1, (0, 0, 1)
for m_, k in CASE.items(): (co, me, ru) = PAL[m_]; x = slice(k * CP * K, (k + 1) * CP * K); c[:R, x] = co; rug[:R, x] = ru; met[:R, x] = me


def demi(a, n):
    while a.shape[0] > n: a = .25 * (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2])
    return a


def ecris(a, nom): os.makedirs(S, exist_ok=True); f = os.path.join(S, nom); Image.fromarray(np.clip(a * 255 + .5, 0, 255).astype(np.uint8)).save(f + ".neuf", "PNG", compress_level=6); os.replace(f + ".neuf", f); print("  ", nom, a.shape[:2])


ecris(np.clip(SR(demi(c, TX)), 0, 235 / 255), "TBM960_TABLETTE_ALBD.png"); ecris(np.stack([.12 + .88 * demi(ao, RED), demi(rug, RED), demi(met, RED)], -1), "TBM960_TABLETTE_COMP.png"); n = demi(nor, RED); n /= np.linalg.norm(n, axis=-1, keepdims=True); ecris(n * .5 + .5, "TBM960_TABLETTE_NORM.png")
print("planche de la tablette : remplie a %.0f %%, %.2f px/mm en couleur, %.2f en relief ; %.0f s" % (100 * plein.mean(), MM / K, MM / K * RED / TX, time.time() - T0))
