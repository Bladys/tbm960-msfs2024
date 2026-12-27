"""Ecart entre les facettes des grandes peaux et la surface commune, hors des zones cachees sous les boudins : pires triangles."""
import sys; sys.dont_write_bytecode = True
CO = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path.insert(0, CO)
import chemin, famille as FA, bpy, numpy as np, cotes_aile as G, pieces_aile_peau as P
np.set_printoptions(suppress=True, precision=3, linewidth=170)
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
for n, y, bh in (("AILE_EXTRADOS", G.y_haut, G.BOUDIN_H), ("AILE_INTRADOS", G.y_bas, G.BOUDIN_B)):
    o = bpy.data.objects[n]; me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); V = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); T = np.array([t.vertices[:] for t in me.loop_triangles])
    b = np.array([(i, j, 6 - i - j) for i in range(7) for j in range(7 - i)]) / 6.0; Q = np.einsum("kj,tjd->tkd", b, V[T]); nn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-12
    q = Q.reshape(-1, 3); d = (q[:, 1] - y(q[:, 0], q[:, 2])).reshape(len(T), -1) * np.abs(nn[:, 1:2]); fr = (q[:, 2] - bh(q[:, 0])).reshape(len(T), -1); lat = np.abs(nn[:, 1]) > .3; d[fr > -.05] = 0; d[~lat] = 0; e = np.abs(d).max(1); k = np.argsort(-e)[:28]
    print(n, "triangles", len(T), "hors boudin : nb > .02 :", int((e > .02).sum()), " > .03 :", int((e > .03).sum()), " > .05 :", int((e > .05).sum()))
    for i in k[:28]: j = int(np.argmax(np.abs(d[i]))); L = [np.linalg.norm(V[T[i, a]] - V[T[i, (a + 1) % 3]]) for a in range(3)]; print("   %.3f en %s  cotes %s" % (d[i, j], Q[i, j], np.array(L)))
