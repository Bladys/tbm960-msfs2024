# -*- coding: utf-8 -*-
"""Essai SUR IMAGE SEULEMENT (aucun modele ecrit) : ancienne porte pilote et ancien cadre (avion/projet) poses dans le poste detaille d'aujourd'hui. Sert a savoir si les remettre est possible.
usage : v_remise.py dehors | chocs"""
import rendu
from cale_vrai import *
from scipy.spatial import cKDTree
P0 = rendu.P; AV = T + "avion/projet/"; A = cKDTree(np.load(ICI + "jours.npz")["P"]); R = .115
bord = lambda V: A.query(V.mean(1).astype(float))[0] < R
def vieux(n, m, V):
    if n.startswith(("PORTE_PILOTE", "PP_")): return np.ones(len(V), bool)
    if n == "CABINE_MESH" or (n == "FUSELAGE_MESH" and m in ("TBM960_OUVRANTS", "TBM960_ETIQUETTES")): return bord(V)
    return np.zeros(len(V), bool)
def neuf(n, m, V):
    if n.startswith(("PORTE_PILOTE", "PP_", "POR_")): return np.zeros(len(V), bool)
    if n == "COCKPIT_COQUE" or (n == "FUSELAGE_MESH" and m in ("TBM960_OUVRANTS", "TBM960_ETIQUETTES")): return ~bord(V)
    return np.ones(len(V), bool)
def monte(temps, autres=("COCKPIT",)):
    rendu.P = AV; S = charge(["FUSELAGE"], temps, vieux); rendu.P = P0; return S, charge(["FUSELAGE"] + list(autres), temps, neuf)
if __name__ == "__main__" and sys.argv[1] == "dehors":
    f = T + "fuselage/recherche/portes/hahf_pilote.jpg"; im0 = Image.open(f).convert("RGB"); L, H = im0.size; K = np.load(ICI + "cam_hahf_pilote.npy"); w = 1500; h = round(w * H / L); b = (120, 340, 860, 1440)
    a, n = monte(OUVERT); im, Q = rend(a + n, K, w, h, None, soleil=(.75, .6, .3), force=1.1); c = Image.open(ICI + "cote_avant_apres_pilote.png"); ww, hh = b[2] - b[0], b[3] - b[1]; W = Image.new("RGB", (3 * ww + 16, hh + 26), (20, 20, 20)); D_ = ImageDraw.Draw(W)
    for k, (t, i) in enumerate((("AUJOURD'HUI", c.crop((ww + 8, 26, 2 * ww + 8, 26 + hh))), ("ESSAI : ancienne porte et ancien cadre dans le poste d'aujourd'hui", im.crop(b)), ("vrai TBM 960 F-HAHF", im0.resize((w, h), Image.LANCZOS).crop(b)))): W.paste(i, (k * (ww + 8), 26)); D_.text((k * (ww + 8) + 8, 7), t, fill=(240, 240, 240))
    W.save(ICI + "essai_remise_pilote.png"); print(W.size)
if __name__ == "__main__" and sys.argv[1] == "chocs":
    rng = np.random.default_rng(1)
    def seme(V, pas=.0025):
        V = V.astype(float); a = np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1) / 2; k = np.repeat(np.arange(len(V)), np.maximum(1, np.ceil(a / pas ** 2)).astype(int)); s, u = np.sqrt(rng.random(len(k)))[:, None], rng.random(len(k))[:, None]
        n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-20; return (1 - s) * V[k, 0] + s * (1 - u) * V[k, 1] + s * u * V[k, 2], n[k]
    q_ = float(sys.argv[2]) if len(sys.argv) > 2 else 0; TP = {m: {k: v * q_ for k, v in d.items() if "PILOTE" in k or "POR_" in k or "TAB_PORTE" in k} for m, d in OUVERT.items()} if q_ else {}; a, n = monte(TP, ("COCKPIT", "TABLETTE")); G = np.concatenate([s["V"] for s in a if s["noeud"].startswith(("PORTE_PILOTE", "PP_BOU", "PP_LEVIER_I")) and s["mat"] == "TBM960_CABINE"]); g, gn = seme(G); lo, hi = g.min(0) - .03, g.max(0) + .03
    print("ancienne garniture, ouverture %d %% : boite" % (q_ * 100), lo.round(2), hi.round(2), len(g), "points"); D_ = {}
    for s in n:
        if s["noeud"].startswith(("PORTE_PIL", "PP_", "MP_", "VITRE_PIL")) or s["verre"]: continue
        c = s["V"].mean(1); k = ((c > lo) & (c < hi)).all(1)
        if k.any(): D_.setdefault((s["module"], s["noeud"]), []).append(s["V"][k])
    GA = cKDTree(g)
    for (m, nd), L_ in sorted(D_.items()):
        V = np.concatenate(L_); q, qn = seme(V); e, i = GA.query(q); h = ((q - g[i]) * gn[i]).sum(1); lat = np.sqrt(np.maximum(e ** 2 - h ** 2, 0)); dd = (lat < .004) & (h < -.002) & (h > -.05); pr = e < .0025
        if pr.sum() + dd.sum() > 12:
            z = q[pr | dd]; print("  %-9s %-26s touche %6.1f cm2, derriere la garniture %6.1f cm2 (jusqu'a %2.0f mm)  de %s a %s" % (m, nd, pr.sum() * .0625, dd.sum() * .0625, -h[dd].min() * 1e3 if dd.any() else 0, z.min(0).round(2), z.max(0).round(2)))
if __name__ == "__main__" and sys.argv[1] == "dedans":        # porte fermee, vue du siege du pilote
    I = []; o = (.24, .52, -3.52); v = (.60, .20, -3.30); K = vers(o, v, champ=1.05); L, H = 1000, 900
    a, n = monte({}, ("COCKPIT",)); SA = charge(["FUSELAGE", "COCKPIT"], {})
    for t, S in (("AUJOURD'HUI, porte fermee, vue du siege", SA), ("ESSAI : ancienne porte et ancien cadre", a + n)): im, Q = rend(S, K, L, H, None, soleil=(.5, .7, .4), force=.9); im = im.convert("RGB"); I.append((t, im))
    W = Image.new("RGB", (2 * L + 8, H + 24), (20, 20, 20)); D_ = ImageDraw.Draw(W)
    for k, (t, i) in enumerate(I): W.paste(i, (k * (L + 8), 24)); D_.text((k * (L + 8) + 8, 6), t, fill=(240, 240, 240))
    W.save(ICI + "essai_remise_dedans.png"); print(W.size)
