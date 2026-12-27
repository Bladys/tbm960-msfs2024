# -*- coding: utf-8 -*-
"""deuxieme passe sur l'issue : toles vues d'un seul cote, chanfreins rattaches a la carte de leur face, sections reduites aux cotes vus."""
import sys
F = sys.argv[1]; t = open(F, encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:150]); t = t.replace(a, b)


UNE = '''def une_face(o, cache=("cuivre",)):
    """tole vue d'un seul cote : retire les faces de finition `cache` (dos jamais vu) et met le chanfrein du bord dans la carte de sa face ; formes et normales inchangees."""
    me = o.data; lis = lambda c, a, k: (lambda z: (c.foreach_get(a, z), z.reshape(-1, k) if k > 1 else z)[1])(np.zeros(len(c) * k, np.float32 if k > 1 else np.int32)).copy(); h = lambda q: q[:, [0, 2, 1]] * [1, 1, -1]; V = h(lis(me.vertices, "co", 3)) / IN; NN = h(lis(me.corner_normals, "vector", 3)); U = lis(me.uv_layers[0].data, "uv", 2).astype(float); F_ = [tuple(p.vertices) for p in me.polygons]; d = [p.loop_start for p in me.polygons]; M = [me.materials[p.material_index].name for p in me.polygons]
    G = [i for i in range(len(F_)) if M[i] not in cache]; E = {(F_[i][k], F_[i][(k + 1) % 3]): (i, k) for i in G if len(F_[i]) == 3 for k in range(3)}; S_ = {}; Q = []
    for i in G:
        f = F_[i]
        if len(f) != 4: continue
        for k in range(4):
            j = E.get((f[(k + 1) % 4], f[k]))
            if j is None or M[j[0]] != M[i]: continue
            a, b = d[j[0]] + (j[1] + 1) % 3, d[j[0]] + j[1]; c = U[d[j[0]] + (j[1] + 2) % 3]; A, B = V[f[k]], V[f[(k + 1) % 4]]; x = (B - A) / np.linalg.norm(B - A); u = (U[b] - U[a]) / np.linalg.norm(U[b] - U[a]); v = np.array([-u[1], u[0]]); v = -v if (c - U[a]) @ v > 0 else v; Q.append((i, k, U[a].copy(), U[b].copy()))
            for q in ((k + 2) % 4, (k + 3) % 4): w = V[f[q]] - A; s = w @ x; S_.setdefault(f[q], []).append(U[a] + s * u + np.linalg.norm(w - s * x) * v)
    for i, k, ua, ub in Q:
        U[d[i] + k], U[d[i] + (k + 1) % 4] = ua, ub
        for q in ((k + 2) % 4, (k + 3) % 4): U[d[i] + q] = np.mean(S_[F_[i][q]], 0)
    n = sorted({v for i in G for v in F_[i]}); r = {a: b for b, a in enumerate(n)}; c = [d[i] + k for i in G for k in range(len(F_[i]))]; nom = o.name; jette(o); o = T._objet(nom, V[n], [tuple(r[v] for v in F_[i]) for i in G], NN[c], U[c], [M[i] for i in G]); o["ouvert"] = 1; return o
'''
rem('''def issue_ouvre(p, cache=("cuivre",)):''', UNE + '''

def issue_ouvre(p, cache=("cuivre",)):''')
rem('''[(-.14, -.07), (-.14, -.60), (-.12, -.62), (.53, -.62), (.55, -.64), (.55, -.95), (.53, -.97), (-1.15, -.97)], ["joint_noir"] * 5 + ["primaire_vert"] * 2 + ["cuivre"]))''', '''[(-.14, -.07), (-.14, -.62), (.55, -.62), (.55, -.97), (-1.15, -.97)], ["joint_noir"] * 3 + ["primaire_vert", "cuivre"]))''')
rem('''c = _ci(.018, 5.0); p = issue_ouvre''', '''c = _ci(.022, 5.0); p = issue_ouvre''')
rem('''_ci(.018, 4.0), [(-.10, -.60), (-.10, -.33), (-.05, -.215), (.05, -.160), (.17, -.155), (.25, -.215), (.27, -.31), (.27, -.60)], ["joint_caoutchouc"] * 7 + ["cuivre"]))''', '''_ci(.022, 4.0), [(-.10, -.52), (-.085, -.26), (.0, -.165), (.15, -.150), (.25, -.225), (.27, -.55)], ["joint_caoutchouc"] * 5 + ["cuivre"]))''')
rem('''    p = couronne(KI, np.stack([x for x, _ in X_], 1), np.broadcast_to([d for _, d in X_], (len(c), len(X_))), "cadre_porte_gris"); p.angle = 30.0
''', '''    p = issue_ouvre(couronne(KI, np.stack([x for x, _ in X_], 1), np.broadcast_to([d for _, d in X_], (len(c), len(X_))), ["cadre_porte_gris"] * 4 + ["cuivre"] * 2)); p.angle = 30.0      # le dos, contre la structure, ne se voit jamais
''')
rem('''        x0 = float(KI.point([(0.0, a)], -2.40)[0, 0]); p = p + boite(''', '''        x0 = float(KI.point([(0.0, a)], -2.40)[0, 0]); s_, a_ = p.sens, p.angle; p = p + boite(''') if False else None
rem('''maille=(3.6, 9.0), biseau=.04, fin=CREME, fin_dos=CREME, bord=(4.0, 5.0))''', '''maille=(3.6, 9.0), biseau=.05, fin="cuivre", fin_dos=CREME, fin_chant=CREME, bord=(4.0, 5.0)); o = une_face(o)''')
rem('''maille=(3.4, 6.0), biseau=.05, fin=CREME, fin_dos=CREME, bord=(3.4, 3.4))''', '''maille=(3.4, 6.0), biseau=.05, fin=CREME, fin_dos=CREME, bord=(3.4, 3.4))''')
open(F, "w", encoding="utf-8", newline="\n").write(t); print("ok")
