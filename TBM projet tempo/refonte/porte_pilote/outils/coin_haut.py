# -*- coding: utf-8 -*-
"""Porte pilote avec le poste detaille autour (cockpit_d, formes BAS, lues sans y ecrire) : vues du joueur, dore visible, croisements.
bl coin.py <fini.blend> <prefixe> vues=coin,large,zebre,seuil_joint,ouverte [passes=48] [rayons=1] [croise=1] [coque=1]"""
import sys, os, math, json, glob
import numpy as np
A0 = list(sys.argv); arg = A0[A0.index("--") + 1:]; ICI = os.path.dirname(os.path.abspath(__file__)); RG = os.path.normpath(os.path.join(ICI, "..", "..", "outils", "regarde.py")); T_ = "H:/TBM 980/TBM 960/TBM projet tempo/"; D_ = T_ + "cockpit_d/"
src = open(RG, encoding="utf-8").read(); src = src[:src.index('if "etat" in O: pose_etat')]; __file__ = RG; exec(compile(src, RG, "exec"))
import mouvement_fus as MV
from mathutils.bvhtree import BVHTree
PRE = arg[1]; CACHE = ("CABINE_", "VITRE_PB_CADRE_INT", "VITRE_PB_MONTANT_INT", "VITRE_DROITE_CADRE_INT", "VITRE_DROITE_AERATEUR")
for o in SC.objects:
    if o.type == "MESH" and base(o.name).startswith(CACHE): o.hide_render = True
nouv = []
if O.get("coque", "1") == "1":
    for z in ("coque", "planche_cotes", "planche_centre", "console", "volants", "plafond", "sieges"):
        f = D_ + "zones/%s/sortie/%s_bas.blend" % (z, z)
        if not os.path.exists(f): print("absent", f); continue
        av = set(bpy.data.objects)
        with bpy.data.libraries.load(f, link=False) as (s, d): d.collections = ["BAS"] if "BAS" in s.collections else []
        for o in [o for o in bpy.data.objects if o not in av]:
            if o.name not in SC.collection.all_objects: SC.collection.objects.link(o)
            o["zone"] = z; nouv.append(o); o.hide_render = False
    for i in bpy.data.images:
        if i.source == "FILE" and not os.path.exists(bpy.path.abspath(i.filepath)):
            n = os.path.basename(i.filepath.replace("\\", "/")); g = glob.glob(D_ + "zones/*/sortie/texture/" + n) + glob.glob(D_ + "socle/atlas/" + n) + glob.glob(D_ + "g3000/captures/" + n)
            if g: i.filepath = g[0]; i.reload()
            else: print("image absente", i.name)
    for m in bpy.data.materials:                                                    # vitres et matieres sans noeud du poste : gris simple
        if m.name.startswith("CKP_VERRE"):
            m.use_nodes = True; m.node_tree.nodes.clear(); t = m.node_tree.nodes.new("ShaderNodeBsdfTransparent"); s_ = m.node_tree.nodes.new("ShaderNodeOutputMaterial"); m.node_tree.links.new(t.outputs[0], s_.inputs[0])
print("poste : %d objets" % len(nouv), sorted({o["zone"] for o in nouv}))
bpy.context.view_layer.update()
K_ = json.load(open(D_ + "zones/coque/travail/cale_coin.json")); hb = lambda v: Vector((v[0], -v[2], v[1]))
def camera(oe, x, y, zc, champ, W, H): cam.data.shift_x = cam.data.shift_y = 0; cam.data.sensor_fit = "HORIZONTAL"; cam.data.angle = math.radians(champ); M = Matrix((x, y, zc)).transposed().to_4x4(); M.translation = hb(oe) * IN; cam.matrix_world = M; SC.render.resolution_x, SC.render.resolution_y = W, H
def vise(oe, ci, champ, W, H): a = (hb(ci) - hb(oe)).normalized(); r = a.cross(Vector((0, 0, 1))).normalized(); camera(oe, r, r.cross(a), -a, champ, W, H)
def coin(): R = K_["R"]; camera(K_["oeil"], hb(R[0]), hb(R[1]), -hb(R[2]), 2 * math.degrees(math.atan(720 / K_["f"])), 1440, 810)
OEIL = (11.4, 25.2, -135)
V = dict(haut=(lambda: vise((9.5, 21.0, -133.0), (17.5, 29.5, -131.0), 74, 1500, 1000), 'pilote:0'), haut2=(lambda: vise((8.0, 18.0, -128.0), (18.5, 26.5, -131.5), 50, 1500, 1000), 'pilote:0'), haut3=(lambda: vise((9.5, 21.0, -133.0), (15.0, 27.0, -148.0), 70, 1500, 1000), 'pilote:0'), coin=(coin, "pilote:0"), large=(lambda: vise(OEIL, (20.5, 17.0, -128.0), 82, 1500, 1000), "pilote:0"), ar=(lambda: vise(OEIL, (21.5, 11.0, -147.0), 60, 1200, 900), "pilote:0"), bas=(lambda: vise(OEIL, (23.5, 4.0, -127.0), 66, 1500, 1000), "pilote:0"),
         zebre=(coin, "pilote:0"), gros=(lambda: vise(OEIL, (19.8, 21.0, -123.5), 34, 1300, 1000), "pilote:0"), prise=(lambda: vise((12.76, 21.94, -142.34), (20.0, 20.5, -127.5), 26, 1300, 1000), "pilote:0"), ouverte=(lambda: vise(OEIL, (24.0, 17.0, -118.0), 70, 1500, 1000), "pilote:1"), tourne=(coin, "pilote:.28"))
