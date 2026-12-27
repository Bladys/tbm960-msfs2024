# -*- coding: utf-8 -*-
"""pastille.py : petits carres de cuir (10 a 14 cm) calcules a la densite de la planche, eclaires en lumiere rasante, sans rangement ni Blender (leger). python pastille.py nom panneau:t0:q0:q1[:lt] ... -> travail/pa_<nom>.jpg"""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import copy, time, numpy as np, siege as SG, relief as RL
from PIL import Image
from scipy.ndimage import gaussian_filter
from noyau import u
PX = 4.0


def panneaux(p, c, t0, q0, q1, lt):
    p.ts = np.array([max(t0 - 6, p.ts.min()), min(t0 + lt + 6, p.ts.max())]); return p


def carre(p, t0, q0, q1, lt=110.0, px=PX, L=(-.62, .42, .66)):
    p = panneaux(copy.copy(p), None, t0, q0, q1, lt); ch = RL.champ(p); t = np.arange(t0, t0 + lt, 1 / px); i = np.clip(np.searchsorted(ch.t, t), 0, len(ch.t) - 1); im = i[len(i) // 2]; d = ch.d[im]; x = np.arange(np.interp(q0, ch.q, d), np.interp(q1, ch.q, d), 1 / px); q = np.interp(x, d, ch.q); T, Q = np.meshgrid(t[::-1], q, indexing="ij"); X = np.broadcast_to(x, T.shape); r = RL.fonction(p)(ch, T, Q, X + 0.0, T + 0.0, px); P = ch.lit(ch.P, T, Q); N = u(ch.lit(ch.N, T, Q))
    if p.ret if hasattr(p, "ret") else False: pass
    a = u(np.gradient(P, axis=1)); b = -np.gradient(P, axis=0); b = u(b - a * (a * b).sum(-1, keepdims=True)); n0 = np.cross(a, b); N = N * np.sign((N * n0).sum(-1).mean()); gx = np.gradient(r.h, axis=1) * px; gy = -np.gradient(r.h, axis=0) * px; m = N.reshape(-1, 3).mean(0); m /= np.linalg.norm(m); A = a.reshape(-1, 3).mean(0); A = u(A - m * (A @ m)); B = np.cross(m, A) * np.sign((np.cross(m, A) * b).sum(-1).mean()); q_ = np.stack([(N * a).sum(-1) / np.maximum((N * n0).sum(-1), .3) - gx, (N * b).sum(-1) / np.maximum((N * n0).sum(-1), .3) - gy, np.ones(gx.shape)], -1); g = np.minimum(1, 1.9 / np.maximum(np.hypot(q_[..., 0], q_[..., 1]), 1e-6)); q_[..., :2] *= g[..., None]
    dv = -(np.gradient(q_[..., 0], axis=1) - np.gradient(q_[..., 1], axis=0)) * px; k = sum(w * np.clip(gaussian_filter(dv, max(s * px, .8)) * s * 2.2, -1, 1) for s, w in ((1.1, .55), (3.0, .45))); cr, ct = np.clip(k, 0, 1), np.clip(-k, 0, 1); alb = r.alb * ((1 + .035 * ct) * (1 - .22 * cr))[..., None]; occ = r.occ * (1 - .5 * cr); ru = np.clip(r.rug - .065 * np.clip(1.6 * ct, 0, 1) + .11 * cr, .34, .9)
    q_ = u(q_); n = a * q_[..., :1] + b * q_[..., 1:2] + np.cross(a, b) * q_[..., 2:]; n = np.stack([n @ A, n @ B, n @ m], -1); l = np.array(L) / np.linalg.norm(L); nl = np.clip(n @ l, 0, 1); h = u(l + np.array([0, 0, 1.0])); e = 2 / ru ** 4; sp = np.clip(n @ h, 0, 1) ** e * (e + 2) / 8 * .04 * nl; ciel = .34 * (.6 + .4 * n[..., 1]) * occ; c = alb * (ciel + .95 * nl)[..., None] + (sp * 1.1 + .03 * occ * (1 - ru))[..., None]; v = c.mean(-1); s = gaussian_filter(v, 1.5 * px); et = 100 * np.sqrt(gaussian_filter((v - s) ** 2, 6 * px)) / s
    print("%-22s %s  h %.2f a %.2f  contraste local median %.1f %%  pente %.1f deg" % (p.nom, c.shape[:2], r.h.min(), r.h.max(), np.median(et), np.degrees(np.arctan(np.sqrt((gx ** 2 + gy ** 2).mean())))), flush=True); return Image.fromarray((np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))


if __name__ == "__main__":
    I = []; D = {}
    for a in sys.argv[2:]:
        f = a.split(":"); s = f[0].split("_")[0]
        if s not in D: D[s] = {p.nom: p for p in getattr(SG, s if s in ("assise", "dossier") else "appuie_tete")()[2]}
        t0, q0, q1 = map(float, f[1:4]); I.append(carre(D[s][f[0]], t0, q0, q1, float(f[4]) if len(f) > 4 else 110.0))
    H = 560; I = [i.resize((int(i.width * H / i.height), H), Image.LANCZOS) for i in I]; W = Image.new("RGB", (sum(i.width + 6 for i in I), H), "white"); x = 0
    for i in I: W.paste(i, (x, 0)); x += i.width + 6
    W.save("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/travail/pa_%s.jpg" % sys.argv[1], quality=94); print(W.size)
