# -*- coding: utf-8 -*-
"""construit.py : pieces (ecrites par exporte.py) -> objets Blender BAS et HAUT, mouvements, inscriptions, images, controles, cuisson. Lance par tour.sh.
blender -b --factory-startup -t 4 --python construit.py -- <etape> [vues...]      etapes : volumes, detail, bas, cuit, controle, images"""
import sys, os, math, time, json
D = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d"; Z = D + "/zones/console"
sys.path[:0] = [D + "/socle", Z + "/outils"]
from atelier import *
import matieres as MA, rendu as RE, repere as R, pieces as P, gravures as GV, controle
from mathutils import Matrix, Vector
VAL = json.load(open(Z + "/brouillon/valeurs.json")); B4 = lambda M: Matrix(R.matrice_blender(np.asarray(M, float)).tolist())
def lit(N):
    """pieces ecrites par exporte.py : {nom: (Piece, M, parent)}"""
    A = np.load(Z + "/brouillon/pieces_%d.npz" % N); r = {}
    for k, par, fins in json.loads(bytes(A["__j"]).decode()):
        p = Piece(); p.v = A[k + "|v"]; n = A[k + "|n"]; o = np.r_[0, np.cumsum(n)]; f, u = A[k + "|f"].tolist(), A[k + "|u"].tolist(); p.f = [tuple(f[a:b]) for a, b in zip(o[:-1], o[1:])]; p.uv = [u[a:b] for a, b in zip(o[:-1], o[1:])]; p.m = [fins[i] for i in A[k + "|m"].tolist()]; r[k] = (p, A[k + "|M"], par)
    return r