for x in ((4, 29, -139, 10), (0, 31, -185, 10)):
    l = bpy.data.lights.new("APP", "AREA"); l.energy = x[3]; l.size = 16 * IN; l.color = (1, .96, .90); q = bpy.data.objects.new("APP", l); q.location = hb(x[:3]) * IN; SC.collection.objects.link(q)
SC.view_settings.exposure = float(O.get("expo", 1.0))
def zebre():
    m = bpy.data.materials.new("ZEBRE"); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); g = n.nodes.new("ShaderNodeNewGeometry"); r = n.nodes.new("ShaderNodeVectorMath"); r.operation = "REFLECT"; i = n.nodes.new("ShaderNodeVectorMath"); i.operation = "SCALE"; i.inputs[3].default_value = -1; n.links.new(g.outputs["Incoming"], i.inputs[0]); n.links.new(i.outputs[0], r.inputs[0]); n.links.new(g.outputs["Normal"], r.inputs[1])
    s = n.nodes.new("ShaderNodeSeparateXYZ"); n.links.new(r.outputs[0], s.inputs[0]); a = n.nodes.new("ShaderNodeMath"); a.operation = "MULTIPLY"; a.inputs[1].default_value = 34; n.links.new(s.outputs[2], a.inputs[0]); b = n.nodes.new("ShaderNodeMath"); b.operation = "SINE"; n.links.new(a.outputs[0], b.inputs[0]); c = n.nodes.new("ShaderNodeMath"); c.operation = "GREATER_THAN"; c.inputs[1].default_value = 0; n.links.new(b.outputs[0], c.inputs[0]); e = n.nodes.new("ShaderNodeEmission"); n.links.new(c.outputs[0], e.inputs[0]); o = n.nodes.new("ShaderNodeOutputMaterial"); n.links.new(e.outputs[0], o.inputs[0]); return m
fait = None
for n in [x for x in O.get("vues", "").split(",") if x]:
    f, e = V[n]
    if e != fait: pose_etat(lit(e)); fait = e
    f(); bpy.context.view_layer.material_override = zebre() if n == "zebre" else None; SC.render.filepath = PRE + n + ".png"; bpy.ops.render.render(write_still=True); print("image", SC.render.filepath, flush=True)
bpy.context.view_layer.material_override = None
def maille(o): M = o.matrix_world; o.data.calc_loop_triangles(); return np.array([(M @ v.co)[:] for v in o.data.vertices]) / IN, np.array([t.vertices[:] for t in o.data.loop_triangles])
TR = [o for o in SC.objects if o.type == "MESH" and not o.hide_render]
trouve = lambda *n: [o for o in TR if base(o.name) in n]
import dessins_fus_porte_pilote as DE
REPH = lambda p: (p[0], p[2], -p[1])


def dans(A_, p):
    """point p (Blender ou H) sur l'arc de l'etiquette A_ : ses axes sont retrouves par la distance a son centre"""
    q = REPH(p); r_, t_ = math.hypot(q[1] - A_["c"][1], q[2] - A_["c"][0]), math.degrees(math.atan2(q[1] - A_["c"][1], q[2] - A_["c"][0])); return A_["r"][0] <= r_ <= A_["r"][1] and A_["t"][0] <= t_ <= A_["t"][1]


