# -*- coding: utf-8 -*-
"""Quelles faces du moteur, de son entourage et du capot quelqu'un peut-il voir ? Calcul fait une seule fois, a la construction, avant le rangement des planches ; tout ce qui suit (planches, ombres, export, niveaux) le relit.

Etats essayes : portes fermees (compartiment masque ; puis montre par le puits de train), a peine ouvertes, en mouvement, une seule ouverte, les deux ouvertes. Pour chaque face : des rayons au hasard vers l'exterieur ; puis des photos prises de tout pres
du capot ouvert, des deux cotes et par dessous, dont chaque pixel dit quel triangle il montre, avec des appareils toujours nouveaux, jusqu'a ce que moins d'un pixel sur 100 000 tombe sur une face qu'on allait retirer. Une face vue de dos ne compte pas, comme dans le jeu. Le fuselage est remplace par un fond derriere la cloison ; le bouchon d'huile, mobile, n'arrete pas la vue.

Attributs ecrits sur les faces de chaque piece :
  vue   (entier) : 0 jamais vue, 1 bien vue, 2 vue seulement par une fente, 3 a peine vue (il a fallu plusieurs series de photos) ou gardee par prudence (petite voisine d'une face vue, piece mobile)
  puits (entier) : 1 si on la voit portes fermees, par le puits de train, la prise d'air ou les echappements
  vu3   (entier) : a trois metres, portes ouvertes : 3 bien vue de gauche, 2 bien vue de droite, 1 mal vue, 0 pas vue
  vup   (entier) : a trois metres, portes fermees : 1 vue, 0 pas vue
  pres  (reel)   : 1/distance, en 1/m, de l'oeil le plus proche qui la voit : la finesse de texture dont elle a besoin
et, dans <dossier>/faces_vues.npz, les triangles de chaque piece avec leur code : outils/controle_moteur.py y compare le modele exporte."""
import os, json, math, time, hashlib
import bpy
import numpy as np
from mathutils import Matrix
import articulations as AR
from coques_moteur import lis, triangles, aires, lance, IN
from cotes import R_CONE, A_CONE_AR

OUVERTURES = "CONDUIT_ECHAPPEMENT TURBINE_PUISSANCE TUYERE_ADMISSION EQUIPEMENTS_PRISE CONDUIT_ADMISSION CONDUIT_BRIDES VOLETS_SEPARATEUR SORTIES_SEPARATEUR".split()      # toujours affichees : ce qui se voit par la prise d'air et les echappements
ENTIERES = ("PORTE_G", "PORTE_D", "TIRANT_G", "TIRANT_D", "TIGE_G", "TIGE_D", "ARBRE")      # os des pieces mobiles : jamais entamees
SANS_ARRET = ("BOUCHON_HUILE", "GRILLE_ENTREE")                                              # n'arretent pas la vue : le bouchon s'enleve, la grille est percee
SEUIL_TROUS = 1.0                                                                            # pixels sur 100 000 : les photos s'arretent quand il en tombe moins que cela sur des faces retirees
PETITE = .6                                                                                  # po2 : une voisine plus petite d'une face vue est gardee


def entiere(o): return o.get("os", "FIXE") != "FIXE" or o.name in SANS_ARRET      # ENTIERES, et toute piece mobile ajoutee dans articulations.py


def pose(o, art, i):
    """Matrice de la piece a l'image i de l'animation (0 ferme, 100 ouvert) ; i : (gauche, droite) ou un seul nombre."""
    n = o.get("os"); M = Matrix()
    while n in art:
        d = art[n]; R = d["repos"]; M = R @ AR.mouvement(d, i if not isinstance(i, tuple) else i[0 if d["cote"] == "G" else 1]) @ R.inverted() @ M; n = d["parent"]
    return np.array(M)


def geometrie(objets, PC=None):
    """{nom : (sommets en metres, triangles, face de chaque triangle, nombre de faces)}, ventre du capot deja arrondi (PC : module pieces_capot), sans rien changer aux pieces."""
    avant = {o.name: lis(o.data.vertices, "co", 3) for o in objets}; out = {}
    if PC is not None:
        import bombe_ventre; bombe_ventre.applique(objets, PC)
    for o in objets:
        if len(o.data.polygons): T, p = triangles(o.data); out[o.name] = (lis(o.data.vertices, "co", 3).astype(float), T, p, len(o.data.polygons))
    if PC is not None:
        for o in objets:
            if (avant[o.name] != lis(o.data.vertices, "co", 3)).any(): o.data.vertices.foreach_set("co", avant[o.name].ravel()); o.data.update()
    return out


