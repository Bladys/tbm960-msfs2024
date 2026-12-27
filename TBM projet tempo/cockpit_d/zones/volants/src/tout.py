# -*- coding: utf-8 -*-
"""Chaine complete de la zone, dans une seule session de Blender. tout.py -- etape [etape...]
construit (formes, textures rangees, jumelles, textes, mouvements) | charge | haut:vue,vue | bas:vue,vue | controle | cuire:4096 | sortie"""
import sys, os, time, json; S = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/"; sys.path[:0] = [S + "socle", S + "zones/volants/src"]
from atelier import *
import construit as C, pedales, images, matieres as MA, rendu as RE, pieces as P, repere as R
Vd = C.Vd; T0 = time.time(); dit = lambda *a: print("[%4.0f s]" % (time.time() - T0), *a, flush=True); O = lambda: [o for o in coll("BAS").objects if o.type == "MESH"]
def ecrit(coll_, f):
    """n'enregistre que cette collection (les autres zones la lisent par son nom)"""
    t = f + ".neuf"; bpy.data.libraries.write(t, {bpy.data.collections[coll_]}, compress=True, fake_user=False); os.replace(t, f); dit("enregistre", f, os.path.getsize(f) // 1024, "Ko")
def construit():
    vide(); C.volants(); pedales.palonniers(C); L = O(); dit("formes ; basse", sum(tris(o) for o in L), "haute", sum(tris(o) for o in coll("HAUT").objects)); range_textures(L); C.droite(); C.JUMELLES(); print({o.name: tris(o) for o in O()}); import bouge, textes; bouge.mouvements(); g = textes.lot(); g.ecrit(); g.pose(); G_ = [o for o in O() if o.name.endswith(("_GRAV", "_GRAVURES"))]; dit("TOTAL", sum(tris(o) for o in O()) - sum(tris(o) for o in G_), "triangles, et", sum(tris(o) for o in G_), "pour les textes"); sauve(Vd + "travail/volants.blend")
def charge(f="travail/volants.blend"):
    images.charge(f); dit("charge", f, len(O()), "formes basses")
def rend(mode, vues, nom=None, lumiere="studio"):
    MA.habille(); RE.prepare(lumiere); images.fait(mode, vues, nom); dit("images", mode, vues)
REPOS = {}
def pose_(q):
    """met des pieces dans une position (degres ou mm) pour une image : pose:PAL_002=15,PAL_004=15 ; pose:repos remet tout en place"""
    import controle
    for o, M in REPOS.items(): o.matrix_world = M
    REPOS.clear(); bpy.context.view_layer.update()
    if q == ["repos"]: return
    mv = json.load(open(Vd + "sortie/mouvements.json", encoding="utf8")); G = controle.portes(O()); H_ = list(coll("HAUT").objects)
    for e in q:
        n, x = e.split("="); M = controle.deplacement(next(m for m in mv if m["noeud"] == n), float(x))
        for g in G[n]:
            for o in [o for o in O() if o.name == g or o.name.startswith(g + "_GRAV")] + [h for h in H_ if h.name.split("__")[0] == g]: REPOS.setdefault(o, o.matrix_world.copy()); o.matrix_world = M @ o.matrix_world
    bpy.context.view_layer.update()
def exporte_uv():
    """triangles des pedales : pixels et positions (mm, repere de la piece), pour la patine dessinee dans la carte"""
    X = {}
    for n in ("PAL_001", "PAL_002", "PAL_001_FIXE"):
        o = bpy.data.objects[n]; me = o.data; me.calc_loop_triangles(); L = np.zeros(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("loops", L); vi = np.zeros(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi); co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); mi = np.zeros(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("material_index", mi); X[n + "_uv"] = uv.reshape(-1, 2)[L].reshape(-1, 3, 2); X[n + "_xyz"] = co.reshape(-1, 3)[vi[L]].reshape(-1, 3, 3) * 1000; X[n + "_mat"] = np.array([m.name for m in me.materials])[mi]
    np.savez_compressed(Vd + "travail/pedales_uv.npz", **X); dit("export des pixels des pedales", {k: v.shape for k, v in X.items()})
def controle_():
    import controle; X = controle.tout("volants"); dit("controles")
def cuire_(taille):
    import cuire; cuire.zone("volants", taille=taille, objs=[o for o in O() if not o.name.endswith(("_GRAV", "_GRAVURES"))]); dit("cuisson", taille)
def croise():
    """collisions aux butees combinees avec les zones voisines ; vide la session : toujours en dernier"""
    exec(compile(open(Vd + "src/croise.py", encoding="utf8").read(), "croise.py", "exec"), dict(__name__="croise")); dit("croise")
def sortie():
    """HAUT et BAS separes dans sortie/ ; la forme basse prend la matiere unique de la zone"""
    ecrit("HAUT", Vd + "sortie/volants_haut.blend"); finalise("volants"); ecrit("BAS", Vd + "sortie/volants_bas.blend")
def facettes_():
    """sauts de lumiere entre faces voisines, cartes comprises (controle du socle)"""
    import controle; f = dossier("volants", "sortie", "texture") + "/CKP_VOLANTS_NORM.png"; X = controle.facettes([o for o in O() if not o.name.endswith(("_GRAV", "_GRAVURES"))], cartes={"CKP_VOLANTS": controle._pixels(f)}); [print("facettes", k, {a: (b if a != "places" else b[:3]) for a, b in v.items()}) for k, v in sorted(X.items(), key=lambda q: -q[1]["mm"])[:14]]; dit("facettes : %d pieces, %.0f mm d'aretes" % (len(X), sum(v["mm"] for v in X.values())))
    texturee()                    # controle._pixels retire l'image du relief de la memoire : la matiere d'affichage est relue
def texturee(): MA.texturee("CKP_VOLANTS", dossier("volants", "sortie", "texture"))
if __name__ == "__main__":
    for e in sys.argv[sys.argv.index("--") + 1:]:
        n, _, q = e.partition(":"); q = [x for x in q.split(",") if x]
        dict(construit=construit, charge=lambda: charge(*q), haut=lambda: rend("haut", q), bas=lambda: rend("bas", q), decor=images.decor, poste=lambda: rend(q[0], q[1:], "poste_" + q[0], "jour"), controle=controle_, croise=croise, pose=lambda: pose_(q), uv=exporte_uv, image=lambda: rend(q[1], q[2:], q[0]), sbas=lambda: ecrit('BAS', Vd + 'sortie/volants_bas.blend'), cuire=lambda: cuire_(int(q[0])), sortie=sortie, finalise=lambda: finalise("volants"), texturee=texturee, facettes=facettes_)[n]()
    dit("fini")
