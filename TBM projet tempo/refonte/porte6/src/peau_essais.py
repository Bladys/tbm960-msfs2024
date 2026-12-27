# -*- coding: utf-8 -*-
"""essaie chaque exemple de l'en-tete de peau.py et mesure ce qu'il rend. $PY peau_essais.py   (ou bl peau_essais.py : numpy de Blender, sans scipy)"""
import sys, os, time; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src"); import numpy as np, peau as K
R = []; SEUL = os.environ.get("ESSAI", "")


def essai(nom, f):
    if SEUL and SEUL not in nom: return None
    t = time.time()
    try: r = f(); R.append((nom, True)); print("ok     %-34s %5.1f s  %s" % (nom, time.time() - t, r[1] if isinstance(r, tuple) else "")); return r[0] if isinstance(r, tuple) else r
    except Exception as e: R.append((nom, False)); print("ECHEC  %-34s %s : %s" % (nom, type(e).__name__, e)); return None


def juge(m, ouvert=True):
    """sens des faces, normales, ecart a S de la face, aretes a trois faces, triangles ecrases, quadrilateres"""
    t = m.triangles(); P = m.V[t]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); a = np.linalg.norm(n, axis=1) / 2 * K.IN ** 2; g = a > .02; c = (K._unit(n)[g] * K._unit(m.N[t].sum(1))[g]).sum(1)
    e = np.sort(np.concatenate([m.F[:, [0, 1]], m.F[:, [1, 2]], np.where(m.F[:, 3:] >= 0, m.F[:, [2, 3]], m.F[:, [2, 0]]), m.F[m.F[:, 3] >= 0][:, [3, 0]]]), 1); k = np.unique(e, axis=0, return_counts=True)[1]
    assert np.isfinite(m.V).all() and np.isfinite(m.N).all() and np.isfinite(m.UV).all(), "valeurs non finies"; assert k.max() <= 2, "arete a %d faces" % k.max(); assert c.min() > .2, "face a l'envers ou normale fausse (cos %.2f, %d faces)" % (c.min(), int((c < .2).sum()))
    U = m.UV[t]; d = ((U[:, 1, 0] - U[:, 0, 0]) * (U[:, 2, 1] - U[:, 0, 1]) - (U[:, 1, 1] - U[:, 0, 1]) * (U[:, 2, 0] - U[:, 0, 0]))[g]; s = K.densite(m)
    return "%5d tri, %3.0f %% quadri, cos normale mini %.3f, triangles < 0,02 mm2 : %d, UV en miroir : %d, densite 2-98 %% : %.3f-%.3f" % (m.nb, 100 * (m.F[:, 3] >= 0).mean(), c.min(), int((~g).sum()), int((d < 0).sum()), s[2], s[3])


J = lambda f: (lambda: (lambda m: (m, juge(m)))(f()))
essai("point", lambda: (K.point([[30., -130.]], e=2.), "")); essai("normale", lambda: K.normale([[30., -130.]])); essai("exterieur", lambda: K.exterieur([[30., -130.]], 1.2)); essai("epaisseur", lambda: (0, "%.1f mm" % K.epaisseur([[30., -130.]])[0]))
essai("flanc", lambda: (0, str(K.flanc(5.37, -118.53, +1).round(3)))); essai("dessus", lambda: (0, str(K.dessus([6.9, -6.9], [-138.7, -138.7]).round(3).tolist())))
def _aller_retour():
    q = np.stack([np.random.default_rng(1).uniform(-65, 65, 500), np.random.default_rng(2).uniform(-255, -120, 500)], 1); e = np.random.default_rng(3).uniform(-40, 60, 500); q2, e2 = K.vers_carte(K.point(q, e)); d = np.abs(e2 - e).max(); assert d < .01, d; return 0, "aller et retour : %.5f mm, %.5f po" % (d, np.abs(q - q2).max())
essai("vers_carte", _aller_retour); essai("buse GAU_034", lambda: (0, "hauteur devant S : %.1f mm" % K.vers_carte([[22.40, 5.37, -118.53]])[1][0])); essai("courbures", lambda: K.courbures([[30., -130.]])); essai("zebre", lambda: K.zebre(K.point([[30., -130.]]), K.normale([[30., -130.]]), (12.6, 22.3, -142.5)))
essai("toutes les courbes", lambda: ([K.C(n) for n in K.NOMS], "%d courbes" % len(K.NOMS))); essai("verre", lambda: K.verre("F1")); essai("trou_plafond", lambda: K.trou_plafond("SUP_026"))
def _st():
    c = K.C("porte_pilote"); l = c.stations(12); P = c.p(np.r_[l, l[:1]]); d = np.diff(P, axis=0); u = K._unit(d); an = np.degrees(np.arccos(np.clip((u * np.roll(u, -1, 0)).sum(1), -1, 1))); f = []
    for i in range(len(l)): x = np.linspace(l[i], l[i + 1] if i + 1 < len(l) else c.longueur_mm, 9); p = c.p(x); w = K._unit(p[-1] - p[0]); r = p - p[0]; f.append(np.linalg.norm(r - (r @ w)[:, None] * w, axis=1).max() * K.IN)
    assert an.max() < 4.6 and max(f) < .1, (an.max(), max(f)); return 0, "%d points, angle maxi %.2f deg, fleche maxi %.3f mm" % (len(l), an.max(), max(f))