def fond(G):
    """Ce qui cache la vue sans etre dans ce modele : le fond derriere la cloison pare-feu, a la place du fuselage (contour arriere de la virole, bouche), et le dos du cone d'helice, un disque plein toujours en place."""
    V = G["VIROLE_AR"][0]; b = V[V[:, 1] > V[:, 1].max() - .01]; c = np.array([0, V[:, 1].max(), b[:, 2].mean()]); a = np.arctan2(b[:, 2] - c[2], b[:, 0]); k = np.floor((a + math.pi) / (2 * math.pi) * 90).astype(int).clip(0, 89); r = np.zeros(90); np.maximum.at(r, k, np.hypot(b[:, 0], b[:, 2] - c[2])); r = np.where(r > 0, r, r.max()); t = (np.arange(90) + .5) / 90 * 2 * math.pi - math.pi
    P = np.stack([r * np.cos(t), np.full(90, c[1]), c[2] + r * np.sin(t)], 1); D = np.stack([R_CONE * IN * np.cos(t), np.full(90, -A_CONE_AR * IN), R_CONE * IN * np.sin(t)], 1); o = np.array([0, -A_CONE_AR * IN, 0.0])
    return np.concatenate([np.stack([np.tile(c, (90, 1)), P, np.roll(P, -1, 0)], 1), np.stack([np.tile(o, (90, 1)), D, np.roll(D, -1, 0)], 1)])


def yeux_pres():
    """Yeux tout pres du capot ouvert, des deux cotes, debout, penche et accroupi, et sous le nez : points Blender en metres (x, -z, y)."""
    return np.array([(c * x, a, y) for c in (1, -1) for x in (.70, 1.15) for y in (-.5, .05, .55) for a in (.1, .65, 1.2, 1.75)] + [(x, a, y) for x in (-.5, 0, .5) for y in (-.6, 0, .5) for a in (-.9,)] + [(x, a, -1.0) for x in (-.4, .4) for a in (.4, 1.0, 1.6)], np.float32)


def yeux_loin(cotes, az, el):
    """Points de vue autour du compartiment, a 85, 120 et 165 pouces a tour de role ; angles en degres, az vers le nez, el vers le haut."""
    L = [(c, a, e) for c in cotes for a in np.radians(az) for e in np.radians(el)]; return np.array([(c * (8 + d * math.cos(a) * math.cos(e)), 56 - d * math.sin(a) * math.cos(e), 3 + d * math.sin(e)) for (c, a, e), d in zip(L, (85, 120, 165) * len(L))]) * IN


def appareils(yeux, h):
    """Cameras aux points donnes, tournees au hasard vers le compartiment : (n, 10) oeil, avant, droite, tangente du demi-champ"""
    v = np.stack([h.uniform(-.35, .35, len(yeux)), h.uniform(.1, 1.75, len(yeux)), h.uniform(-.4, .3, len(yeux))], 1); a = v - yeux; a /= np.linalg.norm(a, axis=1, keepdims=True); d = np.cross(a, (0, 0, 1.0)); n = np.linalg.norm(d, axis=1, keepdims=True); d = np.where(n > .05, d / np.maximum(n, 1e-9), (1.0, 0, 0)); d -= a * (d * a).sum(1, keepdims=True); d /= np.linalg.norm(d, axis=1, keepdims=True); return np.c_[yeux, a, d, np.full(len(yeux), .85)].astype(np.float32)


def _groupes(X, g):
    a = np.zeros((len(X), 4), np.float32); a[:, :3] = X; b = a.view(np.int32); b[:, 3] = g; return np.int32([len(X), int(np.max(g)) + 1]).tobytes() + a.tobytes()


