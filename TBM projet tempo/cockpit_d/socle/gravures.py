# -*- coding: utf-8 -*-
"""gravures.py : textes, filets, symboles et voyants du poste. Deux usages.

1. Dans Blender, chaque zone remplit un Lot, l'enregistre et le pose :
     g = gravures.Lot("plafond"); p = repere.PLANS["superieur"]
     g.texte(p, u, v, "IGNITION", 3.2)                    # u, v en mm sur la tole ; 3,2 = hauteur des capitales
     g.cadre(p, u, v, 134.7, 51, titre="ENGINE / FUEL")   # filet arrondi coupe par son titre
     g.texte(p, u, v, "5", 2.2, noeud="DIS_009", n=9.0)   # suit la tete du disjoncteur, a 9 mm de la tole
     g.ecrit(); g.pose()                                  # gravures.json, puis atlas de la zone et maille CKP_GRAVURES
2. Avec le Python de l'atelier : python gravures.py atlas <sortie> <gravures.json> [...]   dessine l'atlas commun CKP_GRAVURES (couleur + alpha, emission de nuit) et CKP_VOYANTS."""
import json, math, os, subprocess, sys
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(ICI)
if ICI not in sys.path: sys.path.insert(0, ICI)
import repere as R
PY = os.path.join(os.path.dirname(D), "venv", "Scripts", "python.exe")
COUL = dict(blanc=(206, 205, 206), noir=(22, 22, 23), rouge=(206, 28, 40), bleu=(44, 142, 194), vert=(42, 190, 60), orange=(236, 108, 58), ambre=(236, 160, 24), cyan=(40, 214, 226), jaune=(222, 190, 30), gris=(128, 128, 130), rose=(196, 98, 104), beige=(206, 194, 178), argent=(190, 191, 194))
VOY = dict(BLANC=(232, 234, 238), BLEU=(24, 70, 235), VERT=(10, 232, 74), ROUGE=(235, 26, 34), AMBRE=(235, 150, 12), CYAN=(18, 226, 235), ORANGE=(235, 92, 40), BLEU_CLAIR=(87, 181, 230), NOIR=(18, 18, 19))
STYLES = dict(normal="ARIALN.TTF", gras="ARIALNB.TTF", italique="ARIALNI.TTF", italique_gras="ARIALNBI.TTF", large="arial.ttf", large_gras="arialbd.ttf", large_italique="ariali.ttf"); CAP = .716      # hauteur des capitales, en part du corps



def adoucit(q, boucle=False, coupe=3):
    """Coins et arcs traces en peu de segments : chaque corde d'une suite reguliere (memes longueurs, meme virage de 8 a 35 degres) est redecoupee sur son cercle exact. Les droites et les vrais angles ne bougent pas."""
    m = len(q)
    if m < 4: return q
    c = m if boucle else m - 1; D = np.array([q[(i + 1) % m] - q[i] for i in range(c)]); L = np.hypot(D[:, 0], D[:, 1])
    if (L < 1e-9).any(): return q
    def virage(i, j): return math.atan2(D[i][0] * D[j][1] - D[i][1] * D[j][0], float(D[i] @ D[j]))
    T = {}                                                   # corde -> virage de sa suite
    for i in range(c if boucle else c - 1):
        j = (i + 1) % c; t = virage(i, j)
        if math.radians(8) < abs(t) < math.radians(35.5) and abs(L[i] - L[j]) < .02 * L[i]:
            for k in (i, j): T.setdefault(k, []).append(t)
    R = []
    for i in range(c):
        A = q[i]; R.append(A); t = T.get(i)
        if not t or max(t) - min(t) > .03: continue
        t = sum(t) / len(t); r = L[i] / (2 * math.sin(abs(t) / 2)); n = np.array([-D[i][1], D[i][0]]) / L[i] * math.copysign(1, t); C = A + D[i] / 2 + n * r * math.cos(t / 2); v = A - C
        for k in range(1, coupe): a = t * k / coupe; R.append(C + np.array([v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)]))
    if not boucle: R.append(q[-1])
    return np.array(R)


