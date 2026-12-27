"""apres retouche_k.py. python retouche_l.py <pieces_fus_empennage.py> : l'aiguille au coin du joint du saumon prend les normales des tôles qui la bordent"""
import sys; f = sys.argv[1]; s = open(f, encoding="utf-8").read(); a = "    me.normals_split_custom_set(np.stack([C[:, 0], -C[:, 2], C[:, 1]], 1).tolist()); me.update(); o[\"normales\"] = \"champ\""; assert s.count(a) == 1
b = '''    if nom == "QUEUE_DERIVE":                                                      # aiguille de .04 po au coin du joint du saumon : normales des tôles qui la bordent, sinon un fil gris
        Y = [(1.323, 95.6, -365.3), (1.541, 94.876, -366.31), (1.785, 93.7, -367.889)]; X = np.empty(3 * nv); me.vertices.foreach_get("co", X); X = h(X.reshape(-1, 3)) / IN; z = np.repeat(np.r_[0, np.cumsum(tot)][:-1], tot); k = 0
        for i, n_ in zip(np.r_[0, np.cumsum(tot)][:-1], tot):
            q = np.abs(X[vi[i:i + n_]]) * [1, 1, -1]
            if n_ == 3 and all(np.linalg.norm(q - y, axis=1).min() < .02 for y in Y):
                k += 1
                for l in range(i, i + 3): e = [u for u in autour[int(vi[l])] if abs(N[f[u]][0]) > .9 and N[f[u]][0] * X[vi[l]][0] > 0]; C[l] = C[max(e, key=lambda u: aire[f[u]])]
        assert k == 2, "aiguilles du joint du saumon : %d au lieu de 2" % k
'''.replace("; z = np.repeat(np.r_[0, np.cumsum(tot)][:-1], tot)", "")
c = 'boudin(G + .06 * N, "noir_brillant", h=.012'; assert s.count(c) == 1; s = s.replace(c, c.replace("noir_brillant", "degivreur"))      # embouts : la matiere du boudin, dont peindre_fus aplatit le relief ; l'arrondi cuit, plus fin qu'un pixel, y laissait un trait clair au hasard du rangement
open(f, "w", encoding="utf-8").write(s.replace(a, b + a)); print("retouche_l", f)
