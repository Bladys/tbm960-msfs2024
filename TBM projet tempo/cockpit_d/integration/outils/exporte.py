# -*- coding: utf-8 -*-
"""exporte.py : appelle l'export du socle (socle/jeu.py) sans rien ecrire chez lui. Sortie dans integration/travail/jeu.

DUREE=1800 bash cockpit_d/outils/tour.sh blender -b --factory-startup -t 4 --python integration/outils/exporte.py -- [zones=a,b] [niveaux=0,1,2,3,4] [sortie=nom]
Une zone qui n'a pas encore ses trois cartes 4K recoit une petite palette : chaque face y prend la couleur, la rugosite et le metal de sa finition (atelier.finalise les a notes dans la maille). Les couleurs sont donc les bonnes, sans grain ni usure.
Le fichier travail/<sortie>/provisoire.json dit quelles zones sont dans ce cas."""
import json, os, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)); MOI = os.path.dirname(ICI); D = os.path.dirname(MOI); sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(D, "socle"))
import numpy as np, bpy
import jeu, assemble as AS, matieres as MA, atelier as AT
CASES = 16; COTE = 256                                       # palette : 16 x 16 cases de 16 pixels


def image(chemin, a, srgb):
    """Ecrit un PNG 8 bits RVB sans alpha ; a : tableau (h, l, 3) de 0 a 255, premiere ligne en haut."""
    import struct, zlib
    h, l = a.shape[:2]; brut = b"".join(b"\0" + a[i].astype(np.uint8).tobytes() for i in range(h)); m = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    x = b"\x89PNG\r\n\x1a\n" + m(b"IHDR", struct.pack(">IIBBBBB", l, h, 8, 2, 0, 0, 0)) + (m(b"sRGB", b"\0") if srgb else b"") + m(b"IDAT", zlib.compress(brut, 9)) + m(b"IEND", b""); os.makedirs(os.path.dirname(chemin), exist_ok=True); open(chemin + ".neuf", "wb").write(x); os.replace(chemin + ".neuf", chemin)


