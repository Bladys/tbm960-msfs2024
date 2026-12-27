# mes retouches des fichiers communs du fuselage (export, comportements, controle) ; a appliquer sur les sources reunies.   python moi_fus.py <dossier src>
import ast, os, sys
D = sys.argv[1]


class F:
    def __init__(s, n): s.n = n; s.p = os.path.join(D, n); b = open(s.p, "rb").read(); s.crlf = b"\r\n" in b; s.t = b.decode("utf-8").replace("\r\n", "\n"); s.k = 0
    def r(s, a, b, k=1):
        c = s.t.count(a); assert c == k, (s.n, "attendu %d, trouve %d" % (k, c), a[:140]); s.t = s.t.replace(a, b); s.k += k; return s
    def ecrit(s): ast.parse(s.t); open(s.p, "wb").write((s.t.replace("\n", "\r\n") if s.crlf else s.t).encode("utf-8")); print("%-28s %d corrections" % (s.n, s.k))


# ------------------------------------------------------------------ export
E = F("exporter_fus.py")
E.r("FOND = {2: 4.0, 3: 16.0}", "NIV_FEU = dict(petit=(0, 0, 0, 0, 0), surface=(0, 0, 0, 0, 0), arete=(0, .3, .6, 1.2, 2.5), mini=(1, .5, .25, .10, .05))      # verres et diodes : gardes a tous les niveaux, un feu doit s'allumer de loin [D]\nFOND = {2: 4.0, 3: 16.0}")
E.r("        for x in (feux + imm if q < 3 else ()): E.groupe([x], x, coll, V[n], q, NIV)\n", """        for x in feux: E.groupe([x], x, coll, V[n], q, NIV_FEU)
        for x in (imm if q < 3 else ()):                                              # l'image de l'immatriculation couvre exactement le carre 0-1 : les sommets deplaces par l'allegement y sont ramenes
            o = E.groupe([x], x, coll, V[n], q, NIV)
            if o:
                u = o.data.uv_layers[0].data; a = np.empty(2 * len(u), np.float32); u.foreach_get("uv", a); a = a.reshape(-1, 2); b = (a - a.min(0)) / (a.max(0) - a.min(0)); u.foreach_set("uv", b.ravel()); o.data.update()
""")
E.r("    if q < 3:                                                                     # reperes des feux : axe Z du noeud (glTF) dans le sens du faisceau\n", "    if True:                                                                      # reperes des feux, a tous les niveaux [D] : axe Z du noeud (glTF) dans le sens du faisceau\n")
E.r('E.termine({"TBM960_FUSELAGE": NIV["seuils"]}, "TBM960_FUSELAGE_EXPORT.blend", max(n for _, n in AF.ANIMS.values()))', '''E.termine({"TBM960_FUSELAGE": NIV["seuils"]}, "TBM960_FUSELAGE_EXPORT.blend", max(n for _, n in AF.ANIMS.values()))
# seuils : jamais sous le plancher que le simulateur tire du nombre de sommets (page LOD Selection System) ; il changerait de niveau plus tot que prevu
import re
COURBE = np.array([(0, 0), (2500, 1), (5000, 2), (30000, 12), (60000, 24), (150000, 60), (250000, 100), (500000, 141), (1000000, 200)], float); px = os.path.join(PROJET, "model", "TBM960_FUSELAGE.xml"); tx = open(px, encoding="utf-8").read(); S_ = []
for a, b in re.findall(r'minSize="([\\d.]+)" ModelFile="([^"]+)"', tx):
    g = json.load(open(os.path.join(PROJET, "model", b), encoding="utf-8")); n = sum(g["accessors"][p["attributes"]["POSITION"]]["count"] for m in g["meshes"] for p in m["primitives"]); S_.append((b, float(a), float(np.interp(n, COURBE[:, 0], COURBE[:, 1])), n))
for i, (b, a, w, n) in enumerate(S_):
    v = a if i == len(S_) - 1 else max(a, float(np.ceil(w * 10.2) / 10)); tx = re.sub(r'minSize="[\\d.]+" ModelFile="%s"' % re.escape(b), 'minSize="%g" ModelFile="%s"' % (v, b), tx); print("seuil %-28s %7d sommets, plancher %.1f %%, demande %g, ecrit %g" % (b, n, w, a, v))
open(px, "w", encoding="utf-8").write(tx)''')
E.ecrit()

