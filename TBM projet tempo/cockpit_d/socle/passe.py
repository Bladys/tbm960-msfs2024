# -*- coding: utf-8 -*-
"""passe.py : tout le travail d'assemblage en un seul Blender (une seule place de calcul) : livraison, frontieres, export vers le jeu, vues d'ensemble.

blender -b --factory-startup -t 4 --python passe.py -- [livraison] [controle] [export] [images] [vues=large,oeil] [lumiere=jour] [ech=48] [niveaux=0,1,2,3,4] [zones=a,b] [suffixe=_x] [voir voir=0,1,2,3,4 vues_jeu=large ech_jeu=24] [trous vues_trous=oeil,bas]"""
import json, os, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atelier import *
import assemble as AS, livraison as LI, jeu as J, rendu as RE
P = lambda *a: print(*a, flush=True)


def essaie(nom, f):
    t = time.time(); P("=== " + nom)
    try: r = f()
    except Exception: traceback.print_exc(); r = None
    P("=== %s : %.0f s" % (nom, time.time() - t)); return r


def livraison(Z, defauts):
    for z, O in Z.items(): L = [t for k, t in defauts if k == z] + LI.defauts(z, O); P("== %s : %d defaut(s)" % (z, len(L))); [P("   -", t[:600]) for t in L]; ecrit_json(os.path.join(AS.SORTIE, "livraison_%s.json" % z), L)


def facettes(Z):
    """Facettes visibles (saut de normale de plus de 3 degres sur une surface lisse), carte de normales comprise quand la zone a ses cartes."""
    X = {}
    for z, O in Z.items():
        m = ZONES[z]; f = os.path.join(D, "zones", z, "sortie", "texture", m + "_NORM.png"); c = {m: AS.controle._pixels(f)} if AS.cartes(z, O) else {}; X[z] = r = AS.controle.facettes([o for o in AS.solides(Z, z)], cartes=c); P("  %-15s %s : %d pieces a facettes, %.1f m d'aretes" % (z, "avec sa carte de normales" if c else "SANS carte (normales de la maille)", len(r), sum(v["mm"] for v in r.values()) / 1000))
        for k, v in list(r.items())[:14]: P("    %-26s %6d mm (%3.0f %% des aretes douces), pire %4.1f deg, %4d aretes ; %s" % (k, v["mm"], 100 * v["part"], v["pire"], v["aretes"], v["places"][:3]))
    ecrit_json(os.path.join(AS.SORTIE, "facettes.json"), X)


def croise(Z):
    """Pieces mobiles d'une zone contre les pieces des autres zones, dans toutes leurs positions (chaque mouvement seul, le reste au repos)."""
    O = AS.solides(Z); zo = {o.name: o["zone"] for o in O}; r = AS.controle.collisions(O, J.mouvements(Z), pas=3); X = {k: v for k, v in r["en_mouvement"].items() if isinstance(v, dict) and len({zo.get(n) for n in k.split(" / ")}) > 1}; ecrit_json(os.path.join(AS.SORTIE, "mouvements_croises.json"), X); P("  pieces mobiles qui touchent une autre zone : %d paires" % len(X))
    for k, v in sorted(X.items()): P("  touche %-48s %s" % (k, v))


def redresse(Z):
    """Essai de atelier.redresse sur des copies : part des coins trop inclines avant et apres."""
    vus = set()
    for O in Z.values():
        for o in O:
            if o.data.name in vus or not len(o.data.polygons): continue
            vus.add(o.data.name); a = float((ecarts_normales(o.data)[0] < .2).mean())
            if a > .005: q = o.copy(); q.data = o.data.copy(); k = ponderees_essai(q); b = float((ecarts_normales(q.data)[0] < .2).mean()); m = q.data; bpy.data.objects.remove(q); bpy.data.meshes.remove(m); P("  %-24s %5.1f %% -> %5.1f %% (%d coins)" % (o.name, 100 * a, 100 * b, k))


def ponderees_essai(q):
    import atelier; return atelier.redresse(q)