essai("stations", _st)
def _de(): c = K.C("vitre_porte"); d = c.decale(8); x = c.proche(d.q[::40])[1]; assert abs(x - 8).max() < .15, (x.min(), x.max()); return 0, "distance %.2f a %.2f mm" % (x.min(), x.max())
essai("decale", _de); essai("proche", lambda: (0, "l %.0f mm, d %.1f mm" % tuple(float(v[0]) for v in K.C("porte_pilote").proche(K.flanc(20, -146, 1))))); essai("portion", lambda: (0, "%.1f mm" % K.C("porte_pilote").portion(2800, 100).longueur_mm)); essai("ligne", lambda: K.ligne([(40, -150), (41, -200)]))
essai("contour", lambda: (0, "%.0f mm" % K.contour(["montant_arriere_g", "ceinture_g", "porte_cabine", "bas_paroi_g"], dedans=(55, -175), jeu_mm=1.5, coins_mm=5).longueur_mm))
essai("panneau : porte", J(lambda: K.panneau(K.bord("porte_pilote", "dedans"), [K.C("vitre_porte")], bord_mm=2.5, retombee_mm=8, maille_mm=(22, 40))))
essai("panneau : relief", J(lambda: K.panneau(K.bord("porte_pilote", "dedans"), [K.C("vitre_porte")], relief=lambda q: 6 * np.exp(-((q[:, 0] - 44) / 2) ** 2))))
LEGER = dict(maille_mm=(50, 100), pas_mm=30, n_arc=2, bord_mm=1.2, garde_mm=.8)
for n in K.DECOUPES: essai("decoupe " + n, J(lambda: K.panneau(*K.decoupe(n), **LEGER)))
essai("panneau : coffret (creux du plafond)", J(lambda: K.panneau(K.bord("panneau_superieur", "dedans", 1))))
essai("anneau", J(lambda: K.anneau(K.bord("F2", "dehors", 0).decale(40), K.C("F2"), rangs=4))); essai("anneau : entourage de porte", J(lambda: K.anneau(K.C("porte_pilote").decale(30), K.bord("porte_pilote", "dehors"), rangs=3)))
essai("gorge", J(lambda: K.gorge("porte_pilote"))); essai("balayage", J(lambda: K.balayage("ceinture_g", [(-5, 0), (-4, 1.5), (4, 1.5), (5, 0)]))); essai("balayage : tube ferme", J(lambda: K.balayage("vitre_porte", [(6 * np.sin(-w), 6 * np.cos(w)) for w in np.linspace(0, 2 * np.pi, 17)[:-1]][::1], boucle_profil=True)))
for n in ("vitre_porte", "vitre_droite", "F1", "F2", "F3", "R1", "R2", "R3", "R4", "pare_brise_g", "pare_brise_d"): essai("ebrasement " + n, J(lambda: K.ebrasement(n, 12)))
def _ra():
    p = K.panneau(K.C("F2").decale(50), [K.C("F2")], bord_trous_mm=0, retombee_trous_mm=0); e = K.ebrasement("F2", 12); k = len(K.C("F2").stations(14)); A, B = p.V, e.V[:k]; d = np.sqrt(((B[:, None] - A[None]) ** 2).sum(2)); i = d.argmin(1); n = np.degrees(np.arccos(np.clip((p.N[i] * e.N[:k]).sum(1), -1, 1))); u = e.V[k + 1:2 * k + 1] - B; an = np.degrees(np.arcsin(np.clip((K._unit(u) * e.N[:k]).sum(1), -1, 1))); assert d.min(1).max() < 1e-6 and n.max() < .1, (d.min(1).max(), n.max()); return 0, "raccord garniture / ebrasement : %.6f mm, normales %.4f deg" % (d.min(1).max() * K.IN, n.max())
essai("raccord ebrasement", _ra)
essai("uv et detend", lambda: K.detend(K.anneau(K.C("F2").decale(40), "F2", tendre=False))); essai("miroir, etiquette, somme", J(lambda: K.gorge("F2").miroir().etiquette("joint_noir") + K.gorge("F2")))
essai("ouvre", lambda: K.ouvre([[22., 5., -146.]], .5, "PORTE_PILOTE"))
def _j(n, a): p, e = K.panneau(K.bord(n, "dedans"), a, bord_mm=2.5, retombee_mm=8), K.anneau(K.C(n).decale(30), K.bord(n, "dehors"), rangs=2, bord_mm=2.5, retombee_mm=8); r = K.controle_joint(p, e, n); j, m = r["jeu"], np.abs(r["marche"]); assert np.isfinite(j).all() and abs(j - 4).max() < .25 and np.nanmax(m) < .2, (np.nanmin(j), np.nanmax(j), np.nanmax(m), int(np.isnan(j).sum())); return 0, "jeu %.2f a %.2f mm, marche %.3f mm, %d mesures" % (j.min(), j.max(), np.nanmax(m), len(j))
for n, a in (("porte_pilote", ["vitre_porte"]), ("porte_cabine", ["F3"]), ("issue", ["R2"])): essai("controle_joint " + n, lambda: _j(n, a))
if not os.environ.get("VITE"):
  for n, a, b in (("PORTE_PILOTE", "porte_pilote", ["vitre_porte"]), ("PORTE_CABINE", "porte_cabine", ["F3"])): essai("degagement " + n, lambda: (0, "passage mini %.1f mm (chant de 10 mm)" % K.degagement(K.panneau(K.bord(a, "dedans"), b, bord_mm=2.5, retombee_mm=10, tendre=False).garde("bord", "chant").V, n)))
if "bpy" in sys.modules or __import__("importlib").util.find_spec("bpy"): essai("vers_blender", lambda: (lambda o: (o, "%d faces, %d matieres, normales propres %s" % (len(o.data.polygons), len(o.data.materials), o.data.has_custom_normals)))(K.vers_blender(K.anneau(K.C("F2").decale(40), "F2"), "ESSAI_F2", {"face": "CUIR"})))
k = sum(not b for _, b in R); print("%d essais, %d echecs%s" % (len(R), k, " : " + ", ".join(n for n, b in R if not b) if k else ""))