class Lot:
    def __init__(self, zone):
        self.zone, self.L, self.C = zone, [], []

    @staticmethod
    def _plan(plan):
        if isinstance(plan, R.Bombe): return "superieur"
        if isinstance(plan, R.Plan): return plan.nom if R.PLANS.get(plan.nom) is plan else dict(o=[round(float(x), 6) for x in plan.o], v=[round(float(x), 7) for x in plan.v], n=[round(float(x), 7) for x in plan.n])
        return dict(M=[[round(float(x), 8) for x in l] for l in np.asarray(plan, float)])      # matrice de pose mm -> H

    def _met(self, plan, u, v, k, **q):
        e = dict(plan=self._plan(plan), u=round(float(u), 4), v=round(float(v), 4)); e.update(q); e.update({a: b for a, b in k.items() if b is not None}); self.L.append(e); return e

    def texte(self, plan, u, v, texte, h, align="centre", style="normal", couleur="blanc", nuit=True, noeud=None, tourne=0.0, n=.06, etroit=1.0, interligne=1.42, espace=0.0):
        """Texte dont le milieu des capitales est en (u, v). align : gauche, centre, droite. Plusieurs lignes : \\n. etroit : largeur relative. espace : mm ajoutes entre les lettres. nuit : s'eclaire la nuit."""
        T = texte.split("\n"); c, s = math.cos(math.radians(tourne)), math.sin(math.radians(tourne))
        for i, t in enumerate(T): dy = ((len(T) - 1) / 2 - i) * h * interligne; self._met(plan, u - dy * s, v + dy * c, dict(noeud=noeud, tourne=tourne or None, etroit=etroit if etroit != 1 else None, espace=espace or None), genre="texte", t=t, h=h, align=align, style=style, couleur=couleur, nuit=bool(nuit), n=n)

    def dessin(self, plan, u, v, traces, noeud=None, tourne=0.0, n=.06, nuit=True):
        """Dessin libre en mm autour de (u, v) : liste de dict(poly=[(x, y)..], couleur=, trous=[..]), dict(ligne=[(x, y)..], ep=, couleur=, boucle=), dict(cercle=(x, y, r), couleur=, ep=None ou epaisseur), dict(texte=, x=, y=, h=, style=, couleur=, tourne=).
        couleur : nom de COUL ou (r, v, b). nuit=False sur un trace : il reste eteint."""
        self._met(plan, u, v, dict(noeud=noeud, tourne=tourne or None), genre="dessin", traces=traces, nuit=bool(nuit), n=n)

    def symbole(self, plan, u, v, nom, h, noeud=None, couleur="blanc", tourne=0.0, n=.06, nuit=True):
        """triangle (pointe en haut, touches d'ecran), tiret (touches GTC), fleche, pare_brise (desembuage)."""
        a = h / 2; S = {"triangle": [dict(poly=[(-a * 1.05, -a), (a * 1.05, -a), (0, a)], couleur=couleur)], "tiret": [dict(poly=[(-a * 3, -a), (a * 3, -a), (a * 3, a), (-a * 3, a)], couleur=couleur)], "fleche": [dict(poly=[(-a * .55, a * .2), (a * .55, a * .2), (0, a)], couleur=couleur), dict(ligne=[(0, -a), (0, a * .3)], ep=h * .12, couleur=couleur)],
             "pare_brise": [dict(ligne=[(-1.5 * a, -.55 * a), (-1.1 * a, .75 * a), (-.5 * a, .97 * a), (0, 1.02 * a), (.5 * a, .97 * a), (1.1 * a, .75 * a), (1.5 * a, -.55 * a), (0, -.35 * a)], ep=h * .09, boucle=True, couleur=couleur)] + [dict(ligne=[(x * a + .10 * a * math.sin(t), -.95 * a + t / 6.28 * 1.25 * a) for t in np.linspace(0, 6.28, 9)], ep=h * .09, couleur=couleur) for x in (-.6, 0, .6)]}; self.dessin(plan, u, v, S[nom], noeud, tourne, n, nuit)

    def trait(self, plan, points, ep=.7, couleur="blanc", nuit=True, noeud=None, boucle=False, n=.05, ep_fin=None):
        """Filet le long de points (u, v) en mm. ep_fin : epaisseur au bout (croissant de PANEL)."""
        self.L.append({a: b for a, b in dict(genre="trait", plan=self._plan(plan), pts=[[round(float(x), 4), round(float(y), 4)] for x, y in points], ep=ep, ep_fin=ep_fin, couleur=couleur, nuit=bool(nuit), noeud=noeud, boucle=bool(boucle), n=n).items() if b is not None})

    def arc(self, plan, u, v, r, a0, a1, ep=.7, **k):
        """Arc de cercle. Angles comme sur un bouton : 0 en haut, sens horaire, en degres."""
        m = max(3, math.ceil(abs(a1 - a0) / 360 * max(16, 9 * math.sqrt(r)))); self.trait(plan, [(u + r * math.sin(math.radians(a)), v + r * math.cos(math.radians(a))) for a in np.linspace(a0, a1, m + 1)], ep, **k)

    def cadre(self, plan, u, v, l, h, r=3.0, ep=.7, titre=None, h_titre=3.2, cote="bas", vide=None, decale=0.0, style="normal", coins=3, **k):
        """Filet rectangulaire arrondi, centre en (u, v), coupe par son titre. cote : bas ou haut. vide : longueur de la coupure (sinon selon le titre). decale : place du titre le long du cote."""
        w = vide if vide is not None else (largeur(titre, h_titre, style) + 2.2 * h_titre if titre else 0); a, b = l / 2 - r, h / 2 - r; P = []
        for sx, sy, t0 in ((1, 1, 0), (1, -1, 90), (-1, -1, 180), (-1, 1, 270)): P += [(u + sx * a + r * math.sin(math.radians(t0 + 90 * i / coins)), v + sy * b + r * math.cos(math.radians(t0 + 90 * i / coins))) for i in range(coins + 1)]
        if not w: self.trait(plan, P, ep, boucle=True, **k); return
        y = v - h / 2 if cote == "bas" else v + h / 2; m = coins + 1; Q = (P[2 * m:] + P[:2 * m]) if cote == "bas" else P; s = -1 if cote == "bas" else 1; self.trait(plan, [(u + decale + s * w / 2, y)] + Q + [(u + decale - s * w / 2, y)], ep, **k)
        if titre: self.texte(plan, u + decale, y, titre, h_titre, style=style, noeud=k.get("noeud"), couleur=k.get("couleur", "blanc"), nuit=k.get("nuit", True))

    def cellule(self, nom, l, h, fond="NOIR", texte=None, h_texte=2.6, couleur="BLANC", style="gras", rond=False):
        """Face lumineuse avec un mot (atlas CKP_VOYANTS). fond : couleur allumee du fond (nom de VOY) ou NOIR ; couleur : celle des lettres. A donner a famille.pose(..., cellule={"VERT": nom})."""
        self.C.append(dict(nom=nom, l=l, h=h, fond=fond, texte=texte, h_texte=h_texte, couleur=couleur, style=style, rond=rond)); return nom

    def ecrit(self):
        import atelier as A, pieces as P
        d = A.dossier(self.zone, "sortie"); A.ecrit_json(os.path.join(d, "gravures.json"), dict(zone=self.zone, gravures=self.L, cellules=self.C)); u = {v["noeud"]: v for v in P.VOYANTS}
        if u or not os.path.exists(os.path.join(d, "voyants.json")): A.ecrit_json(os.path.join(d, "voyants.json"), list(u.values()))
        print(len(self.L), "gravures,", len(self.C), "cellules de voyants ->", d); return os.path.join(d, "gravures.json")

    def pose(self, atlas=None):
        """Atlas propre a la zone (essai et images) puis mailles. L'atlas commun est refait a l'assemblage."""
        import atelier as A
        d = atlas or A.dossier(self.zone, "gravures"); f = os.path.join(d, "entree.json"); A.ecrit_json(f, dict(zone=self.zone, gravures=self.L, cellules=self.C)); dessine(d, [f]); return pose(self.zone, dict(gravures=self.L), d)


