"""retouches du 25/12 a 4 h : loin.py (doublons, libre=1, dernier niveau), exporter_fus.py (fente, relief plafonne, reserve des etiquettes), verifier_export_fus.py (fente)"""
import os, sys
S = "refonte/avion/src/"
def lis(p): return open(S + p, encoding="utf-8", newline="").read()
def ecris(p, t): compile(t, p, "exec"); open(S + p, "w", encoding="utf-8", newline="").write(t); print("ecrit", p, len(t))
def change(t, L):
    for a, b in L: assert t.count(a) == 1, (t.count(a), a[:90]); t = t.replace(a, b)
    return t

t = lis("loin.py"); nl = "\r\n" if "\r\n" in t else "\n"; t = t.replace("\r\n", "\n")
i = t.index("def decoupe(X, T, pas):"); j = t.index("def decoupe(X, T, pas):", i + 10); t = t[:i] + t[j:]; assert t.count("def decoupe(") == t.count("def carreaux(") == 1 and "_proches" not in t
t = change(t, [
 ('OPTIONS = {1: {}, 2: {}, 3: dict(bord=1, couture=.2, image=.1)}      # de pres, bords et coutures d\'image tenus serres ; au-dela de 70 m, un pixel fait 4 cm',
  'OPTIONS = {1: dict(libre=1), 2: dict(libre=1), 3: dict(libre=1, bord=1, couture=.2, image=.1)}      # libre : deux morceaux qui se touchent peuvent fusionner, l\'ecart de forme baisse (au niveau 3, de 19 a 2 mm) ; de pres, bords et coutures d\'image tenus serres ; au-dela de 70 m, un pixel fait 4 cm'),
 ('recoins qui arretent l\'outil), puis allegee, puis chaque triangle reprend l\'image de l\'ilot qu\'il couvre le plus. dens : (densite, repere) ; force : triangles pris d\'office (vitres)."""\n    d, m = dens; f = np.zeros(len(g.C), bool) if force is None else force; i = np.nonzero',
  'recoins qui arretent l\'outil), puis allegee, puis chaque triangle reprend l\'image de l\'ilot qu\'il couvre le plus, pris dans les planches principales : une ou deux matieres. dens : (densite, repere) ; force : triangles pris\n    d\'office (vitres)."""\n    d, m = dens; f = np.zeros(len(g.C), bool) if force is None else force; o = np.nonzero(tous & g.vu & (px > 0))[0]; o = o[np.argsort(d[o])]; c = np.cumsum(px[o]); m = min(m, float(d[o[np.searchsorted(c, .5 * c[-1])]]))      # la cabine, vue a travers ses glaces, se compare a elle-meme\n    i = np.nonzero'),
 ('gros = (np.bincount(c, a) > 6 * pas ** 2)[c]; T, s = T[gros], s[gros]; cible = 1.5 * budget; nc = int(T.max()) + 1\n',
  'gros = (np.bincount(c, a) > 6 * pas ** 2)[c]; T, s = T[gros], s[gros]; cible = 1.5 * budget; a = np.bincount(g.M[i], g.aire[i]); i = i[(a > .1 * a.sum())[g.M[i]] | f[i]]\n'),
])
ecris("loin.py", t.replace("\n", nl))