def calcule(objets, portes, dossier, PC=None, fils=6, bavard=True):
    """{nom : dict(vue, puits, vu3, vup, pres)}, une valeur par face."""
    t0 = time.time(); art = AR.liste(portes); G = geometrie(objets, PC); O = {o.name: o for o in objets if o.name in G}; noms = list(O); nt = np.array([len(G[n][1]) for n in noms]); deb = np.r_[0, np.cumsum(nt)]; N = deb[-1]; F = fond(G) if "VIROLE_AR" in G else np.zeros((0, 3, 3))
    par = lambda f: np.repeat([f(O[n]) for n in noms], nt); capot = par(lambda o: o["groupe"] == "CAPOT"); toujours = par(lambda o: o.name in OUVERTURES + ["ARBRE_HELICE", "GRILLE_ENTREE"]); deux = par(lambda o: o.name == "GRILLE_ENTREE"); sans = par(lambda o: o.name in SANS_ARRET); X = {}

    def place(i):
        if i not in X: X[i] = np.concatenate([(lambda M: (G[n][0] @ M[:3, :3].T + M[:3, 3])[G[n][1]])(pose(O[n], art, i)) for n in noms] + [F]).astype(np.float32)
        return X[i]

    def tire(i, montre, cible, n1, n2, points=None):
        """codes (0, 1, 2) des triangles cible, les pieces montre etant seules presentes"""
        d = np.r_[np.where(cible, 4, 0) | np.where(sans, 2, 0) | np.where(deux, 1, 0), np.ones(len(F), int)].astype(np.uint8); k = np.r_[montre, np.ones(len(F), bool)]; z, _, t = lance("vus", place(i)[k], d[k], dossier, n1, n2, points=np.int32(0).tobytes(), fils=fils, nom="faces"); r = np.zeros(N + len(F), np.uint8); r[k] = np.frombuffer(z, np.uint8)
        if bavard: print("   rayons %-10s %s" % (i, t), flush=True)
        return r[:N]

    def photo(i, montre, C, cote):
        """nombre de pixels de chaque triangle sur les photos des appareils C"""
        d = np.r_[np.where(sans, 2, 0) | np.where(deux, 1, 0), np.ones(len(F), int)].astype(np.uint8); k = np.r_[montre, np.ones(len(F), bool)]; z, _, t = lance("photos", place(i)[k], d[k], dossier, cote, points=None, fils=fils, nom="faces", cameras=C); r = np.zeros(N + len(F), np.int32); r[k] = np.frombuffer(z, np.int32)
        return r[:N]

    def lance_tout():
        tout = np.ones(N, bool); vu = np.zeros(N, np.int8); E = yeux_pres(); puits = np.zeros(N, np.int8)
        vu[deux] = 1; puits[deux] = 1; ferme = capot | toujours; h = np.random.default_rng(5)
        # 1. rayons ordinaires : bien vue
        vu[tire((100, 100), tout, vu == 0, 48, 0) > 0] = 1
        for i, m, n in (((100, 0), tout, 12), ((0, 100), tout, 12), ((37, 37), tout, 10), ((0, 0), ferme, 24)): vu[tire(i, m, (vu == 0) & m, n, 0) > 0] = 1
        puits[tire((0, 0), tout, puits == 0, 40, 0) > 0] = 1; vu[(puits > 0) & (vu == 0)] = 1
        # 2. photos prises de pres : ce que les rayons au hasard ont manque
        autour = lambda n, bas=False: np.stack([h.choice((-1, 1), n) * h.uniform(.55, 1.5, n), h.uniform(-.2, 2.2, n), h.uniform(-1.05, .95, n)], 1) if not bas else np.stack([h.uniform(-.6, .6, n), h.uniform(-.3, 1.9, n), h.uniform(-1.05, -.72, n)], 1)
        nez = lambda n: np.stack([h.uniform(-.42, .42, n), np.full(n, -.55) - h.uniform(0, .5, n), h.uniform(-.78, 0, n)], 1); bouge = lambda: (lambda u: (u, u))(round(float(h.uniform(4, 96)), 1))
        for nom, i, m, ou in (("deux portes ouvertes", lambda: (100, 100), tout, lambda: autour(56)), ("gauche ouverte", lambda: (100, 0), tout, lambda: autour(36)), ("droite ouverte", lambda: (0, 100), tout, lambda: autour(36)), ("en mouvement", bouge, tout, lambda: autour(40)), ("ouvertes, d'en dessous", lambda: (100, 100), tout, lambda: autour(30, True)),
                              ("fermees, par les ouvertures", lambda: (0, 0), ferme, lambda: np.vstack([autour(16, True), nez(24), autour(8)])), ("fermees, par le puits", lambda: (0, 0), None, lambda: np.vstack([autour(44, True), nez(8), autour(8)]))):
            t1 = time.time(); suite = []
            for k in range(6 if i is bouge else 3):
                r = photo(i(), tout if m is None else m, np.concatenate([appareils(ou(), h) for _ in range(2 if i is bouge else 3)]), 800); parti = np.where(ferme, vu == 0, puits == 0) if m is None else vu == 0; suite.append(1e5 * r[parti].sum() / max(1, r.sum())); vu[(r > 0) & (vu == 0)] = 2 if k == 0 else 3
                if m is None: puits[r > 0] = 1
                if suite[-1] < SEUIL_TROUS: break
            if bavard: print("   %-28s pixels sur une face retiree, sur 100 000, serie apres serie : %s ; %.0f s" % (nom, " ".join("%.1f" % x for x in suite), time.time() - t1), flush=True)
        # 3. a trois metres, pour les niveaux de distance, et tout pres, pour la finesse des textures
        A = (1, -1); Y = np.vstack([yeux_loin(A, range(-70, 71, 20), (-15, 0, 12, 24, 40, 60)), yeux_loin(A, (-55, -20, 20, 55), (-6, 8, 18, 32))]); Z = np.vstack([yeux_loin(A, range(-80, 81, 32), (-75, -50, -25, -5, 10)), yeux_loin((1,), (90, -90), (-60, -40, -20, 0))])

        def compte(i, montre, cible, P, g):
            d = np.r_[np.where(cible, 4, 0) | np.where(sans, 2, 0) | np.where(deux, 1, 0), np.ones(len(F), int)].astype(np.uint8); k = np.r_[montre, np.ones(len(F), bool)]; z, p, t = lance("compte", place(i)[k], d[k], dossier, .04, points=_groupes(P, g), fils=fils, nom="faces"); q = int(np.max(g)) + 1; r = np.zeros((N + len(F), q), np.int32); r[k] = np.frombuffer(z, "<u2").reshape(-1, q); s = np.zeros(N + len(F), np.float32); s[k] = np.frombuffer(p, np.float32)
            if bavard: print("   compte %-9s %s" % (i, t), flush=True)
            return r[:N], s[:N]
        c, _ = compte((100, 100), tout, (vu > 0) & ~capot, Y, (Y[:, 0] < 0).astype(np.int32)); vu3 = np.where(c[:, 0] >= 2, 3, np.where(c[:, 1] >= 2, 2, np.where(c.sum(1) > 0, 1, 0))); vu3[capot] = 3; c, _ = compte((0, 0), tout, (puits > 0) & ~capot, Z, np.zeros(len(Z), np.int32)); vup = (c[:, 0] > 0).astype(int); _, pres = compte((100, 100), tout, vu > 0, E, np.zeros(len(E), np.int32))
        return dict(vu=vu, puits=puits, vu3=vu3, vup=vup, pres=pres)

    # le calcul prend une a deux minutes : garde a cote de moteur1.blend et relu tant que ni les pieces, ni les articulations ne changent
    h1 = hashlib.sha1(("v9 %s" % portes).encode()); cache = os.path.join(dossier, "vues_cache.npz")
    for n in noms: h1.update(("%s %s %s" % (n, O[n].get("os"), O[n]["groupe"])).encode()); h1.update(np.round(G[n][0] / IN * 2000).astype(np.int32).tobytes()); h1.update(G[n][1].tobytes())
    for i in (0, 13, 37, 100): h1.update(np.round(np.array([pose(O[n], art, i) for n in noms]) * 1e5).astype(np.int64).tobytes())
    z = np.load(cache) if os.path.exists(cache) else None
    if z is not None and str(z["signe"]) == h1.hexdigest(): print("faces vues : relues dans %s, rien n'a change" % cache, flush=True)
    else: z = lance_tout(); np.savez_compressed(cache, signe=h1.hexdigest(), **z)
    vu, puits, vu3, vup, pres = (z[k] for k in ("vu", "puits", "vu3", "vup", "pres"))
    # par face : la meilleure de ses triangles, puis la marge sur les petites voisines
    R = {}; rang = np.array([0, 3, 2, 1]); inv = np.array([0, 3, 2, 1])
    for j, n in enumerate(noms):
        s = slice(deb[j], deb[j + 1]); p, nf = G[n][2], G[n][3]; o = O[n]; me = o.data; a = np.zeros(nf, int); np.maximum.at(a, p, rang[vu[s]]); q = {}
        for k, z in (("puits", puits), ("vu3", vu3), ("vup", vup)): b = np.zeros(nf, int); np.maximum.at(b, p, z[s]); q[k] = b
        b = np.zeros(nf); np.maximum.at(b, p, pres[s]); q["pres"] = b; at = lis(me.polygons, "area", 1) / IN ** 2; vi, tot = lis(me.loops, "vertex_index", 1, np.int32), lis(me.polygons, "loop_total", 1, np.int32); f = np.repeat(np.arange(nf), tot); bord = np.zeros(len(me.vertices), bool); bord[vi[a[f] > 0]] = True
        voisine = (a == 0) & (np.bincount(f, bord[vi], nf) >= 2) & (at < PETITE); a[voisine | ((a == 0) & entiere(o))] = 1; q["vue"] = inv[a]; bord = np.zeros(len(me.vertices), bool); bord[vi[q["puits"][f] > 0]] = True; q["puits"] = np.maximum(q["puits"], (np.bincount(f, bord[vi], nf) >= 2) & (at < PETITE) & (q["puits"] == 0) & (a > 0)); R[n] = q
    if bavard:
        nb = {g: [0, 0, 0, 0.0, 0.0] for g in ("MOTEUR", "ENTOURAGE", "CAPOT")}
        for n in noms: x = nb[O[n]["groupe"]]; k = R[n]["vue"][G[n][2]] == 0; ar = aires(G[n][0][G[n][1]]) / IN ** 2; x[0] += len(k); x[1] += int(k.sum()); x[2] += int((R[n]["puits"][G[n][2]] > 0).sum()); x[3] += ar.sum(); x[4] += ar[k].sum()
        for g, x in nb.items(): print("faces vues %-10s : %d triangles, %d jamais vus (%.0f %%, %.0f %% de la surface), %d vus portes fermees" % (g, x[0], x[1], 100 * x[1] / max(1, x[0]), 100 * x[4] / max(1e-9, x[3]), x[2]))
        print("faces vues : %.0f s" % (time.time() - t0), flush=True)
    return R, G