def largeur(t, h, style="normal"):
    """Largeur approchee (mm) d'un texte sans Pillow : table de chasses d'Arial Narrow."""
    if not t: return 0.0
    W = {**{c: .228 for c in "Iilj.,:;!'|/ "}, **{c: .32 for c in "frt()-[]"}, **{c: .456 for c in "abcdeghknopqsuvxyzJLFTZ0123456789"}, **{c: .547 for c in "ABEKPSVXY&"}, **{c: .592 for c in "CDHNRU"}, **{c: .638 for c in "GOQ"}, "M": .683, "m": .683, "W": .774, "w": .592}; k = 1.22 if "large" in style else 1.0; return sum(W.get(c, .5) for c in t) * h / CAP * k * (1.06 if "gras" in style else 1)


def dessine(sortie, fichiers, taille=4096):
    """Lance le dessin de l'atlas avec le Python de l'atelier (Pillow)."""
    e = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}; p = subprocess.run([PY, "-X", "utf8", os.path.join(ICI, "gravures.py"), "atlas", sortie, *fichiers, "--taille", str(taille)], capture_output=True, text=True, encoding="utf-8", env=e); print(p.stdout.strip(), flush=True)
    if p.returncode: raise SystemExit("gravures : " + p.stderr[-1500:])


# ------------------------------------------------------------------ mailles dans Blender
def _lit_plan(p):
    if isinstance(p, str): return R.PLANS[p]
    if "M" in p:
        M = np.array(p["M"], float)

        class Fixe:
            def p(self, u, v, n=0.0): return (M @ np.array([u, v, n, 1.0]))[:3]
        return Fixe()
    return R.Plan("local", p["o"], p["v"], p["n"])