# ------------------------------------------------------------------ controle de l'export : plus d'images entre les reperes
V = F("verifier_export_fus.py")
V.r("for i in ((0, n // 5, n // 2, int(.63 * n), int(.8 * n), n) if c not in AF.GOUV else (0, n // 4, n // 2, 3 * n // 4, n))]", "for i in (sorted({0, n // 5, n // 2, int(.63 * n), int(.8 * n), n} | set(range(0, n + 1, max(1, n // 25)))) if c not in AF.GOUV else (0, n // 4, n // 2, 3 * n // 4, n))]")
V.ecrit()

# ------------------------------------------------------------------ comportements : eclairage qui suit les portes, accent
C = F("comportements_fus.py")
C.r("<TOOLTIPS_TITLE_ID>Oxygene</TOOLTIPS_TITLE_ID>", "<TOOLTIPS_TITLE_ID>Oxygène</TOOLTIPS_TITLE_ID>")
C.r('''

def anime(ident, anim, code, note):
''', '''

def eclaire(ident, points, circuit, evenement, note):
    """Eclairage qui suit les portes, comme le contacteur du cadre : allume a l'ouverture, eteint a la fermeture ; entre les deux, le joueur garde la main."""
    ouvert = " ".join("(A:%s, Percent) 3 &gt;" % (OPEN % p) for p in points) + " or" * (len(points) - 1)
    return """		<!-- %s -->
		<Component ID="%s">
			<UseTemplate Name="ASOBO_Update_Template">
				<UPDATE_FREQUENCY>2</UPDATE_FREQUENCY>
				<UPDATE_CODE>%s sp0 l0 (L:1:TBM960_%s, Bool) != if{ l0 (&gt;L:1:TBM960_%s, Bool) '%s'_n l0 (&gt;K:2:%s) }</UPDATE_CODE>
			</UseTemplate>
		</Component>
""" % (note, ident, ouvert, ident, ident, circuit, evenement)


# les feux de type cabine n'eclairent que la vue interieure [D] page systems.cfg ; notre cabine est dans le modele exterieur : circuits de feu de logo (coffre) et de reconnaissance (cabine), que le TBM n'a pas, empruntes pour elle
ECLAIRAGE = (("CoffreAvant",), eclaire("ECLAIRAGE_COFFRE", ("CoffreAvant",), "CircuitCoffre", "LOGO_LIGHTS_SET", "Lampe du coffre avant : elle suit la porte du coffre")), (("PorteCabine", "PortePilote"), eclaire("ECLAIRAGE_CABINE", ("PorteCabine", "PortePilote"), "CircuitCabine", "RECOGNITION_LIGHTS_SET", "Lampes de cabine : elles suivent la porte de cabine et la porte pilote"))


def anime(ident, anim, code, note):
''')
C.r('''        if z and an(a): T += ouvrant(p, a, z, titre, note)
''', '''        if z and an(a): T += ouvrant(p, a, z, titre, note)
    T += "".join(t for _, t in ECLAIRAGE)
''')
C.ecrit()

# ------------------------------------------------------------------ images : helice posee sur son axe incline
I = F("rendre_fus.py")
I.r('    with bpy.data.libraries.load(f, link=True) as (src, dst): dst.objects = [n for n in src.objects]\n', '''    helice = "HELICE" in os.path.basename(f).upper()                                 # le modele de l'helice est droit dans son repere : il se pose sur l'axe incline de l'avion
    with bpy.data.libraries.load(f, link=not helice) as (src, dst): dst.objects = [n for n in src.objects]
    if helice:
        cal = bpy.data.objects.new("CALAGE_HELICE", None); SC.collection.objects.link(cal); cal.matrix_world = Matrix(calage_blender().tolist())
        for o in dst.objects:
            if o is not None and o.parent is None: o.parent = cal; o.matrix_parent_inverse = Matrix()
''')
I.r("from exportation import vers_blender\n", "from exportation import vers_blender\nfrom cotes import calage_blender\n")
I.ecrit()