FINS = {  # nom : (srvb, rugosite, metal, var. couleur, var. rugosite, usure, salete, grain, libelle)
    "toile": ((44, 44, 47), .88, 0, .10, .04, ((74, 74, 76), .12), .22, ("toile", 1.15, .130), "toile tissee des levres de la manette"),
    "simili": ((40, 40, 42), .60, 0, .05, .06, ((92, 90, 88), .22), .22, ("cuir", 1.5, .075), "simili de la caisse"),
    "plastique_pommeau": ((46, 46, 49), .32, 0, .03, .07, ((78, 78, 80), .20), .14, ("grain", .35, .010), "plastique satine du pommeau"),
    "blanc_casse": ((212, 202, 197), .44, 0, .03, .05, ((226, 220, 214), .10), .16, ("grain", .5, .008), "plastique blanc casse"),
    "volant_noir": ((36, 36, 38), .50, 0, .04, .06, ((96, 96, 98), .40), .26, ("grain", .5, .010), "volant de compensation"),
    "fil_noir": ((30, 30, 31), .72, 0, .06, .05, ((56, 56, 56), .10), .18, None, "fil des coutures du pommeau"),
    "fil_gris": ((98, 101, 106), .74, 0, .06, .05, ((120, 122, 126), .10), .20, None, "fil de la couture basse de la gaine"),
    "tole_verte": ((112, 122, 92), .55, .1, .06, .08, ((150, 156, 128), .25), .35, None, "appret vert du plancher"),
    "etiquette_blanche": ((222, 222, 218), .46, 0, .02, .04, ((206, 204, 198), .10), .14, None, "etiquette blanche de la sangle"),
}
FINS.update({
    "console_neutre": ((35, 35, 36), .62, 0, .06, .05, ((76, 76, 77), .20), .25, ("grain", .70, .035), "habillage du dessus, grain moyen, gris neutre"),
    "alu_tige": ((190, 190, 191), .50, 0, .04, .05, ((208, 208, 208), .25), .18, ("grain", .30, .004), "tige et gachette de la manette, gris clair satine"),
    "cuir_pommeau": ((36, 35, 35), .50, 0, .05, .06, ((62, 61, 61), .18), .18, ("peau", .95, .044), "cuir fin du pommeau"),
    "fil_noir": ((66, 55, 52), .74, 0, .08, .05, ((82, 72, 68), .10), .18, None, "fil brun fonce des coutures du pommeau"),
    "bouton_gris": ((80, 76, 70), .40, 0, .03, .05, ((106, 102, 96), .12), .14, ("grain", .4, .005), "poussoir GND FEATHER, gris fume"),
    "simili": ((40, 40, 42), .53, 0, .05, .06, ((92, 90, 88), .22), .22, ("skai", 1.25, .055), "simili de la caisse, plis fins couches"),
    "toile": ((46, 45, 45), .88, 0, .10, .04, ((76, 75, 74), .12), .26, ("toile", 1.15, .130), "toile tissee des levres de la manette"),
    "noir_brillant": ((20, 20, 21), .17, 0, .05, .12, ((60, 60, 60), .10), .10, None, "plastique noir brillant du selecteur, traces de doigts"),
    "bras_chromate": ((66, 61, 42), .66, 0, .08, .06, ((86, 80, 58), .15), .35, None, "bras de la manette, sous la toile"),
})
FINS.update({
    "gris_bascule": ((190, 184, 170), .46, 0, .03, .05, ((206, 200, 188), .10), .18, ("grain", .5, .008), "plastique gris clair du basculeur d'ailerons (plus gris que la palette de volets, photos B et E)"),
    "bichromate": ((172, 152, 92), .42, .35, .14, .08, ((196, 182, 136), .20), .35, None, "noix du levier de volets, traitement jaune (photo B)"),
    "fente_noire": ((19, 19, 20), .80, 0, .04, .04, ((26, 26, 27), 0), .08, None, "parois de la fente des volets et noix du levier, noir mat"),
    "porte_verte": ((112, 122, 92), .34, .1, .08, .08, ((150, 156, 128), .25), .30, None, "tole de la grille des volets, sous le dessus, appret vert (photo B)"),
})
for _k, _g in (("console_neutre", "grain+"), ("simili", "skai+"), ("toile", "toile+")): FINS[_k] = (*FINS[_k][:7], (_g, *FINS[_k][7][1:]), FINS[_k][8])                      # « + » : quelques grains de poussiere claire, comme sur la photo B
FINS["simili_avant"] = (*FINS["simili"][:8], "simili de la face avant du pylone : meme matiere que la caisse, texture plus fine")
for _k, _t in (("volant_jante", "moletee"), ("volant_fond", "cachee dans le logement")): FINS[_k] = (*FINS["volant_noir"][:8], "volant de compensation, partie " + _t)
_grain = MA.grain
def mouches(A, force, maille=2.3, part=.13):
    """facteur de couleur : 1 partout, plus clair sur quelques poussieres de 0,07 a 0,17 mm de rayon (environ une tous les 3 cm2)"""
    ma = A.math; v = A.N("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 1000 / maille; A.L(A.tc, v.inputs["Vector"]); c = A.N("ShaderNodeSeparateColor"); A.L(v.outputs["Color"], c.inputs[0]); r = ma("ADD", .07 / maille, ma("MULTIPLY", c.outputs[1], .10 / maille)); m = ma("MULTIPLY", ma("SUBTRACT", 1.0, ma("DIVIDE", v.outputs["Distance"], r), borne=True), 2.5, borne=True)
    return ma("ADD", 1.0, ma("MULTIPLY", ma("MULTIPLY", m, ma("LESS_THAN", c.outputs[0], part)), ma("MULTIPLY", ma("ADD", c.outputs[2], .25), force)))
def grain_(A, genre, p, h):
    """deux grains propres a la zone : skai (plis fins couches, releves sur E) et peau (cuir fin du pommeau, releve sur B)"""
    k = 1000 / p; ma = A.math
    if genre.endswith("+"): x, t = grain_(A, genre[:-1], p, h); q = mouches(A, 3.4 if genre == "toile+" else 6.0); return x, q if t is None else ma("MULTIPLY", t, q)
    if genre == "skai":
        x = A.plage(ma("ABSOLUTE", ma("SUBTRACT", A.bruit(1.0, 3.0, .35, A.etire((k * .38, k, k * .38))), .5)), 0, .06, 0, 1); x = ma("ADD", ma("MULTIPLY", x, .72), ma("MULTIPLY", A.bruit(k * 3.2, 2), .40)); return x, A.plage(x, .1, .9, .90, 1.0)
    if genre == "peau":
        d = A.N("ShaderNodeVectorMath"); d.operation = "ADD"; n = A.N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = k * .6; A.L(A.tc, n.inputs["Vector"]); s = A.N("ShaderNodeVectorMath"); s.operation = "SCALE"; s.inputs[3].default_value = .6 / k; A.L(n.outputs["Color"], s.inputs[0]); A.L(A.tc, d.inputs[0]); A.L(s.outputs[0], d.inputs[1])
        v = A.N("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = k; A.L(d.outputs[0], v.inputs["Vector"]); v.feature = "DISTANCE_TO_EDGE"; x = A.plage(v.outputs["Distance"], 0, .26, 0, 1); pli = A.plage(ma("ABSOLUTE", ma("SUBTRACT", A.bruit(k * .30, 3, .4), .5)), 0, .05, 0, 1)
        x = ma("ADD", ma("ADD", ma("MULTIPLY", ma("POWER", x, .75), .60), ma("MULTIPLY", pli, .22)), ma("MULTIPLY", A.bruit(k * 4, 2), .25)); return x, A.plage(x, 0, .85, .86, 1.0)
    return _grain(A, genre, p, h)
MA.grain = grain_
def finitions():
    for k, v in FINS.items(): MA.ajoute(k, *v)
    import tapis; tapis.installe(MA)
    for k in [*FINS, tapis.NOM]: m = bpy.data.materials.new("essai"); MA.noeuds(m, MA.F[k], "cuisson"); bpy.data.materials.remove(m)          # une faute dans les noeuds se voit tout de suite
DENS = {"CONSOLE_POMPE": .4, "SOL_004": .5, "SOL_003": .6, "SOL_002": .7}
POIDS = {"noir_mat": .15, "simili": .42, "simili_avant": .8, "noir_brillant": .7, "tole_verte": .22, "volant_noir": .5, "volant_fond": .15, "moquette_commune": .56, "porte_verte": .6, "fente_noire": .5, "bichromate": .8}                                          # finesse relative des textures par finition : le noir des fonds et les grands flancs en prennent moins que le dessus et les commandes
def range_poids(**k):
    """range_textures du socle, avec un poids par finition en plus du poids par objet"""
    import inspect, atelier as AT
    s = inspect.getsource(AT.range_textures)
    for a, b in (('d = float(o.get("densite", 1.0));', 'pf = np.array([POIDS.get(m.name if m else "", 1.0) for m in me.materials] or [1.0])[np.minimum(mi, max(len(me.materials), 1) - 1)]; d = float(o.get("densite", 1.0)) * np.bincount(I, C["a3"] * pf, n) / np.maximum(A, 1e-12);'), ("e = (mx - mn) * s[:, None] * d;", "e = (mx - mn) * (s * d)[:, None];"), ("(e[ok].max() / d, o.name)", "(e[ok].max(), o.name)"), ("q = (uv - mn[lc]) * s[lc][:, None] * d / CELL", "q = (uv - mn[lc]) * (s * d)[lc][:, None] / CELL")):
        assert s.count(a) == 1, a; s = s.replace(a, b)
    E = AT.__dict__; E["POIDS"] = POIDS; exec(s.replace("def range_textures", "def _range_poids"), E); return E["_range_poids"](**k)
def base(x): return x.name.split("__")[0]


def pose(N, ou):
    """cree toutes les pieces d'un niveau"""
    suf = "__H" if ou == "HAUT" else ""; L = []
    for k, (p, M, par) in lit(N).items():
        o = objet(p, k + suf, M, ou); L.append(o); soude(o, .002)
        if par: o["attache"] = par
        if ou == "BAS": ponderees(o) if k not in ("CON_008_LUM", "CON_009_VERRE") else None; o["densite"] = DENS.get(k, 1.)
        if k == "CON_008_LUM": o["cellule"] = "GND_FEATHER_ON"
    return L


def haut_vite():
    """meme resultat que pose(1, "HAUT"), mailles ecrites d'un bloc : quelques secondes au lieu de quatre minutes"""
    import geo
    A = np.load(Z + "/brouillon/pieces_1.npz"); L = []
    for k, par, fins in json.loads(bytes(A["__j"]).decode()):
        v = A[k + "|v"] * .001; n = A[k + "|n"].astype(np.int64); f = A[k + "|f"].astype(np.int64); u = A[k + "|u"].astype(np.float32).reshape(-1, 2); m = A[k + "|m"].astype(np.int32)
        for dec in (0., .5):                          # soudure a 2 millieme de mm, en deux passes decalees
            _, un, inv = np.unique(np.floor(v / 2e-6 + dec).astype(np.int64), axis=0, return_index=True, return_inverse=True); v = v[un]; f = inv.ravel()[f]
        fa = np.repeat(np.arange(len(n)), n); st = np.cumsum(n) - n; prec = np.arange(len(f)) - 1; prec[st] = st + n - 1; g = f != f[prec]; f, u, fa = f[g], u[g], fa[g]; n = np.bincount(fa, minlength=len(n)); g = n[fa] > 2; f, u = f[g], u[g]; m = m[n > 2]; n = n[n > 2]
        me = bpy.data.meshes.new(k + "__H"); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.astype(np.float32).ravel()); me.loops.add(len(f)); me.loops.foreach_set("vertex_index", f.astype(np.int32)); me.polygons.add(len(n)); me.polygons.foreach_set("loop_start", (np.cumsum(n) - n).astype(np.int32)); me.polygons.foreach_set("material_index", m); me.uv_layers.new(name="UVMap").data.foreach_set("uv", u.ravel())
        for x in fins: me.materials.append(geo.matiere(x))
        me.polygons.foreach_set("use_smooth", np.ones(len(n), bool)); me.update(calc_edges=True)
        if me.validate(): print("   maille corrigee :", k)
        me.set_sharp_from_angle(angle=math.radians(35.)); o = bpy.data.objects.new(k + "__H", me); coll("HAUT").objects.link(o); o.matrix_world = B4(A[k + "|M"]); L.append(o)
        if par: o["attache"] = par
        if k == "CON_008_LUM": o["cellule"] = "GND_FEATHER_ON"
    assert sum(len(o.data.polygons) for o in L) > 4e5; return L
def haut():
    t = time.time()
    try: L = haut_vite()
    except Exception as e:
        print("haut_vite :", repr(e), "-> methode lente", flush=True); [bpy.data.objects.remove(o) for o in list(coll("HAUT").objects)]; L = pose(1, "HAUT")
    print("forme haute en %.0f s, %d faces" % (time.time() - t, sum(len(o.data.polygons) for o in L)), flush=True); return L


# ------------------------------------------------------------------ vis des joues, dans l'angle avant (photo E)
def vis():
    for sg, n in ((1, "CONSOLE_VIS_01"), (-1, "CONSOLE_VIS_02")):
        M = R.cadre((sg * 4.0063, .97, -109.37), (0, 0, -sg), (0, 1, 0), (sg, 0, 0)); P.vis_fraisee(fin="acier_zingue").pose(n, M)


# ------------------------------------------------------------------ mouvements
def mouvements():
    n = P.note_mouvement; V = VAL; A = V["ANG_V"]; t = math.radians(V["TH_IDLE"]); ob = bpy.data.objects
    def orig(nom): return [float(x) for x in np.asarray(R.blender_vers_h(np.array(ob[nom].matrix_world.translation, float)[None]), float).ravel()]
    def z_de(nom): M = ob[nom].matrix_world; q = np.array([M.translation + M.col[2].to_3d() * .01, M.translation], float); h = np.asarray(R.blender_vers_h(q), float); return (h[0] - h[1]).tolist()
    n("CON_001", "rotation", (1, 0, 0), V["PIV"], {"REV": round(V["TH_IDLE"] - V["TH_REV"], 2), "IDLE": 0.0, "MAX": round(V["TH_IDLE"] - V["TH_MAX"], 2)}); n("CON_001_TOILE", "rotation", (1, 0, 0), V["PIV"], {"REV": round(V["TH_IDLE"] - V["TH_SILLON"], 2), "IDLE": 0.0, "MAX": round(V["TH_IDLE"] - V["TH_MAX"], 2)})
    n("CON_002", "translation", (0, math.cos(t), -math.sin(t)), orig("CON_002"), {"RELACHEE": 0, "LEVEE": 6.0}, True); n("CON_003", "translation", z_de("CON_003"), orig("CON_003"), {"RELACHE": 0, "APPUYE": -1.0}, True); n("CON_004", "translation", z_de("CON_004"), orig("CON_004"), {"RELACHE": 0, "APPUYE": -1.5}, True)
    n("CON_005", "rotation", (-1, 0, 0), V["A_VOLETS"], {k: round(A[k] - A["UP"], 3) for k in ("UP", "TO", "LDG")}); n("CON_005", "translation", (-1, 0, 0), V["A_VOLETS"], {"CRAN": 0, "PASSAGE": round(max(u for u, _ in V["CHEMIN_V"]) - V["U_TIGE"], 2)})
    n("CON_006", "rotation", (1, 0, 0), V["A_VOLANT"], {"REPOS": 0}); n("CON_007", "rotation", V["EV"], V["A_AIL"], {"L": -5.0, "NEUTRE": 0, "R": 5.0}, True); n("CON_008", "translation", V["N_AVANT"], orig("CON_008"), {"RELACHE": 0, "APPUYE": -1.2}, True); n("CON_009", "rotation", (1, 0, 0), V["A_GARDE"], {"FERMEE": 0, "OUVERTE": 95.0})
    ax = [-x for x in V["N_FACE"]]; n("CON_010", "rotation", ax, V["O_FACE"], {"L": 0.0, "R": 114.0, "OFF": 237.0}); n("CON_010", "translation", V["N_FACE"], V["O_FACE"], {"ENFONCE": 0, "TIRE": 6.0})
    piv = [0, -15.6, -120.95 + (V["SOL_H"] - .8) / 25.4]; n("SOL_001", "rotation", (1, 0, 0), piv, {"EN_PLACE": 0, "LEVEE": 12.0}); n("SOL_001", "translation", (0, 6.0, -272.0), piv, {"EN_PLACE": 0, "POSEE": 272.0})
    n("SOL_002", "rotation", (1, 0, 0), V["P_SANGLE"], {"FERME": 0, "TIRE": 35.0}, True)
    n("SOL_003", "translation", (0, 1, 0), V["P_DER"], {"NORMAL": 0, "SECOURS": 22.0}); n("SOL_004", "rotation", (1, 0, 0), V["P_POMPE"], {"COUCHE": 0, "POMPAGE_BAS": 35.0, "POMPAGE_HAUT": 68.0}); P.VOYANTS.append(dict(noeud="CON_008_LUM", couleur="AMBRE", cellule="GND_FEATHER_ON"))
def ecrit_mouvements():
    P.ecrit_mouvements("console"); f = Z + "/sortie/mouvements.json"; L = json.load(open(f, encoding="utf-8")); V = VAL; ang = lambda v: math.degrees(math.atan((V["V_AXE_V"] - v) / -V["N_AXE_V"])) - V["ANG_V"]["UP"]
    for m in L:
        if m["noeud"] == "CON_001_TOILE": m["suit"] = dict(noeud="CON_001", bornes=[m["positions"]["REV"], m["positions"]["MAX"]], note="meme angle que la manette, arrete a la borne : il attend sous la tige quand la manette va plus loin dans l'inversion")
        if m["noeud"] == "CON_005" and m["genre"] == "translation": m["suit"] = dict(noeud="CON_005", genre="rotation", note="ecart de cote (mm) selon l'angle du levier (degres), pour suivre la grille en zigzag sans toucher la tole ; entre deux points : en ligne droite", points=[[round(ang(v), 2), round(u - V["U_TIGE"], 2)] for u, v in V["CHEMIN_V"]])
        if m["noeud"] == "SOL_001": m["note"] = "ordre : lever (0 a 12 degres), glisser (0 a 272 mm), puis rabattre (12 a 0) ; ne se referme que tirette SOL_003 a 0 et levier SOL_004 couche"
    ecrit_json(f, L)


# ------------------------------------------------------------------ positions, pour les images et les controles
def place(pos):
    """{noeud: [(genre, valeur), ...]} d'apres les mouvements notes ; les pieces portees suivent"""
    T = [o for o in bpy.data.objects if o.type == "MESH"]; por = lambda o: o.get("attache")
    for k, L in pos.items():
        W = Matrix.Identity(4)
        for g, x, *ax in L:
            m = next(m for m in P.MOUVEMENTS if m["noeud"] == k and m["genre"] == g and (not ax or abs(np.dot(ax[0], m["axe"])) > .9)); W = controle.deplacement(m, x) @ W
        S_ = {k}
        for _ in range(4): S_ |= {base(o) for o in T if por(o) in S_}
        for o in T:
            if base(o) in S_: o.matrix_world = W @ o.matrix_world
def manette(th): d = VAL["TH_IDLE"] - th; b = VAL["TH_IDLE"] - VAL["TH_SILLON"]; place({"CON_001": [("rotation", d)], "CON_001_TOILE": [("rotation", max(d, b))]})


# ------------------------------------------------------------------ inscriptions
def graver():
    g = GV.Lot("console")
    for e in json.load(open(Z + "/brouillon/etiquettes.json", encoding="utf-8")): getattr(g, e["f"])(np.array(e["pl"]), *e["a"], **e["k"])
    g.cellule("GND_FEATHER_ON", 9.6, 5.4, fond="NOIR", texte="ON", h_texte=3.5, couleur="AMBRE"); g.ecrit(); g.pose()


# ------------------------------------------------------------------ images
def vues(dos, noms, dossier_=None):
    d = dossier_ or Z + "/images"; os.makedirs(d, exist_ok=True); c = lambda f: "%s/%s_%s.png" % (d, dos, f); PL = R.PLANS["console_dessus"]
    V = {"ensemble": lambda f: RE.vise((-.3, -1.7, -119.8), f, d=900, cap=-33, site=27, champ=47), "face": lambda f: RE.vise((0, -5.0, -122), f, d=900, cap=14, site=16, champ=36), "oeil": lambda f: RE.oeil(f, cap=33, site=-52, champ=50), "trois_quarts": lambda f: RE.vise((0, .9, -120.3), f, d=620, cap=-34, site=30, champ=44),
         "dessus": lambda f: RE.vise((0, 2.6, -119.3), f, d=430, cap=0, site=52, champ=34), "pommeau": lambda f: RE.vise((.1, 4.6, -121), f, d=300, cap=-24, site=34, champ=36), "sol": lambda f: RE.vise((0, -14.5, -121), f, d=520, cap=20, site=52, champ=34), "volets": lambda f: RE.vise(PL.p(66, -20), f, d=230, cap=14, site=46, champ=30), "volant": lambda f: RE.vise(PL.p(-80, 0), f, d=300, cap=-20, site=40, champ=32),
         "selecteur": lambda f: RE.vise(VAL["O_FACE"], f, d=300, cap=-8, site=14, champ=34), "avant": lambda f: RE.vise((0, 5.6, -120.3), f, d=330, cap=200, site=16, champ=36), "gauche": lambda f: RE.vise((0, -3.5, -117), f, d=900, cap=-82, site=12, champ=44)}
    def etat(pos, dep, voir=False):                    # image d'une position particuliere, puis retour au repos
        def fait(f):
            W = {o.name: o.matrix_world.copy() for o in bpy.data.objects if o.type == "MESH"}; place(pos); L = [o for o in bpy.data.objects if "_LUM" in o.name]; [setattr(o, "hide_render", not voir) for o in L]; bpy.context.view_layer.update(); dep(f); [setattr(o, "hide_render", True) for o in L]
            for k, w in W.items(): bpy.data.objects[k].matrix_world = w
            bpy.context.view_layer.update()
        return fait
    A = next(m for m in P.MOUVEMENTS if m["noeud"] == "CON_001")["positions"]; B_ = next(m for m in P.MOUVEMENTS if m["noeud"] == "CON_001_TOILE")["positions"]["REV"]
    V["trappe"] = etat({"SOL_001": [("translation", 272.)]}, lambda f: RE.vise((0, -17.5, -121.5), f, d=520, cap=16, site=60, champ=42))
    V["plume"] = etat({"CON_009": [("rotation", 95.)]}, lambda f: RE.vise((1.48, 3.6, -116.2), f, d=230, cap=-14, site=30, champ=28), True)
    V["maxi"] = etat({"CON_001": [("rotation", A["MAX"])], "CON_001_TOILE": [("rotation", A["MAX"])]}, lambda f: RE.vise((0, 2.6, -119.6), f, d=430, cap=-30, site=34, champ=40))
    V["inversion"] = etat({"CON_002": [("translation", 6.)], "CON_001": [("rotation", A["REV"])], "CON_001_TOILE": [("rotation", B_)]}, lambda f: RE.vise((0, 2.2, -121.), f, d=430, cap=-36, site=30, champ=40))
    V["levres"] = lambda f: RE.vise((0, 3.0, -121.9), f, d=230, cap=-20, site=50, champ=26)
    [setattr(o, "hide_render", True) for o in bpy.data.objects if "_LUM" in o.name]                                   # voyant eteint
    for n in noms: V[n](c(n))


PH_POS = dict(B=-11.65, Bpom=-11.65, E=16.45, Epom=16.45, J=15., V=15.75, Z=16.06, D=15.8, G=15.)
def photo(n, f, echelle=1.):
    """image prise de la camera calee d'une vraie photo (cam_photo.py), pour comparer"""
    c = json.load(open(Z + "/brouillon/cams.json"))[n]; S = bpy.context.scene; sg = 1 if c["f"] > 0 else -1; x, y, z = [R.dir_blender(np.array(c[k], float)) for k in "xyz"]; M = Matrix(np.stack([sg * x, -sg * y, -z], 1).tolist()).to_4x4(); M.translation = Vector(R.h_vers_blender(np.array(c["o"], float)).tolist())
    RE.vise((0, 0, -120), "") if False else None; o = bpy.data.objects.get("rendu_camera") or bpy.data.objects.new("rendu_camera", bpy.data.cameras.new("rendu_camera"))
    if o.name not in S.collection.objects: S.collection.objects.link(o)
    S.camera = o; o.matrix_world = M; q = o.data; q.type = "PERSP"; q.sensor_fit = "HORIZONTAL"; q.sensor_width = 36.; q.lens = abs(c["f"]) * 36. / c["W"]; q.shift_x = -(c["cx"] - c["W"] / 2) / c["W"]; q.shift_y = (c["cy"] - c["H"] / 2) / c["W"]; q.clip_start = .005; q.clip_end = 50; w, h = S.render.resolution_x, S.render.resolution_y
    S.render.resolution_x, S.render.resolution_y = int(c["W"] * echelle), int(c["H"] * echelle); d = (Vector(R.h_vers_blender(np.array([0, 1., -120.])).tolist()) - M.translation).length; RE._panneaux(M, d); RE.fait(f); q.shift_x = q.shift_y = 0; S.render.resolution_x, S.render.resolution_y = w, h


def livr():
    """controle de livraison du socle sur la forme basse ouverte"""
    try: import livraison; X = livraison.defauts("console", [o for o in bpy.data.collections["BAS"].objects if o.type == "MESH"]); print("livraison : %d defaut(s)" % len(X), *X, sep="\n   ", flush=True); json.dump(X, open(Z + "/brouillon/livraison.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    except Exception as e: print("livraison :", repr(e), flush=True)


def bas():
    """forme basse complete, au repos"""
    pose(0, "BAS"); vis(); mouvements(); ecrit_mouvements()


if __name__ == "__main__":
    t = time.time(); vide(); finitions(); et, V_ = arg[0] if (arg := sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["volumes"]) else "volumes", arg[1:]
    if et == "volumes": bas(); print("triangles", sum(tris(x) for x in bpy.data.collections["BAS"].objects), "%.0f s" % (time.time() - t), flush=True); manette(16.); MA.habille(); RE.prepare("studio", ech=48); vues("volumes", V_ or ["ensemble"])
    if et == "bas":                                  # forme basse nue pour l'assemblage
        bas(); graver(); sauve(Z + "/sortie/console_bas.blend"); print("triangles", sum(tris(x) for x in bpy.data.collections["BAS"].objects))
    if et == "detail":                               # forme haute et inscriptions
        bas(); graver(); sauve(Z + "/sortie/console_bas.blend"); haut(); print("haut", sum(tris(x) for x in bpy.data.collections["HAUT"].objects), "%.0f s" % (time.time() - t), flush=True); sauve(Z + "/sortie/console_haut.blend"); MA.habille(); RE.prepare("studio", ech=48); RE.montre(haut=True); vues("detail", V_ or ["trois_quarts"])
    if et == "photo":                                # memes points de vue que les vraies photos : N=0 ou 1, lumiere, photos
        N_, lum = int(V_[0]), V_[1]; bas(); graver()
        if N_: haut()
        MA.habille(); RE.prepare(lum, ech=40); RE.montre(haut=bool(N_)); th = VAL["TH_IDLE"]
        for n in V_[2:]:
            for o, W in [(o, o.matrix_world.copy()) for o in bpy.data.objects if o.type == "MESH"] if not hasattr(photo, "W0") else []: photo.__dict__.setdefault("W0", {})[o.name] = W
            for k, W in photo.W0.items(): bpy.data.objects[k].matrix_world = W
            manette(PH_POS[n]); place({"CON_010": [("rotation", 237. if n.startswith("E") else 0.)], **({"CON_005": [("rotation", 0.)]})}); bpy.context.view_layer.update(); photo(n, Z + "/brouillon/rd_%s.png" % n)
    if et == "cuit":                                 # textures : rangement, cuisson, matiere unique, enregistrement, images de la forme basse
        import cuire
        T_ = int(V_[0]) if V_ else 2048; bas(); print("densite", range_poids(marge=8, taille=4096)); graver(); haut(); print("triangles", sum(tris(x) for x in bpy.data.collections["BAS"].objects), sum(tris(x) for x in bpy.data.collections["HAUT"].objects), "%.0f s" % (time.time() - t), flush=True)
        if T_ == 4096: sauve(Z + "/sortie/console_haut.blend")
        W = {o.name: o.matrix_world.copy() for o in bpy.data.objects}; L_ = [{"CON_001", "CON_001_TOILE"}, {"CON_005"}, {"CON_009"}, {"SOL_001"}, {"CON_006"}]                # pieces qui se deplacent : ecartees pendant la cuisson, pour que leur ombre du repos ne reste pas peinte dessous
        for i, S_ in enumerate(L_):
            for _ in range(4): S_ |= {base(o) for o in bpy.data.objects if o.get("attache") in S_}
            for o in bpy.data.objects:
                if o.type == "MESH" and base(o) in S_: o.matrix_world = Matrix.Translation((0, 0, 1.5 + .6 * i)) @ o.matrix_world
        print("ecartees", [sorted(s) for s in L_], flush=True); ctx = bpy.data.objects["CON_006"].copy(); ctx.name = "OMBRE_VOLANT"; bpy.context.scene.collection.objects.link(ctx); ctx.matrix_world = W["CON_006"]      # le volant tourne sans fin : son ombre reste dans son logement, mais aucune ombre n'est peinte sur lui
        bpy.context.view_layer.update(); cuire.zone("console", taille=T_, contexte=[ctx]); bpy.data.objects.remove(ctx)
        for k, w in W.items():
            if k in bpy.data.objects: bpy.data.objects[k].matrix_world = w
        bpy.context.view_layer.update(); finalise("console")
        if T_ == 4096: [bpy.data.objects.remove(o) for o in list(bpy.data.collections["HAUT"].objects)]; bpy.data.orphans_purge(do_recursive=True); sauve(Z + "/sortie/console_bas.blend"); controle.tout("console"); livr()
        MA.texturee("CKP_CONSOLE", dossier("console", "sortie", "texture")); MA.habille(); RE.prepare("studio", ech=48); RE.montre(haut=False); vues("bas", V_[1:] or ["oeil"])      # en 4096 : ce qui livre et une seule image, les autres se font a part (etape images)
    if et == "images":                               # forme basse enregistree, textures en place
        bpy.ops.wm.open_mainfile(filepath=Z + "/sortie/console_bas.blend")
        livr()
        finitions(); mouvements(); MA.texturee("CKP_CONSOLE", dossier("console", "sortie", "texture")); MA.habille(); RE.prepare(V_[0], ech=int(V_[1])); RE.montre(haut=False); vues("bas_" + V_[0], V_[2:])
    if et == "topo":                                 # controle rapide de la forme basse, sans textures
        bas(); X = controle.tout("console", ecrit=False); json.dump(X, open(Z + "/brouillon/controle.json", "w", encoding="utf-8"), default=str, indent=1)
    print("fini en %.0f s" % (time.time() - t), flush=True)