def pose(zone, lot, atlas):
    """Mailles CKP_GRAVURES : une pour ce qui est fixe (<ZONE>_GRAVURES), une par noeud mobile (<noeud>_GRAV). lot : contenu de gravures.json ; atlas : dossier de l'atlas."""
    import bpy, atelier as A
    from geo import Piece
    P = json.load(open(os.path.join(atlas, "plan.json"), encoding="utf-8")); T = P["taille"]; G = {}
    for i, e in enumerate(lot["gravures"]):
        pl = _lit_plan(e["plan"]); g = G.setdefault(e.get("noeud"), Piece()); bombe = isinstance(pl, R.Bombe)
        if e["genre"] == "trait":
            b = e.get("boucle"); q = adoucit(np.array(e["pts"], float), b); m = len(q); ep = np.linspace(e["ep"], e.get("ep_fin", e["ep"]), m); r = P["traits"][e["couleur"] + ("" if e.get("nuit", True) else "_jour")]; w = ep / 2 * r["elargi"]
            if bombe:                                    # suit la courbure : pas de segment de plus de 12 mm
                Q, W = [], []
                for a in range(m if b else m - 1): c = (a + 1) % m; k = max(1, math.ceil(math.dist(q[a], q[c]) / 12)); Q += [q[a] + (q[c] - q[a]) * t / k for t in range(k)]; W += [w[a] + (w[c] - w[a]) * t / k for t in range(k)]
                if not b: Q.append(q[-1]); W.append(w[-1])
                q, w = np.array(Q), np.array(W); m = len(q)
            d = np.roll(q, -1, 0) - q; d = d / np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; dp = np.roll(d, 1, 0)
            if not b: d[-1] = d[-2]; dp[0] = d[0]
            nn = np.stack([-d[:, 1], d[:, 0]], 1); mi = nn + np.stack([-dp[:, 1], dp[:, 0]], 1); mi /= np.maximum((mi * nn).sum(1), .3)[:, None]; g_, d_ = q + mi * w[:, None], q - mi * w[:, None]; V = [pl.p(x, y, e["n"]) for x, y in g_] + [pl.p(x, y, e["n"]) for x, y in d_]; F, U = [], []; x0, y0, x1, y1 = r["rect"]; L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(q, -1, 0) - q, axis=1))]
            for a in range(m if b else m - 1): c = (a + 1) % m; F.append((m + a, m + c, c, a)); s0, s1 = x0 + 8, x1 - 8; U.append([(s0 / T, 1 - y1 / T), (s1 / T, 1 - y1 / T), (s1 / T, 1 - y0 / T), (s0 / T, 1 - y0 / T)])
            g.ajoute(V, F, U, "CKP_GRAVURES"); continue
        r = P["cases"][cle(e)]; x0, y0, x1, y1 = r["rect"]; a0, b0, a1, b1 = r["mm"]                          # place de l'encre autour du point d'ancrage
        if e["genre"] == "texte": dx = {"gauche": 0, "centre": -r["avance"] / 2, "droite": -r["avance"]}[e["align"]]; a0 += dx; a1 += dx
        k = max(1, math.ceil((a1 - a0) / 12)) if bombe else 1; c, s = math.cos(math.radians(e.get("tourne", 0))), math.sin(math.radians(e.get("tourne", 0))); V, U = [], []
        for t in range(k + 1):
            x = a0 + (a1 - a0) * t / k
            for y, vv in ((b0, y1), (b1, y0)): V.append(pl.p(e["u"] + x * c - y * s, e["v"] + x * s + y * c, e["n"])); U.append(((x0 + (x1 - x0) * t / k) / T, 1 - vv / T))
        F = [(2 * t, 2 * t + 2, 2 * t + 3, 2 * t + 1) for t in range(k)]; g.ajoute(V, F, [[U[i] for i in f] for f in F], "CKP_GRAVURES")
    out = []
    for n, g in G.items():
        nom = (zone.upper() + "_GRAVURES") if n is None else n + "_GRAV"; v = bpy.data.objects.get(nom)
        if v: bpy.data.objects.remove(v)
        o = A.objet(g, nom, None, "BAS")
        if n:
            o["attache"] = n; q = bpy.data.objects.get(n)
            if q: o.data.transform(q.matrix_world.inverted()); o.matrix_world = q.matrix_world.copy()      # meme origine que le noeud qui porte le texte
            else: print("noeud absent pour une gravure :", n)
        out.append(o)
    matiere(atlas); pose_voyants(atlas); print("gravures posees : %d mailles, %d triangles" % (len(out), sum(A.tris(o) for o in out)), flush=True); return out


