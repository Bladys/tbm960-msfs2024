exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/nez_2512/essai_classes.py", encoding="utf8").read().split("AS.habille(Z)")[0])
for z in Z:                                       # controle independant de grains.classes : densite de chaque triangle contre celle de sa matiere, tous objets reunis
    T = {}
    for o in Z[z]:
        if o.type != "MESH" or not o.data.uv_layers: continue
        me = o.data; me.calc_loop_triangles(); W = np.array(o.matrix_world)[:3, :3]
        for t in me.loop_triangles:
            n = me.materials[t.material_index].name if me.materials and me.materials[t.material_index] else ""
            if "__PANNEAU" not in n: continue
            P = [W @ np.array(me.vertices[v].co) for v in t.vertices]; U = [me.uv_layers.active.data[l].uv for l in t.loops]; T.setdefault(n, []).append((np.linalg.norm(np.cross(P[1] - P[0], P[2] - P[0])), abs((U[1][0] - U[0][0]) * (U[2][1] - U[0][1]) - (U[1][1] - U[0][1]) * (U[2][0] - U[0][0]))))
    for n, L in sorted(T.items()): a, b = np.array(L).T; r = np.sqrt(b / np.maximum(a, 1e-15)) / np.sqrt(b.sum() / a.sum()); print("CONTROLE %s : aire %.0f, surface a +-20 %% de la moyenne : %.0f %%, a +-35 %% : %.0f %%" % (n, a.sum(), 100 * a[abs(np.log(np.maximum(r, 1e-9))) < np.log(1.2)].sum() / a.sum(), 100 * a[abs(np.log(np.maximum(r, 1e-9))) < np.log(1.35)].sum() / a.sum()))
AS.habille(Z); RE.prepare("jour", 48); RE.vise((10, 8, -114.6), IM + "g_gauche2.png", d=380, cap=-10, site=16, champ=40); RE.vise((0, 19.5, -114.6), IM + "g_centre2.png", d=420, cap=0, site=8, champ=34)