if "rayons" in O:                                                                # part du dore des gaches vue de l'oeil, porte fermee ; jour vu entre porte et montant
    pose_etat(lit("pilote:0"))
    for o in SC.objects:
        if o.type == "MESH": o.hide_viewport = o.hide_render
    for o in SC.objects:
        if o.type == "MESH" and base(o.name).startswith(("VITRE_PILOTE", "PP_VOYANTS_VERRE")) and "CADRE" not in o.name: o.hide_viewport = True
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for nom, oe in (("photo", (12.76, 21.94, -142.34)), ("siege", OEIL), ("haut", (11.4, 27, -138)), ("bas", (11.4, 23, -132)), ("pres", (13, 22, -130))):
        E = hb(oe) * IN; r = []; lieux = []
        for o in trouve("PP_GACHES"):
            vu = n_ = 0
            P, F_ = maille(o)
            for t in F_:
                for w in ((.33, .33, .34), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8)):
                    p = Vector((P[t] * np.array(w)[:, None]).sum(0).tolist()) * IN; d = p - E; L_ = d.length; ok, *_x = SC.ray_cast(dg, E, d.normalized(), distance=L_ - .0003); n_ += 1; vu += not ok; (lieux.append((P[t] * np.array(w)[:, None]).sum(0)) if not ok else None)
            r.append("gaches vues %d / %d points %s" % (vu, n_, "" if not lieux else "entre %s et %s, milieu %s" % tuple(np.round(q, 2).tolist() for q in (np.min(lieux, 0), np.max(lieux, 0), np.median(lieux, 0)))))
        for et in [o for o in TR if o.name.startswith(("ETIQUETTE_PP_PULL", "ETIQUETTE_PP_HOLD", "ETIQUETTE_PP_LIMITES"))]:
            P, F_ = maille(et); c_ = {}; n_ = 0; rg = np.random.default_rng(1); a_ = np.linalg.norm(np.cross(P[F_[:, 1]] - P[F_[:, 0]], P[F_[:, 2]] - P[F_[:, 0]]), axis=1)
            for t in F_[rg.choice(len(F_), 1500, p=a_ / a_.sum())]:
                u, v = rg.random() ** .5, rg.random(); p = P[t[0]] * (1 - u) + P[t[1]] * u * (1 - v) + P[t[2]] * u * v; A_ = DE.ARC_PULL if 'PULL' in et.name else DE.ARC_HOLD if 'HOLD' in et.name else None
                if A_ is not None and not dans(A_, p): continue          # le decalque est un rectangle transparent : seul l'arc compte
                p = Vector(p.tolist()) * IN; d = p - E; ok, _p, _n1, _i, ob, _m = SC.ray_cast(dg, E, d.normalized(), distance=d.length - .0004); n_ += 1
                if ok and ob != et: c_[ob.name] = c_.get(ob.name, 0) + 1
            n_ = max(n_, 1); r.append("%s cachee %.0f %% %s" % (et.name[13:], 100 * sum(c_.values()) / n_, {k: round(100 * v / n_) for k, v in c_.items()}))
        print("OEIL", nom, " | ".join(r), flush=True)
if "croise" in O:                                                                # levre x gaches x cadre x coque, a chaque ouverture
    es = np.linspace(0, 1, 401); an = [math.degrees(math.acos(min(1, max(-1, (np.trace(np.array(MV.etat(pilote=e)["PORTE_PILOTE"])[:3, :3]) - 1) / 2)))) for e in es]
    for an_ in (0, 1, 2, 5, 10, 60, 119):
        e = float(es[np.searchsorted(an, an_ - .01)]) if an_ else 0.0; e = min(e, 1.0); pose_etat(lit("pilote:%.4f" % e)); G = {}
        for o in TR:
            b = base(o.name)
            if b in ("PP_GARNITURE_HAUT", "PP_VOYANTS", "PP_PENE_HAUT", "PP_PENE_AV", "PP_REPERES", "PP_FERRURES_PORTE"): G.setdefault("porte", []).append(o)
            elif b in ("PP_GACHES", "PP_HABILLAGE_CLAIR", "PP_CADRE", "PP_CADRE_JOINT") or o.get("zone") == "coque": G.setdefault("fixe", []).append(o)
        S_ = []; T1 = [(o.name, *maille(o)) for o in G["porte"]]; T2 = [(o.name, *maille(o)) for o in G.get("fixe", [])]; B1 = [(n, P, BVHTree.FromPolygons(P.tolist(), F_.tolist()), F_) for n, P, F_ in T1]; B2 = [(n, P, BVHTree.FromPolygons(P.tolist(), F_.tolist()), F_) for n, P, F_ in T2 if len(F_)]
        for n1, P1, b1, F1 in B1:
            for n2, P2, b2, F2 in B2:
                x = b1.overlap(b2)
                if x: c = np.array([P1[F1[i]].mean(0) for i, _ in x]); S_.append("%s x %s : %d vers %s" % (n1, n2, len(x), np.round(np.median(c, 0), 1)))
        print("CROISE %3d deg (pilote %.3f)" % (an_, e), " | ".join(S_) or "aucun", flush=True)