def pose_voyants(atlas):
    """Place les faces lumineuses (LUM) sur leur cellule de l'atlas CKP_VOYANTS."""
    import bpy
    P = json.load(open(os.path.join(atlas, "plan.json"), encoding="utf-8")); T = P["taille_voyants"]; vus = {}
    for o in list(bpy.data.objects):
        if o.type != "MESH" or "cellule" not in o.keys() or not any(m and m.name == "CKP_VOYANTS" for m in o.data.materials): continue
        c = o["cellule"]; r = P["cellules"].get(c)
        if r is None: print("cellule inconnue :", c, "pour", o.name); continue
        if o.data.get("cellule") == c: continue
        if o.data.name in vus and vus[o.data.name] != c or (o.data.get("cellule") and o.data.get("cellule") != c): o.data = o.data.copy()
        vus[o.data.name] = c; u = np.zeros(len(o.data.loops) * 2, np.float32); L = o.data.uv_layers[0].data; k = "uv01"
        if k in o.data: u = np.array(o.data[k], np.float32)
        else:
            L.foreach_get("uv", u); q = u.reshape(-1, 2); a, b = q.min(0), q.max(0)
            if a.min() < -.01 or b.max() > 1.01: q = (q - a) / np.maximum(b - a, 1e-9); u = q.astype(np.float32).ravel()
            o.data[k] = u.tolist()
        q = u.reshape(-1, 2); x0, y0, x1, y1 = r; q = np.stack([(x0 + (x1 - x0) * q[:, 0]) / T, 1 - (y1 - (y1 - y0) * q[:, 1]) / T], 1).astype(np.float32); L.foreach_set("uv", q.ravel()); o.data["cellule"] = c; o.data.update()


