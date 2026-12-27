import sys; sys.dont_write_bytecode = True
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, famille as FA, file_attente, bpy, bmesh, numpy as np, pieces_aile_mecavolet as M
def test(p, nom):
    o = M.objet(p, nom); bm = bmesh.new(); bm.from_mesh(o.data); b = [e for e in bm.edges if len(e.link_faces) != 2]; print("OUV", nom, len(b))
    for e in b: print("OUV    ", [np.round(np.array(v.co) / .0254 * 25.4, 2).tolist() for v in e.verts])
    return []
g = M.V.GAL["C"][0]; s0, s1 = M.G.RAIL_CENTRAL["chape"]["s"]; w = (s1 - s0) / 2; o, l = 2.75, 40.2
C = M.coins([(o - l, -w, 11), (-15, -w + 6, 9), (18, -w + 6.1, 9), (o + l, -w, 11), (o + l, w, 11), (18, w - 6, 9), (-15, w - 6.1, 9), (o - l, w, 11)], 30); print("OUV", len(C), [tuple(np.round(c, 2)) for c in C]); H4 = [(o + x, y) for x in (-28, 28) for y in (-w + 13, w - 13)]
for e in test(M.plaque(C, -5.0, 0, [(M.rond(x, y, 3.2, 10), "bronze") for x, y in H4], ch=.8), "A"): print("OUV  ", [np.round(np.array(v.co) / .0254 * 25.4, 2).tolist() for v in e.verts])
for e in test(M.plaque(C, -5.0, 0, [], ch=.8), "B"): print("OUV  ", [np.round(np.array(v.co) / .0254 * 25.4, 2).tolist() for v in e.verts])
for r1, r2 in ((11, 6), (11, 4), (8, 9)):
    C2 = M.coins([(o - l, -w, r1), (-15, -w + 6, r2), (18, -w + 6.1, r2), (o + l, -w, r1), (o + l, w, r1), (18, w - 6, r2), (-15, w - 6.1, r2), (o - l, w, r1)], 30); test(M.plaque(C2, -5.0, 0, [(M.rond(x, y, 3.2, 10), "bronze") for x, y in H4], ch=.8), "A%g_%g" % (r1, r2))
hs = M.h_peau("C", np.array([-46.0, 30.0]), 0.0) - 4.2; J = M.FO.enveloppe([(-44, hs[0] - 1.2, 1.2), (30, hs[1] - 1.2, 1.2), (g[0], g[1], 12.0)], 24)
for e in test(M.blo(J, 10.5, 15.5, .8, bas=.8), "J"): print("OUV  ", [np.round(np.array(v.co) / .0254 * 25.4, 2).tolist() for v in e.verts])
for a in (-1, 1): 
    for e in test(M.ext([(-40, hs[0] + .5), (-40, hs[0] - 7), (26, hs[1] - 7), (26, hs[1] + .5)], min(a * 15.3, a * 16.4), max(a * 15.3, a * 16.4)), "K"): print("OUV  ", [np.round(np.array(v.co) / .0254 * 25.4, 2).tolist() for v in e.verts])