def sans_calcul(objets):
    """Essai rapide d'un auteur : toutes les faces sont dites bien vues, a la meme distance."""
    return {o.name: dict(vue=np.ones(len(o.data.polygons), int), puits=np.ones(len(o.data.polygons), int), vu3=np.full(len(o.data.polygons), 3), vup=np.ones(len(o.data.polygons), int), pres=np.full(len(o.data.polygons), 1.5)) for o in objets if len(o.data.polygons)}


def ecrit(objets, R):
    for o in objets:
        if o.name not in R: continue
        for k, v in R[o.name].items():
            a = o.data.attributes.get(k)
            if a is not None: o.data.attributes.remove(a)
            o.data.attributes.new(k, "FLOAT" if k == "pres" else "INT", "FACE").data.foreach_set("value", np.asarray(v, np.float32 if k == "pres" else np.int32))


def lit(o, k, defaut=None):
    """valeurs de l'attribut de face k, ou defaut partout s'il manque"""
    a = o.data.attributes.get(k)
    if a is None or a.domain != "FACE": return None if defaut is None else np.full(len(o.data.polygons), defaut)
    return lis(a.data, "value", 1, np.float32 if a.data_type == "FLOAT" else np.int32)


def garde(objets, fichier):
    """Memoire de ce qui a ete fabrique : triangles, code de chaque triangle, matiere, morceau ; sert au controle apres l'export."""
    from niveaux import composantes; G = geometrie(objets); D = dict(noms=np.array(list(G)))
    for i, n in enumerate(G):
        o = bpy.data.objects[n]; mi = lis(o.data.polygons, "material_index", 1, np.int32)[G[n][2]]; D["X%d" % i] = G[n][0][G[n][1]].astype(np.float32); D["v%d" % i] = lit(o, "vue", 1)[G[n][2]].astype(np.int8); D["p%d" % i] = lit(o, "puits", 0)[G[n][2]].astype(np.int8); D["m%d" % i] = mi.astype(np.int16); D["c%d" % i] = composantes(o.data)[G[n][1][:, 0]].astype(np.int32); D["f%d" % i] = np.array([m.name if m else "" for m in o.data.materials]); D["o%d" % i] = np.array([o["os"], o["groupe"], o["atlas"]])
    np.savez_compressed(fichier, **D)