def palette(z, O, dossier):
    """Pose les coordonnees de texture de la zone z sur une palette et ecrit ses trois cartes provisoires."""
    nom = AT.ZONES[z]; cases = {}; vus = set(); gris = ("?", ((120, 122, 126), .6, 0)); m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)

    def case(v, p):
        if v not in cases:
            if len(cases) >= CASES * CASES: return 0
            cases[v] = (len(cases), p or gris[1])
        return cases[v][0]
    for o in O:
        me = o.data
        if me.name in vus or o.name.endswith(("_GRAV", "_GRAVURES")): continue
        vus.add(me.name); n = len(me.polygons)
        if not n: continue
        mats = [x.name if x else "" for x in me.materials] or [""]; mi = np.zeros(n, np.int32); me.polygons.foreach_get("material_index", mi); mi = np.minimum(mi, len(mats) - 1); commun = np.array([v in AT.COMMUNES for v in mats])[mi]; c = np.full(n, -1)
        if "finitions" in me and "fin" in me.attributes:
            L = json.loads(me["finitions"]); q = np.zeros(n, np.int32); me.attributes["fin"].data.foreach_get("value", q)
            for i, (v, p) in enumerate(L):
                f = (q == i) & ~commun
                if f.any(): c[f] = case(v or "?", p or MA.F.get(v))
        else:
            for i, v in enumerate(mats):
                f = (mi == i) & ~commun
                if f.any(): c[f] = case(v or "?", MA.F.get(v))
        if not me.uv_layers: me.uv_layers.new(name="UVMap")
        vi, lt, uv, co = np.zeros(len(me.loops), np.int32), np.zeros(n, np.int32), np.zeros(len(me.loops) * 2, np.float32), np.zeros(len(me.vertices) * 3, np.float32); me.loops.foreach_get("vertex_index", vi); me.polygons.foreach_get("loop_total", lt); me.uv_layers[0].data.foreach_get("uv", uv); me.vertices.foreach_get("co", co); uv = uv.reshape(-1, 2); co = co.reshape(-1, 3); K = np.repeat(c, lt)
        e = max(float(np.ptp(co, axis=0).max()), 1e-6); w = (co - co.min(0)) / e; d = np.stack([w @ np.array([.61, .27, .12]), w @ np.array([-.19, .55, .41])], 1); d = d - d.mean(0); d = d / max(np.abs(d).max(), 1e-9) * .3 / CASES                 # la place dans la case depend du seul sommet : les sommets restent partages
        g = K >= 0; uv[g] = np.stack([(K[g] % CASES + .5) / CASES, 1 - (K[g] // CASES + .5) / CASES], 1) + d[vi[g]]; me.uv_layers[0].data.foreach_set("uv", uv.astype(np.float32).ravel())
        neufs = [nom] + [v for v in mats if v in AT.COMMUNES]; num = np.array([neufs.index(v) if v in AT.COMMUNES else 0 for v in mats])[mi]; me.materials.clear()
        for v in neufs: me.materials.append(m if v == nom else bpy.data.materials.get(v) or bpy.data.materials.new(v))
        me.polygons.foreach_set("material_index", num.astype(np.int32)); me.update()
    A, C, N = np.full((COTE, COTE, 3), 120.0), np.full((COTE, COTE, 3), 255.0), np.full((COTE, COTE, 3), 128.0); C[..., 1], C[..., 2] = 150, 0; N[..., 2] = 255; p = COTE // CASES
    for v, (i, f) in cases.items(): s = np.s_[i // CASES * p:(i // CASES + 1) * p, i % CASES * p:(i % CASES + 1) * p]; A[s] = f[0]; C[s] = (255, 255 * float(f[1]), 255 * float(f[2]))
    for s, a in (("ALBD", A), ("COMP", C), ("NORM", N)): image(os.path.join(dossier, "%s_%s.png" % (nom, s)), np.clip(np.round(a), 0, 255), s == "ALBD")
    return sorted(cases)


def sans_arriere(O):
    """La coque livre un volume provisoire qui bouche la vue vers l'arriere (derriere a = -152,4). La vraie cabine arriere est dans le fuselage : ce volume part, sinon il cacherait les premiers hublots."""
    import bmesh; k = 0; vues = set()
    for o in O:
        me = o.data
        if me.name in vues or "finitions" not in me or "fin" not in me.attributes: continue
        vues.add(me.name); L = [str(v or "") for v, _ in json.loads(me["finitions"])]; b = bmesh.new(); b.from_mesh(me); c = b.faces.layers.int["fin"]; M = o.matrix_world.copy(); a = lambda f: max(-(M @ v.co).y / .0254 for v in f.verts)
        F = [f for f in b.faces if 0 <= f[c] < len(L) and (L[f[c]] == "coque_provisoire" or (a(f) <= -152.35 and L[f[c]].startswith("moquette")))]
        if F: k += len(F); bmesh.ops.delete(b, geom=F, context="FACES"); b.to_mesh(me); me.update()
        b.free()
    return k


def finie(z, O):
    """Vrai si la zone a ses trois cartes ET si la forme basse livree porte deja sa matiere definitive : des cartes cuites pour une version plus recente que le fichier ne vont pas dessus."""
    N = {jeu.GR.base(m.name.split(".")[0]) for o in O for m in o.data.materials if m}; autres = N - {AT.ZONES[z], *AT.COMMUNES}      # une matiere a grain (CKP_COQUE__CUIR) compte comme celle de sa zone
    if autres: print("  %s : matieres non definitives : %s" % (z, sorted(autres)[:12]))
    return AS.cartes(z) and not autres


PLAQUE = "TBM960_IMMAT_POSTE"                                # plaque de la planche : le jeu y ecrit l'immatriculation du joueur (panel.cfg, VPainting03) ; aucune image livree


def plaque():
    """Le socle ne connait pas cette matiere : elle est ajoutee en memoire aux matieres communes et aux vitres d'ecran (noeud garde a part, ni simplifie ni mis a la palette). Memes reglages que Registration_Number du fuselage."""
    for m in (AT, AS, jeu):
        m.COMMUNES = tuple(m.COMMUNES) + (PLAQUE,)
        if hasattr(m, "ECRANS"): m.ECRANS = tuple(m.ECRANS) + (PLAQUE,)
    M0 = jeu.matiere
    def matiere(nom):
        if nom != PLAQUE: return M0(nom)
        return {"alphaMode": "BLEND", "doubleSided": False, "emissiveFactor": [0, 0, 0], "extras": {}, "name": nom, "extensions": {"ASOBO_material_geometry_decal": {"mode": "default", "normalBlendFactor": 0, "emissiveBlendFactor": 0, "occlusionBlendFactor": 0, "decalChan0": True, "decalChan1": False, "decalChan2": True}, "ASOBO_material_shadow_options": {"noCastShadow": True}}, "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0, "roughnessFactor": .5}}
    jeu.matiere = matiere


if __name__ == "__main__":
    plaque()
    t0 = time.time(); a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; opt = dict(x.split("=", 1) for x in a if "=" in x); sortie = os.path.join(MOI, "travail", opt.get("sortie", "jeu")); jeu.JEU = sortie; AS.ATLAS = os.path.join(MOI, "travail", "atlas"); os.makedirs(AS.ATLAS, exist_ok=True); tex = os.path.join(sortie, "texture"); os.makedirs(tex, exist_ok=True)
    AT.vide(); zones = opt["zones"].split(",") if opt.get("zones") else [z for z in AT.ZONES if AS.fichier(z)]; Z, defauts = AS.reunit(zones); AS.textes(Z); prov = {}
    for o in Z.get("planche_centre", []):                      # photo de l'utilisateur du 26/12 : la derniere lettre s'effacait, film a 0,08 mm de la plaque seulement ; on le releve a 0,5 mm, vers le pilote (Blender : x, -z, y)
        if o.name == "CEN_006_IMMAT": m = o.matrix_world.copy(); m.translation += type(m.translation)((0., .994 * .00042, .107 * .00042)); o.matrix_world = m; print("  plaque d'immatriculation relevee de 0,42 mm")
    if "coque" in Z: print("  coque : %d faces du volume arriere provisoire retirees" % sans_arriere(Z["coque"]))
    for z, O in Z.items():
        if not finie(z, O):
            if AS.cartes(z): print("  %s : cartes presentes, mais la forme basse livree n'a pas encore sa matiere definitive" % z)
            prov[z] = palette(z, O, tex); print("  %s : palette provisoire de %d finitions" % (z, len(prov[z])), flush=True)
    for d in defauts: print("DEFAUT", d)
    C0, prets = jeu.cartes, set(Z) - set(prov)
    def cartes(X):                                             # le socle recopie les cartes des zones finies ; il ne doit pas ecraser nos palettes
        garde = {f: open(os.path.join(tex, f), "rb").read() for z in prov for s in ("ALBD", "COMP", "NORM") for f in ["%s_%s.png" % (AT.ZONES[z], s)]}; m = C0(X)
        for f, b in garde.items():
            if open(os.path.join(tex, f), "rb").read() != b: open(os.path.join(tex, f + ".neuf"), "wb").write(b); os.replace(os.path.join(tex, f + ".neuf"), os.path.join(tex, f))
        return m
    M0 = jeu.mouvements
    def mouvements(X):                                         # depot de la coque du 25/12 9 h 31 : signe des pare-soleil faux (+62 les fait monter dans le plafond, verifie sur la forme) ; sans effet sur le depot suivant
        M = M0(X)
        for m in M:
            if m["noeud"].startswith("SUP_032") and m["positions"].get("BAISSE", 0) > 0: m["positions"]["BAISSE"] *= -1; print("  %s : signe corrige, BAISSE = %g" % (m["noeud"], m["positions"]["BAISSE"]))
        return M
    jeu.mouvements = mouvements; jeu.cartes = cartes; r, manque = jeu.tout(Z, tuple(int(q) for q in opt.get("niveaux", "0,1,2,3,4").split(",")))
    AT.ecrit_json(os.path.join(sortie, "provisoire.json"), dict(heure=time.strftime("%d/%m %H:%M"), zones=list(Z), fichiers={z: time.strftime("%H:%M", time.localtime(os.path.getmtime(AS.fichier(z)))) for z in Z}, sans_cartes=prov, defauts=defauts, absentes=[m for m in manque if not os.path.exists(os.path.join(tex, m))], niveaux={str(k): v for k, v in r.items()}))
    print("EXPORT TERMINE en %.0f s : %s" % (time.time() - t0, sortie), flush=True)
