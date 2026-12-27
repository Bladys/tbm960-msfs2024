# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils")
from remplace import remplace
S = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/tablette/src/"
remplace(S + "fabrique_tablette.py", [
('''"""Fabrique TBM960_TABLETTE_LOD0..3 : support pose sur la glace du pilote, tablette mobile, logement de la planche.
python fabrique_tablette.py [dossier de sortie] [fichier de place .json] [niveaux]"""
import json, os, subprocess, sys
''', '''"""Fabrique TBM960_TABLETTE_LOD0..3 : support pose sur la glace du pilote, tablette mobile, logement de la planche.
python fabrique_tablette.py [dossier de sortie] [fichier de place .json] [niveaux]
Le depliage du niveau 0 est lu dans travail/uv_tablette.npz et les planches 2048 dans <sortie>/texture. Si la forme change (« planche a refaire »), dans l'ordre :
  python fabrique_tablette.py ... (ecrit travail/a_cuire.pkl) ; blender --background --python cuit_tablette.py -- <travail> ; python peint_tablette.py <sortie>/texture ; python fabrique_tablette.py ..."""
import json, os, pickle, subprocess, sys
'''),
("import geo as G, pose as P, pieces_tab as Q, leger as L\n", "import geo as G, pose as P, pieces_tab as Q, leger as L, coque as CO\n"),
('''    for k, g, X, F, m, N in Q.pieces(q):
''', '''    neuves = [(k, "T", X, F, m, L.normales(X, F)[0]) for k, (X, F, m) in [("coque", CO.coque(q))] + (CO.boutons() if q == 0 else [])]      # coque continue de la tablette
    for k, g, X, F, m, N in Q.pieces(q) + neuves:
'''),
('''    for k in Q.TEXTE:
        if q > 1 or (q == 1 and "Beam" not in k): continue
        c, u, n = Q.quad_texte(k, .00006 if q == 0 else .0004); T = M[P.GR[k]]; c = c @ T[:3, :3].T + T[:3, 3]; n = T[:3, :3] @ n; I = np.array([[0, 1, 2], [0, 2, 3]]); D[noeud[P.GR[k]]].tri(c[I], np.tile(n, (2, 3, 1)), u[I], len(noms)); noms.append(k)
    return {n: m.fin() for n, m in D.items()}, noms
''', '''    return {n: m.fin() for n, m in D.items()}, noms


def haute(M):
    """pieces entieres du fichier de l'utilisateur, posees : elles donnent le relief et les couleurs de la planche. (nom, groupe, sommets, faces, matiere par face)"""
    R = []
    for k, o in P.O.items():
        if k == "Display | Black glass (off)": continue
        T = M[P.GR[k]]; X = P.sommets(k) @ T[:3, :3].T + T[:3, 3]; F = [tuple(f) for f in o["normal"]["f"]]; F = [f[::-1] for f in F] if np.linalg.det(np.array(o["monde"])[:3, :3]) < 0 else F; R.append((k, P.GR[k], X, F, [o["matieres"][m] for m in o["normal"]["m"]]))
    return R


def planche(D, noms, M, A, C):
    """remplace les cases de couleur du niveau 0 par le depliage de la planche peinte ; ecrit de quoi le refaire quand la forme a change"""
    n3 = ("TAB_SUPPORT", "TAB_GRIFFES", "TAB_CORPS"); f = os.path.join(TRAV, "uv_tablette.npz"); ok = False; pickle.dump(dict(basse={n: D[n] for n in n3}, noms=noms, haute=haute(M), pal=Q.PAL, case=Q.CASE, planche=(Q.TX, Q.CP, Q.RANG), axes=(A, C)), open(os.path.join(TRAV, "a_cuire.pkl"), "wb"))
    if os.path.exists(f): Z = np.load(f); ok = all(Z[n + "_V"].shape == D[n][0].shape and np.abs(Z[n + "_V"] - D[n][0]).max() < 3e-6 for n in n3)
    if ok:
        for n in n3: D[n] = [D[n][0], D[n][1], Z[n + "_U"], D[n][3]]
    print("planche du niveau 0 :", "depliage relu" if ok else "A REFAIRE (cuit_tablette.py puis peint_tablette.py) ; cases de couleur en attendant"); return ok
'''),
('''os.path.join(ICI, "..", "..", "poste", "outils", "rayons.exe")''', '''os.path.join(ICI, "..", "..", "outils", "vus.exe")'''),
('''"extras": {}, "occlusionTexture": {"index": 1},''', '''"extras": {}, "normalTexture": {"index": 2}, "occlusionTexture": {"index": 1},'''),
('''            if caches: D, ret = retire_caches(D, M, A, info)
''', '''            if caches: D, ret = retire_caches(D, M, A, info)
            if q == 0: planche(D, noms, M, A, C)
'''),
('''for s in ("ALBD", "COMP")]; j["textures"] = [{"sampler": 0, "source": i} for i in (0, 1)];''', '''for s in ("ALBD", "COMP", "NORM")]; j["textures"] = [{"sampler": 0, "source": i} for i in (0, 1, 2)];'''),
('''if len(sys.argv) > 3 else range(NIV)); Q.textures(os.path.join(S, "texture")); K.ecrit(S)''', '''if len(sys.argv) > 3 else range(NIV)); K.ecrit(S)'''),
])
remplace(S + "comportement.py", [
('''<ForceNoAlpha>true</ForceNoAlpha></BitmapConfiguration>')''', '''<ForceNoAlpha>true</ForceNoAlpha></BitmapConfiguration>'); e(os.path.join(S, "texture", "TBM960_TABLETTE_NORM.png.xml"), NORM_XML)'''),
])