def matiere(atlas, nuit=0.0, voyants=4.0):
    """Matieres CKP_GRAVURES et CKP_VOYANTS pour les images. nuit : force de l'eclairage des gravures."""
    import bpy, matieres as MA
    m = bpy.data.materials.get("CKP_GRAVURES") or bpy.data.materials.new("CKP_GRAVURES"); A = MA.Arbre(m); u = A.N("ShaderNodeUVMap").outputs[0]; t = A.N("ShaderNodeTexImage"); t.image = MA.image(os.path.join(atlas, "CKP_GRAVURES_ALBD.png"), True); t.image.alpha_mode = "CHANNEL_PACKED"; A.L(u, t.inputs[0]); e = A.N("ShaderNodeTexImage"); e.image = MA.image(os.path.join(atlas, "CKP_GRAVURES_EMIS.png"), True); A.L(u, e.inputs[0]); p = A.N("ShaderNodeBsdfPrincipled"); A.L(t.outputs[0], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .5; A.L(e.outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = nuit
    x = A.N("ShaderNodeMixShader"); tr = A.N("ShaderNodeBsdfTransparent"); A.L(t.outputs[1], x.inputs[0]); A.L(tr.outputs[0], x.inputs[1]); A.L(p.outputs[0], x.inputs[2]); s = A.N("ShaderNodeOutputMaterial"); A.L(x.outputs[0], s.inputs[0]); m["eclairage"] = nuit
    m = bpy.data.materials.get("CKP_VOYANTS") or bpy.data.materials.new("CKP_VOYANTS"); A = MA.Arbre(m); t = A.N("ShaderNodeTexImage"); t.image = MA.image(os.path.join(atlas, "CKP_VOYANTS_ALBD.png"), True); A.L(A.N("ShaderNodeUVMap").outputs[0], t.inputs[0]); p = A.N("ShaderNodeEmission"); A.L(t.outputs[0], p.inputs[0]); p.inputs[1].default_value = voyants * .45; s = A.N("ShaderNodeOutputMaterial"); A.L(p.outputs[0], s.inputs[0])


# ------------------------------------------------------------------ dessin de l'atlas (Pillow)
def cle(e):
    """Deux gravures de meme cle partagent la meme case."""
    if e["genre"] == "texte": return "|".join(str(x) for x in ("T", e["t"], e["h"], e["style"], e["couleur"], int(e.get("nuit", True)), e.get("etroit", 1), e.get("espace", 0)))
    return "D|" + json.dumps(e["traces"], sort_keys=True, ensure_ascii=False) + str(int(e.get("nuit", True)))


def _atlas(sortie, fichiers, taille, dens0=18.0):      # le jeu reduit chaque image de moitie : la plus grande definition qui tient
    from PIL import Image, ImageDraw, ImageFont
    import hashlib
    E, cel = [], {}
    for f in fichiers: j = json.load(open(f, encoding="utf-8")); E += j["gravures"]; cel.update({c["nom"]: c for c in j.get("cellules", [])})
    co = lambda c: tuple(COUL[c]) if isinstance(c, str) else tuple(int(x) for x in c); cases = {}; traits = sorted({(e["couleur"], bool(e.get("nuit", True))) for e in E if e["genre"] == "trait"} | {("blanc", True)}); S = 4; pad = 6
    for e in E:
        if e["genre"] != "trait": cases.setdefault(cle(e), e)
    sig = hashlib.md5(json.dumps([sorted(cases), traits, sorted(map(str, cel.items())), taille, dens0, 7]).encode()).hexdigest(); fp = os.path.join(sortie, "plan.json")
    if os.path.exists(fp) and json.load(open(fp, encoding="utf-8")).get("signature") == sig: print("atlas des gravures deja a jour"); return

    def police(style, px): return ImageFont.truetype("C:/Windows/Fonts/" + STYLES[style], max(4, int(round(px))))

    def texte(t, h, style, dens, etroit=1.0, espace=0.0):
        """masque du texte : (image L sur-echantillonnee, gauche mm, bas mm, avance mm). Origine : debut de la ligne, milieu des capitales."""
        px = h * dens * S / CAP; f = police(style, px); av = 0.0; esp = espace * dens * S; X = []
        for c in t: X.append(av); av += f.getlength(c) + esp
        if not esp: av = f.getlength(t)
        m = int(px * .6); W, H = int(av + 2 * m), int(px * 1.7); im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); base = int(px * 1.15)
        if esp: [d.text((m + x, base), c, 255, f, anchor="ls") for x, c in zip(X, t)]
        else: d.text((m, base), t, 255, f, anchor="ls")
        if etroit != 1: im = im.resize((max(1, int(W * etroit)), H), Image.LANCZOS); m *= etroit; av *= etroit
        b = im.getbbox() or (0, 0, 1, 1); k = dens * S; return im.crop(b), (b[0] - m) / k, ((base - b[3]) / k - h / 2), av / k

    def case(e, dens):
        """(couleur RVB, alpha, emission) en pixels finals, et le rectangle en mm autour de l'ancrage."""
        k = dens * S
        if e["genre"] == "texte":
            m, gx, by, av = texte(e["t"], e["h"], e["style"], dens, e.get("etroit", 1.0), e.get("espace", 0.0)); w, h = math.ceil(m.width / S) + 2 * pad, math.ceil(m.height / S) + 2 * pad; M = Image.new("L", (w * S, h * S), 0); M.paste(m, (pad * S, h * S - pad * S - m.height)); A = np.asarray(M.resize((w, h), Image.BOX)); c = co(e["couleur"]); C = np.empty((h, w, 3), np.uint8); C[:] = c; L = (A[..., None] / 255.0 * np.array(c)).astype(np.uint8) if e.get("nuit", True) else np.zeros_like(C); x0, y0 = gx - pad / dens, by - pad / dens; return C, A, L, (x0, y0, x0 + w / dens, y0 + h / dens), av
        P = []
        for t in e["traces"]:
            ep = (t.get("ep") or 0) / 2
            if "poly" in t: P += [tuple(q) for q in t["poly"]]
            elif "ligne" in t: P += [(x + s * ep, y + s * ep) for x, y in t["ligne"] for s in (-1, 1)]
            elif "cercle" in t: x, y, r = t["cercle"]; P += [(x - r - ep, y - r - ep), (x + r + ep, y + r + ep)]
            else: q = largeur(t["texte"], t["h"], t.get("style", "normal")) * .62 + t["h"]; P += [(t.get("x", 0) - q, t.get("y", 0) - q), (t.get("x", 0) + q, t.get("y", 0) + q)] if t.get("tourne") else [(t.get("x", 0) - q, t.get("y", 0) - t["h"]), (t.get("x", 0) + q, t.get("y", 0) + t["h"])]
        P = np.array(P, float); lo, hi = P.min(0), P.max(0); w, h = [int(math.ceil((hi[i] - lo[i]) * dens)) + 2 * pad for i in (0, 1)]; W, H = w * S, h * S; X = lambda q: ((q[0] - lo[0]) * k + pad * S, H - pad * S - (q[1] - lo[1]) * k); RGB = Image.new("RGB", (W, H), co(e["traces"][0].get("couleur", "blanc"))); AL = Image.new("L", (W, H), 0); EM = Image.new("RGB", (W, H), 0)
        for t in e["traces"]:
            m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
            if "poly" in t:
                d.polygon([X(q) for q in t["poly"]], fill=255)
                for q in t.get("trous", ()): d.polygon([X(z) for z in q], fill=0)
            elif "ligne" in t:
                q = [X(z) for z in t["ligne"]]; q = q + q[:2] if t.get("boucle") else q; l = t.get("ep", .3) * k; d.line(q, fill=255, width=max(1, int(round(l))), joint="curve")
                for z in (q if not t.get("boucle") else ()): d.ellipse((z[0] - l / 2, z[1] - l / 2, z[0] + l / 2, z[1] + l / 2), fill=255)
            elif "cercle" in t:
                x, y, r = t["cercle"]; o = X((x, y)); ep = t.get("ep"); q = (r + (ep or 0) / 2) * k; d.ellipse((o[0] - q, o[1] - q, o[0] + q, o[1] + q), fill=255)
                if ep: q = (r - ep / 2) * k; d.ellipse((o[0] - q, o[1] - q, o[0] + q, o[1] + q), fill=0)
            else:
                g, gx, by, av = texte(t["texte"], t["h"], t.get("style", "normal"), dens, t.get("etroit", 1.0)); al = {"gauche": 0, "centre": -av / 2, "droite": -av}[t.get("align", "centre")]; B = Image.new("L", (W, H), 0); o = X((t.get("x", 0) + al + gx, t.get("y", 0) + by)); B.paste(g, (int(o[0]), int(o[1] - g.height)))
                m = B.rotate(t["tourne"], Image.BICUBIC, center=X((t.get("x", 0), t.get("y", 0)))) if t.get("tourne") else B
            RGB.paste(co(t.get("couleur", "blanc")), (0, 0), m); AL.paste(255, (0, 0), m); EM.paste(co(t.get("couleur", "blanc")) if e.get("nuit", True) and t.get("nuit", True) else (0, 0, 0), (0, 0), m)
        r = lambda i: np.asarray(i.resize((w, h), Image.BOX)); x0, y0 = lo[0] - pad / dens, lo[1] - pad / dens; return r(RGB), r(AL), r(EM), (float(x0), float(y0), float(x0 + w / dens), float(y0 + h / dens)), 0.0
    dens = dens0

    def tient(tailles):
        """Rangement par lignes : {case: (x, y)}, ou None si cela deborde."""
        O = sorted(tailles, key=lambda q: (-tailles[q][0], -tailles[q][1], q)); x = 0; y = 80 * len(traits) // 4 + 90; h = 0; r = {}
        for q in O:
            hh, ww = tailles[q]
            if ww > taille: return None
            if x + ww > taille: x = 0; y += h; h = 0
            if y + hh > taille: return None
            r[q] = (x, y); x += ww; h = max(h, hh)
        return r

    def dessine_tout(dens):
        """Toutes les cases a cette definition ; celles deja dessinees sont reprises de cases_<definition>.pkl (l'atlas entier demande plusieurs minutes quand la machine est chargee)."""
        import pickle, zlib
        f = os.path.join(ICI, "atlas", "cases_%.2f_v8.pkl" % dens)
        try: K = pickle.loads(zlib.decompress(open(f, "rb").read()))
        except Exception: K = {}
        I = {q: K[q] if q in K else case(e, dens) for q, e in cases.items()}
        if set(I) - set(K): g = f + ".%d.neuf" % os.getpid(); open(g, "wb").write(zlib.compress(pickle.dumps(I, 4), 1)); os.replace(g, f)
        return I
    I = dessine_tout(dens); base = {q: v[1].shape for q, v in I.items()}; d1 = dens
    while True:                                          # la plus grande definition qui tient : tailles deduites du premier dessin, puis un seul autre dessin
        place = tient({q: tuple(int(math.ceil((n - 2 * pad) * dens / d1)) + 2 * pad + (dens != d1) for n in s) for q, s in base.items()}) if dens != d1 else tient(base); ok = place is not None
        if ok and dens != d1: I = dessine_tout(dens); place = tient({q: v[1].shape for q, v in I.items()}); ok = place is not None
        if ok or dens < 3: break
        dens *= .95
    if not ok: raise SystemExit("gravures trop nombreuses pour l'atlas")
    C = np.zeros((taille, taille, 3), np.uint8); C[:] = COUL["blanc"]; A = np.zeros((taille, taille), np.uint8); L = np.zeros((taille, taille, 3), np.uint8); plan = {}
    for q, (x, y) in place.items(): c, a, l, mm, av = I[q]; h, w = a.shape; C[y:y + h, x:x + w] = c; A[y:y + h, x:x + w] = a; L[y:y + h, x:x + w] = l; plan[q] = dict(rect=[x, y, x + w, y + h], mm=[round(float(v), 4) for v in mm], avance=round(float(av), 4))
    T = {}
    for i, (c, nu) in enumerate(traits):                 # bandes de filet : 64 px de haut, bords doux
        x, y = 8 + 264 * (i % 15), 8 + 80 * (i // 15); C[y - 8:y + 72, x - 8:x + 256] = co(c); r = np.clip((np.minimum(np.arange(64), 63 - np.arange(64)) + .5) / 9.0, 0, 1); A[y:y + 64, x:x + 248] = (r[:, None] * 255).astype(np.uint8); L[y:y + 64, x:x + 248] = (r[:, None, None] * np.array(co(c)) * (1 if nu else 0)).astype(np.uint8); T[c + ("" if nu else "_jour")] = dict(rect=[x, y, x + 248, y + 64], elargi=64 / 55.0)
    os.makedirs(sortie, exist_ok=True)

    def ecrit(im, n): p = os.path.join(sortie, n); im.save(p + ".neuf", "PNG", compress_level=4); os.replace(p + ".neuf", p)
    ecrit(Image.fromarray(np.dstack([C, A]), "RGBA"), "CKP_GRAVURES_ALBD.png"); ecrit(Image.fromarray(L), "CKP_GRAVURES_EMIS.png")
    tv = 1024; V = Image.new("RGB", (tv, tv), VOY["NOIR"]); d = ImageDraw.Draw(V); cc = {}
    for i, (n, c) in enumerate(VOY.items()): x, y = 72 * (i % 14), 72 * (i // 14); d.rectangle((x, y, x + 71, y + 71), fill=c); cc[n] = [x + 8, y + 8, x + 64, y + 64]
    x, y, h = 0, 80, 0; dv = 14.0; tot = sum((c["l"] * dv + 12) * (c["h"] * dv + 12) for c in cel.values()); dv = dv * min(1, math.sqrt(.75 * tv * (tv - 80) / max(tot, 1)))
    for n, c in sorted(cel.items(), key=lambda q: (-q[1]["h"], q[0])):
        w, hh = int(c["l"] * dv) + 12, int(c["h"] * dv) + 12
        if x + w > tv: x = 0; y += h; h = 0
        f = VOY[c["fond"]]; Q = Image.new("RGB", (w * S, hh * S), f); lignes = (c.get("texte") or "").split("\n"); ht = c.get("h_texte", 2.6)
        for i, t in enumerate(lignes):
            if t: m, gx, by, av = texte(t, ht, c.get("style", "gras"), dv); yy = ((len(lignes) - 1) / 2 - i) * ht * 1.4; Q.paste(VOY[c["couleur"]], (int(w * S / 2 + (gx - av / 2) * dv * S), int(hh * S / 2 - (yy + by) * dv * S - m.height)), m)
        V.paste(Q.resize((w, hh), Image.LANCZOS), (x, y)); cc[n] = [x + 6, y + 6, x + w - 6, y + hh - 6]; x += w; h = max(h, hh)
    ecrit(V, "CKP_VOYANTS_ALBD.png"); open(fp + ".neuf", "w", encoding="utf-8").write(json.dumps(dict(signature=sig, taille=taille, densite=dens, cases=plan, traits=T, cellules=cc, taille_voyants=tv), ensure_ascii=False)); os.replace(fp + ".neuf", fp); print("atlas des gravures : %d cases, %.1f px/mm, rempli a %.0f %% ; %d cellules de voyants" % (len(plan), dens, 100 * (y if False else max(p[1] + I[q][1].shape[0] for q, p in place.items()) if place else 0) / taille, len(cc)))


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[1] == "atlas":
    a = sys.argv[2:]; t = 4096
    if "--taille" in a: i = a.index("--taille"); t = int(a[i + 1]); a = a[:i] + a[i + 2:]
    _atlas(a[0], a[1:], t)
