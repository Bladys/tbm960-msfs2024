W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"
def patch(f, R):
    b = open(W + f, "rb").read(); crlf = b"\r\n" in b; t = b.decode("utf-8").replace("\r\n", "\n")
    for a, c in R:
        assert t.count(a) == 1, (f, t.count(a), a[:110]); t = t.replace(a, c)
    open(W + f, "wb").write((t.replace("\n", "\r\n") if crlf else t).encode("utf-8")); print("ok", f, len(R))
patch("src/fuselage/niveaux.py", [
    ('''def simplifie(o, part, angle=42):
    if part < 1 and len(o.data.polygons):
''', '''def separe_coutures(me):
    """Separe les aretes ou la texture change d'ilot : l'allegement ne melange plus deux endroits de l'image (la livree d'une gouverne se dechirait)."""
    bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.active; L = []
    for e in bm.edges:
        if len(e.link_loops) == 2:
            a, b = e.link_loops
            if a.vert != b.vert and ((a[uv].uv - b.link_loop_next[uv].uv).length > 1e-5 or (a.link_loop_next[uv].uv - b[uv].uv).length > 1e-5): L.append(e)
    if L: bmesh.ops.split_edges(bm, edges=L); bm.to_mesh(me)
    bm.free(); return len(L)


def simplifie(o, part, angle=42, coutures=False):
    if part < 1 and len(o.data.polygons):
        if coutures: separe_coutures(o.data)
''')])
patch("src/fuselage/exportation.py", [
    ('''            simplifie(x, min(1.0, max(niv["mini"][q] * float(o.get("garde", 1.0)), (arete_moyenne(x.data) / niv["arete"][q]) ** 2)))
''', '''            simplifie(x, min(1.0, max(niv["mini"][q] * float(o.get("garde", 1.0)), float(o.get("part%d" % q, 0)), (arete_moyenne(x.data) / niv["arete"][q]) ** 2)), coutures=q <= int(o.get("coutures", 0)))
'''),
    ('''            sans_petits(me, niv["petit"][q], niv["surface"][q])
''', '''            sans_petits(me, float(o.get("petit%d" % q, niv["petit"][q])), float(o.get("surface%d" % q, niv["surface"][q])))
'''),
    ('''    def morceau(self, nom, q, niv):
        """Une piece au niveau q. Les plaques gardent leurs faces, un peu decollees au loin ; le reste est allege puis ses UV sont controlees."""
''', '''    def morceau(self, nom, q, niv):
        """Une piece au niveau q. Les plaques gardent leurs faces, un peu decollees au loin ; le reste est allege puis ses UV sont controlees.
        Reglages propres a une piece : part<q> (part de triangles gardee au moins), petit<q> et surface<q> (morceaux abandonnes), niv (premier niveau sans elle), coutures (dernier niveau ou ses ilots
        de texture sont separes avant l'allegement)."""
'''),
    ('''                json.dump(g, open(p, "w", encoding="utf-8"), indent=1); print(n, os.path.getsize(p[:-5] + ".bin") // 1024, "Ko", [a["name"] for a in g.get("animations", [])])
''', '''                json.dump(g, open(p, "w", encoding="utf-8"), indent=1); print(n, os.path.getsize(p[:-5] + ".bin") // 1024, "Ko, %d rotations remises en signe continu" % signes_continus(p), [a["name"] for a in g.get("animations", [])])
'''),
    ('''from niveaux import *
''', '''from niveaux import *
from signes import signes_continus
''')])
patch("src/fuselage/exporter_fus.py", [
    ('''co = {n: (lis(o.data.vertices, "co", 3) @ np.array(A_)[:3, :3]) / IN ** 2 for n, o in SRC.items()}      # positions dans H, en pouces
''', '''co = {n: (lis(o.data.vertices, "co", 3) @ np.array(A_)[:3, :3]) / IN ** 2 for n, o in SRC.items()}      # positions dans H, en pouces
PEAU = dict(part3=.045, part4=.02, petit4=12.0, surface4=60.0)                    # la peau reste fermee, meme de loin
REGLAGES = ((("QUEUE_DIRECTION_GOUVERNE",), dict(PEAU, coutures=2)), (("QUEUE_PROFONDEUR_GAUCHE", "QUEUE_PROFONDEUR_DROITE"), dict(PEAU, coutures=1)),
            (("QUEUE_BOUDIN_",), dict(part2=.20, part3=.20, part4=.05)),          # degivreurs noirs : trop alleges, ils passaient sous la peau de la derive
            (("ISSUE_CADRE",), dict(part2=.20, niv=3)),                           # cadre interieur de l'issue : trop allege, il traversait la tole
            (("PEAU_FEUILLURE",), dict(niv=2)),                                   # levre noire sous le capot : fente de 3 mm, invisible a 23 m
            (("CABLE_CAB_",), dict(petit1=0.0, surface1=0.0)),
            (("PEAU_", "PC_TOLE", "PP_PEAU", "SOUTE_PORTE_PEAU", "ISSUE_PEAU", "QUEUE_", "KARMAN_"), PEAU))
for n, o in SRC.items():
    for k, v in next((d for debuts, d in REGLAGES if n.startswith(debuts)), {}).items(): o[k] = v
'''),
    ('''FOND = {2: 4.0, 3: 16.0}''', '''NIV_CAB = dict(NIV, petit=(0, .7, 2.6, 22, 1e9), surface=(0, .35, 5, 200, 1e9))      # amenagement de la cabine : silhouette seule a 100 m, rien au dernier niveau
NIV_VIT = dict(NIV, petit=(0, .7, 2.6, 6, 8), surface=(0, .35, 5, 25, 40), mini=(1, .20, .040, .02, .01))      # vitres : presentes a tous les niveaux
FOND = {2: 4.0, 3: 16.0}'''),
    ('''        if cab: E.groupe(cab, "CABINE_MESH", coll, V[n], q, NIV)
''', '''        if cab: E.groupe(cab, "CABINE_MESH", coll, V[n], q, NIV_CAB)
'''),
    ('''            for x in vit: E.groupe([x], x if x != nom else x + "_MESH", coll, V[n], q, NIV)
        elif vit: E.groupe(vit, nom + "_VITRES", coll, V[n], q, NIV)
''', '''            for x in vit: E.groupe([x], x if x != nom else x + "_MESH", coll, V[n], q, NIV_VIT)
        elif vit: E.groupe(vit, nom + "_VITRES", coll, V[n], q, NIV_VIT)
'''),
    ('''        for x in (imm if q < 3 else ()):  ''', '''        for x in (imm if q < 4 else ()):  '''),
    ('''            if o:
                u = o.data.uv_layers[0].data;''', '''            if o:
                if q == 3: c_, n_ = lis(o.data.vertices, "co", 3), lis(o.data.vertices, "normal", 3); o.data.vertices.foreach_set("co", (c_ + n_ * .5 * IN).ravel())      # peau tres allegee : le film s'en ecarte
                u = o.data.uv_layers[0].data;''')])
