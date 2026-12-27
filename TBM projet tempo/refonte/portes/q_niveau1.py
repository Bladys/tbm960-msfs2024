# -*- coding: utf-8 -*-
"""Defauts propres au niveau 1 (affiche au-dela de 7 m environ) : pixels ou le niveau 1 montre une teinte ou du ciel que le niveau 0 ne montre nulle part a moins de 4 pixels.
usage : q_niveau1.py jeu_cabine | jeu_pilote | hahf_cabine | hahf_pilote"""
from cale_portes import *
from rendu import _couche
from scipy import ndimage as nd
quoi = sys.argv[1]; NIV = int(sys.argv[2]) if len(sys.argv) > 2 else 1
def base(p): cy, cp, cr = p[3:6]; a = np.array([np.sin(cy) * np.cos(cp), np.sin(cp), np.cos(cy) * np.cos(cp)]); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); h = np.cross(r, a); return a, r * np.cos(cr) + h * np.sin(cr), h * np.cos(cr) - r * np.sin(cr)
if quoi.startswith("jeu"):
    p = np.load(T + "pause_2412/retour_2512/cam1.npy"); r = dict(jeu_cabine=(905, 240, 1125, 390), jeu_pilote=(500, 365, 740, 500))[quoi]; f = 5.; a, d, h = base(p); W2 = max(p[7] - r[0], r[2] - p[7]); H2 = max(p[8] - r[1], r[3] - p[8]); LL, HH = int(round(2 * W2 * f)), int(round(2 * H2 * f)); K = np.r_[p[:3], a, d, H2 / p[6]].astype(np.float32); ox, oy = int((r[0] - p[7] + W2) * f), int((r[1] - p[8] + H2) * f); cad = (ox, oy, ox + int((r[2] - r[0]) * f), oy + int((r[3] - r[1]) * f))
elif quoi == "ferme": LL, HH = 2000, 820; K = vers((9.5, .9, -4.3), (.6, .12, -4.3), champ=.092 * 820 / 2000 * 2.6); cad = (0, 0, LL, HH)
else:
    n = dict(hahf_cabine="hahf_portes", hahf_pilote="hahf_pilote")[quoi]; K = np.load(ICI + "cam_%s.npy" % n); L0, H0 = Image.open(T + "fuselage/recherche/portes/%s.jpg" % n).size; LL = 1300; HH = round(LL * H0 / L0); cad = (0, 0, LL, HH)
def carte(niv):
    S = [s for s in charge(["FUSELAGE", "COCKPIT"], {} if quoi == "ferme" else OUVERT, niveau=niv) if not s["dec"] and not s["verre"]]; tri, pc, ou, X, ok, T0 = _couche(S, K, LL, HH, "n"); C = np.zeros(X.shape[:2] + (3,)); C[~ok] = (158, 172, 188); Z = np.full(X.shape[:2] + (3,), np.nan); w = np.c_[1 - X[..., 1][ok] - X[..., 2][ok], X[..., 1][ok], X[..., 2][ok]]; Z[ok] = np.einsum("pk,pkc->pc", w, tri[T0]); c = np.zeros((len(T0), 3)); k0, q0 = pc[T0], ou[T0]
    for k in np.unique(k0): g = k0 == k; s = S[k]; uv = np.einsum("pk,pkc->pc", w[g], s["UV"][q0[g]]); al = tex(s["albd"], s["livree"]); c[g] = lis(al, uv)[:, :3] * 255 if al is not None else s["fac"][:3] * 255
    C[ok] = c; N = np.full(X.shape[:2], -1); N[ok] = k0; return C, N, Z, S, ok
C0, N0, Z0, S0, ok0 = carte(0); C1, N1, Z1, S1, ok1 = carte(NIV); l0, l1 = C0.mean(2), C1.mean(2); t = 9 if quoi.startswith("hahf") else 41 // 5 * 2 + 1
mx, mn = nd.maximum_filter(l0, t), nd.minimum_filter(l0, t); ciel = ~ok1 & nd.minimum_filter(ok0.astype(int), t).astype(bool); clair = ok1 & (l1 > mx + 30); sombre = ok1 & (l1 < mn - 45); x0, y0, x1, y1 = cad; V = np.zeros_like(ciel); V[y0:y1, x0:x1] = True; im = Image.fromarray(C1.clip(0, 255).astype(np.uint8)); Dr = ImageDraw.Draw(im); n = 0
for nom, m in (("CIEL VISIBLE", ciel), ("TROP CLAIR", clair), ("TROP SOMBRE", sombre)):
    lab, nb = nd.label(nd.binary_closing(m & V, iterations=3) & m & V, structure=np.ones((3, 3))); lab2, nb2 = nd.label(nd.binary_dilation(m & V, iterations=6)); L_ = []
    for i in range(1, nb2 + 1):
        g = (lab2 == i) & m & V; k = g.sum()
        if k < 25: continue
        yy, xx = np.nonzero(g); L_.append((k, yy, xx, g))
    for k, yy, xx, g in sorted(L_, key=lambda e: -e[0])[:12]:
        n += 1; j = np.bincount(N1[g] + 1).argmax() - 1; j0 = np.bincount(N0[g] + 1).argmax() - 1; z = np.nanmean(Z1[g], 0) if ok1[g].any() else np.nanmean(Z0[g], 0); print("%2d %-12s %5d px  (%d,%d)  niveau %d : %-20s teinte %s | niveau 0 : %-20s teinte %s  position %s" % (n, nom, k, xx.mean() - x0, yy.mean() - y0, NIV, S1[j]["noeud"][:20] if j >= 0 else "ciel", C1[g].mean(0).round().astype(int), S0[j0]["noeud"][:20] if j0 >= 0 else "ciel", C0[g].mean(0).round().astype(int), np.round(z, 3)))
        b = (xx.min() - 9, yy.min() - 9, xx.max() + 9, yy.max() + 9); Dr.ellipse(b, outline=(255, 40, 40), width=2); Dr.text((b[2] + 2, b[1]), str(n), fill=(255, 255, 0))
A0 = Image.fromarray(C0.clip(0, 255).astype(np.uint8)).crop(cad); A1 = im.crop(cad); w, h_ = A0.size; W = Image.new("RGB", (2 * w + 8, h_ + 22), (20, 20, 20)); W.paste(A0, (0, 22)); W.paste(A1, (w + 8, 22)); D2 = ImageDraw.Draw(W); D2.text((6, 5), "teintes seules, niveau 0", fill=(255, 255, 255)); D2.text((w + 14, 5), "teintes seules, niveau %d, defauts entoures" % NIV, fill=(255, 255, 255)); W.save(ICI + "n%d_%s.png" % (NIV, quoi)); print(W.size, "defauts", n)