t = lis("fuselage/exporter_fus.py"); nl = "\r\n" if "\r\n" in t else "\n"; t = t.replace("\r\n", "\n")
t = change(t, [
 ("import decoupe as DC, loin as LO, reduction as RD, sommets as SO, seuils as SE\n", "import decoupe as DC, loin as LO, reduction as RD, sommets as SO, seuils as SE, fente_tablette as FT\n"),
 ("    P, C, N, U, F, Q, V, M = [np.concatenate(x) for x in L]; ch = np.array(champ)[Q]",
  "    P, C, N, U, F, Q, V, M = [np.concatenate(x) for x in L]; r = FT.perce(P, C, N, U); print(\"fente du logement de la tablette : %s\" % (\"%d triangles autour\" % r[5].sum() if r else \"RIEN A PERCER, planche de bord absente ou deja percee\"))\n    if r: P, C, N, U, s, neuf = r; F, Q, V, M = F[s], Q[s], V[s] | neuf, M[s]\n    ch = np.array(champ)[Q]"),
 # etiquettes : le choix a part, pour que la reserve de l'allegement soit exacte
 ('def etiquettes(m, q):\n    """etiquettes et bandes fines du modele m au niveau q : entieres, au-dessus de la tole allegee, celles qui se lisent encore. Par morceau : une plaque, une ligne de lettres."""\n',
  '_LISIBLES = {}\n\n\ndef lisibles(m, q):\n    """etiquettes et bandes fines du modele m qui se lisent encore au niveau q. Par morceau (une plaque, une ligne de lettres) : (triangles, normale moyenne). Rend aussi le masque de leurs triangles."""\n    if (m, q) in _LISIBLES: return _LISIBLES[m, q]\n'),
 ("    if q > 2 or not s.any(): return None\n    i = np.nonzero(s)[0]; X_, T_", "    masque = np.zeros(len(g.C), bool); R = _LISIBLES[m, q] = ([], masque)\n    if q > 2 or not s.any(): return R\n    i = np.nonzero(s)[0]; X_, T_"),
 ("nm /= np.maximum(np.linalg.norm(nm, axis=1), 1e-12)[:, None]\n    garde = np.zeros(len(i), bool); D = np.zeros((n, 3)); v = PX[q].sum(0); o = np.nonzero(ORD & g.vu)[0]; monte = []\n",
  "nm /= np.maximum(np.linalg.norm(nm, axis=1), 1e-12)[:, None]; v = PX[q].sum(0); o = np.nonzero(ORD & g.vu)[0]\n"),
 ("        if a is None or d > .02 or not v[o[t_]]: continue                       # la tole dessous ne se voit pas d'aussi loin\n        p = np.concatenate([Y[j].reshape(-1, 3), Y[j].mean(1), Y[j][:, :2].mean(1)]); h = dessus(p, np.repeat(nm[k][None], len(p), 0), (q - 1, q)).max(); e = max(0.0, h + (0, .0003, .0010)[q])\n        if e > .012: print(\"   etiquette laissee : la tole passe a %.0f mm au-dessus (%s)\" % (e * 1000, g.pieces[g.Q[i[j][0]]][\"nom\"])); continue\n        garde[j] = True; D[k] = nm[k] * e; monte.append(e)\n    if not garde.any(): return None\n    s = np.zeros(len(g.C), bool); s[i[garde]] = True; r = couche(s); dep = np.zeros((len(r[\"P\"]), 3)); dep[r[\"T\"]] = D[c[garde]][:, None]; r[\"P\"] += dep; print(\"   etiquettes : %d triangles, %d morceaux, soulevees de %.1f mm au plus\" % (garde.sum(), len(monte), 1000 * max(monte))); return r\n",
  "        if a is None or d > .02 or not v[o[t_]]: continue                       # la tole dessous ne se voit pas d'aussi loin\n        R[0].append((i[j], nm[k])); masque[i[j]] = True\n    return R\n\n\ndef etiquettes(m, q):\n    \"\"\"etiquettes et bandes fines lisibles, entieres, au-dessus de la tole allegee\"\"\"\n    L, D = [], np.zeros((len(g.C), 3)); monte = []\n    for i, nm in lisibles(m, q)[0]:\n        Y = g.X[i]; p = np.concatenate([Y.reshape(-1, 3), Y.mean(1), Y[:, :2].mean(1)]); w = np.repeat(nm[None], len(p), 0); h = dessus(p, w, (q - 1, q)); h[dessus(p, w, (0,)) > .0008] = -1; e = max(0.0, h.max() + (0, .0003, .0010)[q])      # ce que la tole couvre deja au niveau 0 (bout glisse sous un joint) ne compte pas\n        if e > .012: print(\"   etiquette laissee : la tole passe a %.0f mm au-dessus (%s)\" % (e * 1000, g.pieces[g.Q[i[0]]][\"nom\"])); continue\n        L.append(i); D[i] = nm * e; monte.append(e)\n    if not L: return None\n    s = np.zeros(len(g.C), bool); s[np.concatenate(L)] = True; r = couche(s); dep = np.zeros((len(r[\"P\"]), 3)); dep[r[\"T\"]] = D[s][:, None]; r[\"P\"] += dep; print(\"   etiquettes : %d triangles, %d morceaux, soulevees de %.1f mm au plus\" % (s.sum(), len(monte), 1000 * max(monte))); return r\n"),
 # relief : ce qui est deja sous la tole au niveau 0 ne compte pas, 6 mm au plus
 ("h = dessus(p, w, (q - 1, q)); e = h[:n].copy()\n", "h = dessus(p, w, (q - 1, q)); h[dessus(p, w, (0,)) > .0008] = -1; e = h[:n].copy()\n"),
 ("    e = np.maximum(e, 0) + (0, .0003, .0010)[q]; r[\"P\"]", "    e = np.clip(e, 0, .006) + (0, .0003, .0010)[q]; r[\"P\"]"),
 ("prevu = min(int((np.isin(g.atlas, list(\"EU\")) & md).sum()) if q < 2 else 0, .02 * n0); c = couche(np.isin(g.atlas, RELIEF) & md & g.vu) if q < 3 else None; j = compte([c]);",
  "c = [couche(np.isin(g.atlas, RELIEF) & md & g.vu), couche(lisibles(m, q)[1])] if q < 3 else []; j = compte(c);"),
 ("cible = max(.5 * DC.PART[q] * n0, DC.PART[q] * n0 - t - prevu - j[0])      # le relief des toles est garde entier : la tole paie pour lui, jusqu'a la moitie de sa part", "cible = max(.5 * DC.PART[q] * n0, DC.PART[q] * n0 - t - j[0])      # relief des toles et etiquettes sont gardes entiers : la tole paie pour eux, jusqu'a la moitie de sa part"),
 ("a = len(r[\"P\"]) + s + 2 * prevu + j[1]\n", "a = len(r[\"P\"]) + s + j[1] + 100      # 100 : immatriculation\n"),
 ("        cible *= .97 * plafond / a\n", "        cible *= .985 * plafond / a\n"),
])
ecris("fuselage/exporter_fus.py", t.replace("\n", nl))

t = lis("fuselage/verifier_export_fus.py"); nl = "\r\n" if "\r\n" in t else "\n"; t = t.replace("\r\n", "\n")
if "FT.ouverte" not in t:
    t = change(t, [
     ("comportements_fus as CF, decoupe as DC\n", "comportements_fus as CF, decoupe as DC, fente_tablette as FT\n"),
     ("        w = DC.plancher(som); print(", "        if MODELE == \"TBM960_CABINE\" and k < 2: L = [g.acc(p[\"attributes\"][\"POSITION\"])[g.acc(p[\"indices\"]).reshape(-1, 3)] for n in g.N if n[\"name\"] == \"CABINE_MESH\" for p in g.j[\"meshes\"][n[\"mesh\"]][\"primitives\"]]; dit(bool(L) and FT.ouverte(np.concatenate(L)), \"fente du logement de la tablette ouverte dans la planche de bord\")\n        w = DC.plancher(som); print("),
    ])
    ecris("fuselage/verifier_export_fus.py", t.replace("\n", nl))
