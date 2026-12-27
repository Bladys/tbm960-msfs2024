W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; f = W + "aile/pieces_aile_mecavolet.py"; t = open(f, encoding="utf-8").read()
def r(a, b):
    global t
    assert t.count(a) >= 1, a[:90]; t = t.replace(a, b)
r('def pond(p, nom, angle=35.0):', '''_DIR = [(math.sqrt(1 - ((i + .5) / 26) ** 2) * math.cos(2.39996 * i), math.sqrt(1 - ((i + .5) / 26) ** 2) * math.sin(2.39996 * i), (i + .5) / 26) for i in range(26)]
def _sans_faces_cachees(bm, portee=3.0):
    """retire les faces qu'aucun rayon ne relie au dehors de l'objet (base des vis, dessous des rondelles, bouts enfonces) : elles ne se voient jamais, l'objet est rigide ; chaque face est eprouvee en son centre et pres de chacun de ses coins"""
    t = BVHTree.FromBMesh(bm); D = [Vector(d) for d in _DIR]; mort = []; L = portee * IN
    for f in bm.faces:
        n = f.normal
        if n.length < .5: continue
        q = n.to_track_quat("Z", "Y"); R = [q @ d for d in D]; c = f.calc_center_median(); vu = False
        for p in [c] + [v.co * .86 + c * .14 for v in f.verts] + [(e.verts[0].co + e.verts[1].co) * .43 + c * .14 for e in f.edges]:
            for d in R:
                if t.ray_cast(p + n * 2e-6, d, L)[0] is None: vu = True; break
            if vu: break
        if not vu: mort.append(f)
    if mort: bmesh.ops.delete(bm, geom=mort, context="FACES")
    return len(mort)


def leger(p, nom, angle=35.0):
    """pond, sans les faces cachees : a reserver aux assemblages de vis, d'ecrous et de tubes (objet ouvert, dit dans la liste)"""
    return pond(p, nom, angle, True)


def pond(p, nom, angle=35.0, cache=False):''')
r('bm = bmesh.new(); bm.from_mesh(o.data); s = [v for v in bm.verts if not v.link_faces]\n    if s: bmesh.ops.delete(bm, geom=s, context="VERTS"); bm.to_mesh(o.data)', 'bm = bmesh.new(); bm.from_mesh(o.data); k = _sans_faces_cachees(bm) if cache else 0; s = [v for v in bm.verts if not v.link_faces]\n    if s: bmesh.ops.delete(bm, geom=s, context="VERTS")\n    if s or k: bm.to_mesh(o.data)')
r("from mathutils.geometry import tessellate_polygon", "from mathutils.geometry import tessellate_polygon\nfrom mathutils.bvhtree import BVHTree")
# liste : add() reconnait les objets sans faces cachees
i = t.index("def pieces():"); a, b = t[:i], t[i:]
for n in ("_axes", "palier_e", "chapes", "chape_c", "attaches_c", "lanieres", "_habille", "support", "ecrou", "arbre", "bielle", "palier(", "somme([ferrure", "sortie", "accouplement", "moteur", "carenage"): b = b.replace("pond(" + n, "leger(" + n)
b = b.replace('L.append(dict(p=p, nom="MVOLET_" + nom', 'L.append(dict(p=p, nom="MVOLET_" + nom, **({"ouvert": 1} if "ouvert" in p else {})'); t = a + b
r('bm.free(); AT.normales_ponderees(o); return o', 'bm.free(); AT.normales_ponderees(o)\n    if cache: o["ouvert"] = 1      # faces cachees retirees, voir _sans_faces_cachees\n    return o')
# proue des carenages fixes : arrondie, large (vraie piece 2148550 vue de dessus)
r('u = np.array([0, .035, .09, .16, .25, .36, .48, .61, .74, .87, 1.0]); s = np.repeat((s0 + (s1 - s0) * u)[:, None], len(a), 1); f = 1 - (1 - u) ** 1.95;', 'u = np.array([0, .012, .04, .09, .16, .26, .38, .52, .68, .84, 1.0]); s = np.repeat((s0 + (s1 - s0) * u)[:, None], len(a), 1); f = u ** .34;')
r('hh = h_peau("C", np.array([-262.0, -108.0]), t) - .5; C = [(-262, hh[0]), (-262, hh[0] - 12), (-236, hh[0] - 24), (-120, hh[1] - 34), (-108, hh[1] - 24), (-108, hh[1])]', 'hh = h_peau("C", np.array([-238.0, -108.0]), t) - .5; C = [(-238, hh[0]), (-238, hh[0] - 16), (-222, hh[0] - 24), (-120, hh[1] - 34), (-108, hh[1] - 24), (-108, hh[1])]')
r('R = P["d"] / 2 - 4', 'R = 24.0'); r('(3.6, 15), (5.4, 14), (8.0, 12), (8.0, 0)], 20, "primaire_vert")', '(3.6, 9.5), (5.4, 9), (8.0, 7.5), (8.0, 0)], 16, "primaire_vert")'); r('p = p + fente(4.4, .7, "cadmium_jaune", 30 * i, 1.2, 5).T(M @ FO.repere((29 * math.cos((60 * i + 30) * RAD) * K, 29 * math.sin((60 * i + 30) * RAD) * K, 4.0 * K), (0, 0, 1)))', 'p = p + fente(3.2, .7, "cadmium_jaune", 30 * i, 1.0, 4).T(M @ FO.repere((17 * math.cos((60 * i + 30) * RAD) * K, 17 * math.sin((60 * i + 30) * RAD) * K, 4.0 * K), (0, 0, 1)))')
open(f, "w", encoding="utf-8", newline="\n").write(t)