def controle(Z, defauts):
    X, C = AS.frontieres(Z); H, dos = AS.trous(Z); VI = AS.visibilite(Z); T = {z: sum(tris(o) for o in O) for z, O in Z.items()}; ecrit_json(os.path.join(AS.SORTIE, "frontieres.json"), dict(heure=time.strftime("%H:%M"), defauts=defauts, recouvrements=X, confondues=C, trous=H, faces_vues_de_dos=dos, caches=VI, triangles=T)); P("triangles :", T, "total", sum(T.values())); P("recouvrements entre zones : %d paires ; faces confondues : %d paires ; rayons perdus : %s ; vues de dos : %d noeuds" % (len(X), len(C), {h["oeil"]: "%.2f %%" % h["part"] for h in H}, len(dos)))
    for x in X[:60]: P("  croise %-14s %-14s %-26s %-26s %5d de %s a %s" % (*x["zones"], *x["noeuds"], x["croisements"], x["de"], x["a"]))
    for k, v in list(C.items())[:20]: P("  confondues", k, v)
    for d in dos[:40]: P("  dos %-22s %-14s %4d rayons, %3.0f %% de ce qu'on en voit, vers %s" % (d["noeud"], d["zone"], d["rayons"], 100 * d["part"], d["centre"]))
    P("  commandes, voyants ou ecrans caches par une autre zone : %d" % len(VI))
    for v in json.load(open(os.path.join(AS.SORTIE, "caches_blender.json"), encoding="utf-8")): P("  pilote %-24s %-14s vu a %3.0f %% : %s ; %s" % (v["noeud"], v["zone"], 100 * v["visible"], v["avis"], ", ".join("%s %.0f %%" % (x[0], 100 * x[2]) for x in v["cache_par"])))
    for v in VI if "tout" in sys.argv else (): P("  cache %-24s %-14s vu a %3.0f %% de l'oeil %-8s cache par %s (%s, %.0f %%)" % (v["noeud"], v["zone"], 100 * v["visible"], v["oeil"], v["cache_par"], v["zone_qui_cache"], 100 * v["part_cachee"]))
    for h in H: P("  trous vus de", h["oeil"], [(q["cap"], q["site"], q["rayons"]) for q in h["directions"][:24]])


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; opt = dict(x.split("=", 1) for x in a if "=" in x); t0 = time.time(); os.makedirs(AS.SORTIE, exist_ok=True); vide(); Z, defauts = AS.reunit(opt["zones"].split(",") if "zones" in opt else None); AS.textes(Z); P("reunis en %.0f s : %d noeuds" % (time.time() - t0, sum(map(len, Z.values()))))
    for d in defauts: P("DEFAUT", d)
    if "livraison" in a: essaie("livraison", lambda: livraison(Z, defauts))
    if "redresse" in a: essaie("essai de redresse", lambda: redresse(Z))
    if "controle" in a: essaie("frontieres", lambda: controle(Z, defauts))
    if "facettes" in a or "controle" in a: essaie("facettes", lambda: facettes(Z))
    if "croise" in a or "controle" in a: essaie("mouvements contre les autres zones", lambda: croise(Z))
    if "jeu" in opt: J.JEU = os.path.abspath(os.path.join(ICI, opt["jeu"]))      # export d'essai ailleurs que dans socle/jeu
    for x in filter(None, opt.get("grains_essai", "").split(";")): z, g, n = x.split(":"); import grains as GR; essaie("grains d'essai " + z, lambda: GR.pose(z, {g: n.split(",")}, Z[z]))      # sieges:CUIR:cuir,cuir_jupe
    if "export" in a: essaie("export", lambda: J.tout(Z, tuple(int(q) for q in opt.get("niveaux", "0,1,2,3,4").split(","))))
    if "images" in a:
        "bas" in a or essaie("formes hautes", lambda: AS.hautes(Z)); essaie("matieres", lambda: AS.habille(Z)); AS.montre_lum(tuple(opt.get("allume", "").split(","))); RE.prepare(opt.get("lumiere", "jour"), int(opt.get("ech", 48)))
        for v in opt.get("vues", "large").split(","): essaie("vue " + v, lambda: AS.VUES[v](os.path.join(AS.IM, "ensemble_%s%s.png" % (v, opt.get("suffixe", "")))))
    if "trous" in a:                                       # memes vues, fond magenta : tout magenta hors des vitres est un trou
        if "images" not in a: AS.finitions(Z); AS.MA.habille(); AS.montre_lum()      # sans les cartes 4K : on ne cherche que les trous
        for o in bpy.data.objects:
            if o.name in {x.name for O in Z.values() for x in O} and "_LUM" not in o.name: o.hide_render = False
            elif "__" in o.name: o.hide_render = True
        RE.prepare("studio", 12); RE.fond((1, 0, 1))
        for v in opt.get("vues_trous", "oeil,bas,gauche,droite,copilote,haut").split(","): essaie("trous " + v, lambda: AS.VUES[v](os.path.join(AS.IM, "trous_%s.png" % v)))
    if "ensemble" in a:                                     # en dernier : les matieres sont remplacees par des couleurs simples
        import ensemble as EN; essaie("lumiere d'ensemble", lambda: EN.cuit(Z, opt["cuire"].split(",") if "cuire" in opt else list(Z), int(opt.get("taille", 1024)), int(opt.get("ech_ens", 32))))
        for z, O in Z.items():                              # les cartes deja exportees recoivent aussitot l'ombre de l'ensemble
            n = ZONES[z] + "_COMP.png"; s, c = os.path.join(D, "zones", z, "sortie", "texture", n), os.path.join(J.JEU, "texture", n)
            if "export" in a and os.path.exists(s) and os.path.exists(c): essaie("occlusion exportee " + z, lambda: EN.pose(z, O, s, c))
    if "voir" in a:                                         # les glTF ecrits, relus comme le jeu les lira
        import voir_jeu as VJ

        def voit(q): vide(); VJ.charge(q); RE.prepare(opt.get("lumiere", "jour"), int(opt.get("ech_jeu", 24))); [AS.VUES[v](os.path.join(AS.IM, "jeu_lod%d_%s.png" % (q, v))) for v in opt.get("vues_jeu", "large").split(",")]
        for q in opt.get("voir", "0,1,2,3,4").split(","): essaie("glTF niveau " + q, lambda: voit(int(q)))
    P("passe terminee en %.0f s" % (time.time() - t0))
