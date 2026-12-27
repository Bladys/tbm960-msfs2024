# -*- coding: utf-8 -*-
"""Quelle commande la souris prend-elle ? Contrôle hors jeu de toutes les zones de clic.

Mesuré dans le jeu le 24/12 (jeu/boite_clic.py) : la souris prend la boîte du maillage d'un nœud, dans sa position animée du moment, pas ses faces. Ici, chaque commande est regardée depuis plusieurs places, dans chacune
de ses positions, avec ses voisines dans chacune des leurs. On prend les points qu'on voit d'elle, et on cherche la première boîte rencontrée par la souris. Une commande cachée par les faces d'une autre pièce est normale ;
cachée par une boîte, c'est un défaut.

    python outils/boites.py [--sans-prises] [--seul SUP_014,SUP_016] [--detail]

Lit TBM960_COCKPIT.xml (nœud de chaque zone de clic), l'export du jour et prises.json. Écrit essai/boites.json."""
import argparse, collections, hashlib, json, os, sys, time
import numpy as np
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/") + "/"; sys.path[:0] = [ICI, ICI + "outils"]
import genere
from voit_ouvert import Gltf
COPIE = genere.COCKPIT + "integration/essai/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Cockpit/"
YEUX = {"œil du pilote": (.32, .566, -3.62), "œil de droite": (-.32, .566, -3.62)}
ALLIES = [{"SIE_016_01", "SIE_016_02", "SIE_023_01", "SIE_023_01_MASQUE"}, {"SIE_016_03", "SIE_016_04", "SIE_023_02", "SIE_023_02_MASQUE"}, {"CEN_033", "CEN_033_PETIT"}, {"CEN_037", "CEN_037_PETIT"}]      # font la même chose, ou boutons l'un sur l'autre : pas un défaut
MOBILE = .004                    # une pièce dont la boîte bouge de plus de 4 mm a plusieurs positions
NB = 24                          # points regardés sur chaque pièce
CACHES = {"SUP_014": "SUP_015", "SUP_033": "SUP_034", "GAU_016": "GAU_017", "GAU_038": "GAU_039", "CEN_040": "CEN_041", "CON_008": "CON_009", "DIS_001": "DIS_002"}      # sous un cache fermé, c'est le cache qui doit se cliquer


# ------------------------------------------------------------------ zones de clic du XML développé
def zones_de_clic(f=ICI + "TBM960_COCKPIT.xml"):
    """[(composant, nœud de la zone, nœud surligné)] ; gardé dans essai/cache, au nom de l'empreinte du fichier"""
    h = hashlib.md5(open(f, "rb").read()).hexdigest()[:16]; p = ICI + "essai/cache/clics_%s.json" % h
    if os.path.exists(p): return [tuple(x) for x in json.load(open(p, encoding="utf-8"))]
    import developpe
    out = developpe.charge(f)[2]; R = []
    def va(e, comp, noeud):
        if e.nom == "Component": comp, noeud = comp or e.att.get("ID"), e.att.get("Node") or noeud
        if e.nom == "MouseRect":
            s = [x for x in e.enf if x.nom == "HighlightNodeId"]; R.append((comp, noeud, (s[0].txt or "").strip() if s else "")); return
        for x in e.enf: va(x, comp, noeud)
    va(out, None, None); os.makedirs(ICI + "essai/cache", exist_ok=True); json.dump(R, open(p, "w", encoding="utf-8"), ensure_ascii=False); return R


def etat_usuel(quoi="CROISIERE"):
    """pour cent de chaque animation dans un vol ordinaire, d'après le simulateur : {animation: %}"""
    h = hashlib.md5(open(ICI + "TBM960_COCKPIT.xml", "rb").read() + quoi.encode()).hexdigest()[:16]; p = ICI + "essai/cache/etat_%s.json" % h
    if os.path.exists(p): return json.load(open(p, encoding="utf-8"))
    import simu as S, essais_systemes as E
    C, _ = S.charge(ICI + "TBM960_COCKPIT.xml"); v = S.Vol(C, **getattr(E, quoi)); v.attend(4.); R = {}
    for i, q in C.items():
        for a in q.anims:
            try: R[a[0]] = float(v.pct(i, a[0]))
            except Exception: pass
    json.dump(R, open(p, "w", encoding="utf-8")); return R


# ------------------------------------------------------------------ poste : triangles et boîtes dans une position donnée
class Poste:
    def __init__(s, dossier=None, prises=True, porte=False, xml=ICI + "TBM960_COCKPIT.xml"):
        s.g = Gltf(dossier or genere.export_du_jour() + "/model/"); g = s.g; s.usuel = etat_usuel(); s.anims = {a["name"]: sorted({c["target"]["node"] for c in a["channels"]}) for a in g.j.get("animations", [])}
        s.enfants = collections.defaultdict(list); [s.enfants[p].append(c) for c, p in g.pere.items()]
        P = json.load(open(ICI + "prises.json", encoding="utf-8"))["prises"] if prises and os.path.exists(ICI + "prises.json") else []; s.prises = {}
        for p in P: s.prises.setdefault(p["parent"], []).append(p)
        s.zones = []                                              # (composant, nom de la zone, nœud porteur, coins de la boîte dans le repère du porteur)
        s.maille = {}
        for i, n in enumerate(g.N):
            if "mesh" not in n or n["name"].endswith("_PRISE"): continue      # une prise est invisible : elle ne cache rien à l'œil
            L = []
            for q in g.j["meshes"][n["mesh"]]["primitives"]:
                X = g.vue(q["attributes"]["POSITION"])[:, :3].astype(float); I = g.vue(q["indices"])[:, 0].astype(int); e = q.get("extras", {}).get("ASOBO_primitive", {})
                if e: I = I[e.get("StartIndex", 0): e.get("StartIndex", 0) + 3 * e["PrimitiveCount"]] + e.get("BaseVertexIndex", 0)
                L.append(X[I])
            s.maille[i] = np.concatenate(L).reshape(-1, 3, 3)
        s.repos = {}
        for comp, n, sur in zones_de_clic(xml):
            if n is None: continue
            par = n.split("_PRISE")[0]; pr = [p for L in s.prises.values() for p in L if p["nom"] == n]
            if pr: s.zones.append((comp, n, g.nom[pr[0]["parent"]], s.coins_prise(pr[0]))); continue
            auto = s.prises.get(n, [])                            # prise décrite, mais XML pas encore refait : on essaie déjà la prise
            if auto and n in g.nom:
                for p in auto: s.zones.append((comp, p["nom"], g.nom[p["parent"]], s.coins_prise(p)))
                continue
            i = g.nom.get(n)
            if i is None or i not in s.maille: continue
            V = s.maille[i].reshape(-1, 3); a, b = V.min(0), V.max(0); s.zones.append((comp, n, i, (np.eye(4), a, b)))
        s.dehors = {}
        if porte: s.fuselage()
        s.famille = {}                                            # nœud -> composant cliquable dont il fait partie à l'œil (enfants sans zone de clic compris)
        cl = {}
        for c, n, i, _ in s.zones:
            if c not in s.dehors: cl.setdefault(i if "_PRISE" not in n else g.nom.get(n.split("_PRISE")[0], i), c)
        for i in range(len(g.N)):
            k = i
            while k is not None and k not in cl: k = g.pere.get(k)
            if k is not None: s.famille[i] = cl[k]
        s.cl = cl; s.noeud_de = {c: i for i, c in cl.items()}

    def fuselage(s, f=genere.COCKPIT + "../avion/projet/model/TBM960_FUSELAGE_LOD0.gltf", noms=("PORTE_PILOTE_MESH",)):
        """porte pilote du fuselage, fermée, en zone fixe (--porte). Laissée de côté d'ordinaire : ce calcul la voit couvrir 16 commandes de gauche, or le 24/12 dans le jeu GAU_001, 003, 012, 019, 021, 022 et 023 ont bien répondu, porte présente"""
        if not os.path.exists(f): return
        j = json.load(open(f, encoding="utf-8")); N = j["nodes"]; P = {c: i for i, n in enumerate(N) for c in n.get("children", [])}; s.dehors = {}
        for i, n in enumerate(N):
            if n.get("name") not in noms: continue
            A = [j["accessors"][q["attributes"]["POSITION"]] for q in j["meshes"][n["mesh"]]["primitives"]]; o = np.zeros(3); k = i
            while k is not None: o = o + np.array(N[k].get("translation", [0, 0, 0])); k = P.get(k)
            R = np.eye(4); R[:3, 3] = o; v = s.g.nom["COCKPIT_COQUE"]; s.dehors[n["name"]] = v; s.zones.append((n["name"], n["name"], v, (np.linalg.inv(s.monde_repos(v)) @ R, np.min([a["min"] for a in A], 0), np.max([a["max"] for a in A], 0))))

    def coins_prise(s, p):
        """boîte d'une prise : centre et taille dans les axes du modèle, depuis l'origine du parent au repos ; « rotation » facultative (x, y, z, w)"""
        c, t = np.array(p["centre_m"], float), np.array(p["taille_m"], float) / 2; M = s.monde_repos(s.g.nom[p["parent"]]); R = np.eye(4); q = p.get("rotation", [0, 0, 0, 1]); x, y, z, w = q
        R[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]; R[:3, 3] = M[:3, 3] + c
        return np.linalg.inv(M) @ R, -t, t                        # repère de la prise dans le repère du parent

    def monde_repos(s, i):
        if i not in s.repos: p = s.g.pose; s.g.pose = {}; s.repos[i] = s.g.monde(i); s.g.pose = p
        return s.repos[i]

    def canal(s, a):
        """courbes d'une animation, lues une seule fois : [(nœud, quoi, temps, valeurs)]"""
        s._c = getattr(s, "_c", {})
        if a not in s._c:
            L = []
            for x in s.g.j.get("animations", []):
                if x.get("name") == a: L += [(c["target"]["node"], c["target"]["path"], s.g.vue(x["samplers"][c["sampler"]]["input"])[:, 0].astype(float), s.g.vue(x["samplers"][c["sampler"]]["output"]).astype(float)) for c in x["channels"]]
            s._c[a] = L
        return s._c[a]

    def place(s, etat):
        """réglages des nœuds animés pour un état ; ceux de l'état usuel sont gardés"""
        if hasattr(s, "_pu"): s.g.pose = {n: dict(v) for n, v in s._pu.items()}; etat = {a: p for a, p in etat.items() if abs(p - s.usuel.get(a, 0.)) > 1e-9}
        else: s.g.pose = {}
        for a, p in etat.items():
            if a not in s.anims: continue
            for n, quoi, t, y in s.canal(a):
                k = np.array([np.interp(t[0] + (t[-1] - t[0]) * p / 100, t, y[:, j]) for j in range(y.shape[1])]); s.g.pose.setdefault(n, {})[quoi] = k / np.linalg.norm(k) if quoi == "rotation" else k

    def pose(s, etat):
        """matrices de tous les nœuds pour un état (seules les branches qui changent sont recalculées)"""
        g = s.g
        def va(i, P, M):
            M[i] = P @ g.local(i)
            for c in s.enfants[i]: va(c, M[i], M)
        if not hasattr(s, "_m0"):
            s.place(s.usuel); s._pu = s.g.pose; s._m0 = {}
            for i in range(len(g.N)):
                if i not in g.pere: va(i, np.eye(4), s._m0)
        cle = tuple(sorted((a, float(p)) for a, p in etat.items() if a in s.anims and abs(p - s.usuel.get(a, 0.)) > 1e-9)); s._mm = getattr(s, "_mm", {})
        if not cle: return s._m0
        if cle not in s._mm:
            if len(s._mm) > 600: s._mm.clear()
            s.place(etat); M = dict(s._m0)
            for i in sorted({n for a, _ in cle for n in s.anims[a]}): va(i, M[g.pere[i]] if i in g.pere else np.eye(4), M)
            s._mm[cle] = M
        return s._mm[cle]

    def descend(s, i):
        L = [i]
        for c in s.enfants[i]: L += s.descend(c)
        return L


def perce(T, o, d):
    """distances rayon -> triangle (rayons x triangles), infini si raté"""
    A, E1, E2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; S = o - A; Q = np.cross(S, E1); eq = (E2 * Q).sum(1); R = np.full((len(d), len(T)), np.inf)
    P = np.cross(d[:, None, :], E2[None]); det = (E1[None] * P).sum(2); ok = np.abs(det) > 1e-14; inv = np.where(ok, 1 / np.where(ok, det, 1), 0); u = (S[None] * P).sum(2) * inv; w = (d @ Q.T) * inv; t = eq[None] * inv; m = ok & (u >= -1e-6) & (w >= -1e-6) & (u + w <= 1 + 1e-6) & (t > 1e-4); R[m] = t[m]; return R


def entree(M, B, o, d):
    """distance à laquelle chaque rayon entre dans la boîte B (repère, mini, maxi) portée par la matrice M ; infini s'il la manque ou part de dedans"""
    I = np.linalg.inv(M @ B[0]); oo = I[:3, :3] @ o + I[:3, 3]; dd = d @ I[:3, :3].T; dd = np.where(np.abs(dd) < 1e-12, 1e-12, dd); a, b = (B[1] - oo) / dd, (B[2] - oo) / dd; e, s = np.minimum(a, b).max(1), np.maximum(a, b).min(1)
    return np.where((e <= s) & (e > 0), e, np.inf)


def cameras():
    f = COPIE + "common/config/cameras.cfg"; R = {}
    if not os.path.exists(f): return R
    t = z = None; P = {}
    for l in open(f, encoding="utf-8", errors="replace"):
        k, _, v = l.partition("="); k = k.strip()
        if k == "Title": t = v.strip().strip('"'); P = {}
        elif k in ("InitialXyz", "InitialPbh", "InitialZoom"):
            P[k] = [float(x) for x in v.split(";")[0].split(",") if x.strip()]
            if t and t.startswith("INSTRUMENT_") and len(P.get("InitialXyz", [])) == 3 and "InitialPbh" in P and "InitialZoom" in P:
                x, p, z = P["InitialXyz"], np.radians(P["InitialPbh"]), P["InitialZoom"][0]; C = np.array([.32 - x[0], .566 + x[1], -3.62 + x[2]]); R[t[11:].lower().replace("_", " ")] = (C, np.array([-np.sin(p[2]) * np.cos(p[0]), np.sin(p[0]), np.cos(p[2]) * np.cos(p[0])]), 49. * .35 / z)
    return R


def vues_de(P, cams):
    """places d'où l'on regarde une pièce de centre P : les deux yeux, les vues d'instrument où elle est à l'écran, deux vues rapprochées (35 cm)"""
    V = {k: np.array(v) for k, v in YEUX.items()}
    for k, (C, f, fov) in cams.items():
        d = P - C; r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f); z = d @ f; h = np.tan(np.radians(fov) / 2)
        if .06 < z < .9 and abs(d @ u) < h * z and abs(d @ r) < 1.78 * h * z: V["vue " + k] = C
    for k, but in (("près, vers le pilote", (.32, .566, -3.62)), ("près, vers le milieu", (0., .42, -3.62))):
        d = np.array(but) - P; V[k] = P + .35 * d / np.linalg.norm(d)
    return V


# ------------------------------------------------------------------ contrôle
class Controle:
    def __init__(s, poste, graine=5):
        s.p = p = poste; s.al = np.random.default_rng(graine); s.M0 = p.pose(p.usuel); s.T0, s.F0, s.N0 = [], [], []
        for i, m in p.maille.items():
            nom = p.g.N[i]["name"]
            if "COLLISION" in nom or nom.startswith("COCKPIT_OCCULTEUR"): continue
            M = s.M0[i]; s.T0.append(m @ M[:3, :3].T + M[:3, 3]); s.N0 += [i] * len(m)
        s.T0 = np.concatenate(s.T0); s.N0 = np.array(s.N0); s.c0 = s.T0.mean(1); s.r0 = np.linalg.norm(s.T0 - s.c0[:, None], axis=2).max(1); s.cams = cameras(); s.comps = [z[0] for z in p.zones if z[0] not in p.dehors]; s.deux = deux_positions()

    def positions(s, c):
        """positions à essayer pour une commande : liste de {animation: %} ; la première est l'usuelle"""
        p = s.p; i = p.noeud_de[c]; A = [a for a, L in p.anims.items() if i in L and "COURSE_ENTIERE" not in a]; L = [{}]
        for a in A:
            B = [z for z in p.zones if z[0] == c][0]; K = np.array([[x, y, w, 1] for x in (B[3][1][0], B[3][2][0]) for y in (B[3][1][1], B[3][2][1]) for w in (B[3][1][2], B[3][2][2])]); W = []
            for q in (0, 50, 100): M = p.pose({**p.usuel, a: q}); W.append((K @ (M[B[2]] @ B[3][0]).T)[:, :3])
            if max(np.abs(W[1] - W[0]).max(), np.abs(W[2] - W[0]).max()) < MOBILE: continue
            u = p.usuel.get(a, 0.); L += [{a: q} for q in ((0, 100) if len(A) > 1 or c in s.deux else (0, 50, 100)) if abs(q - u) > 4]
        return L

    def points(s, i, M):
        """points tirés au hasard sur la partie visible de la commande (nœud et enfants sans zone à eux)"""
        p = s.p; c = p.famille[i]; L = [k for k in p.descend(i) if k in p.maille and p.famille.get(k) == c]; T = np.concatenate([p.maille[k] @ M[k][:3, :3].T + M[k][:3, 3] for k in L]); a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); al = np.random.default_rng(i)
        j = al.choice(len(T), NB * 3, p=a / a.sum()); r = al.random((NB * 3, 2)); r = np.where(r.sum(1, keepdims=True) > 1, 1 - r, r); return T[j, 0] + r[:, :1] * (T[j, 1] - T[j, 0]) + r[:, 1:] * (T[j, 2] - T[j, 0]), T, L

    def triangles(s, noeuds, M):
        L = [s.p.maille[k] @ M[k][:3, :3].T + M[k][:3, 3] for k in noeuds if k in s.p.maille]; return np.concatenate(L) if L else np.zeros((0, 3, 3))

    def lignes(s, L, M):
        """repères inverses et coins des zones de numéro L : de quoi calculer d'un coup l'entrée de chaque rayon dans chaque boîte"""
        Z = [s.p.zones[k] for k in L]; I = np.linalg.inv(np.array([M[z[2]] @ z[3][0] for z in Z])); return I, np.array([z[3][1] for z in Z]), np.array([z[3][2] for z in Z])

    @staticmethod
    def entrees(B, o, d):
        """zones x rayons : distance d'entrée, infini si raté ou si l'œil est dedans"""
        I, lo, hi = B; oo = (I[:, :3, :3] @ o + I[:, :3, 3])[:, None]; dd = np.einsum("nj,zij->zni", d, I[:, :3, :3]); dd = np.where(np.abs(dd) < 1e-12, 1e-12, dd); a, b = (lo[:, None] - oo) / dd, (hi[:, None] - oo) / dd; e, x = np.minimum(a, b).max(2), np.maximum(a, b).min(2); return np.where((e <= x) & (e > 0), e, np.inf)

    def regarde(s, c, vues=None, seuls=None, voisins=True):
        """toutes les positions de la commande c, toutes les vues, toutes les positions des voisines"""
        p = s.p; i = p.noeud_de[c]; moi = p.descend(i); R = []; Z = p.zones; noms = np.array([z[0] for z in Z]); a_moi = np.where(noms == c)[0]; reste = np.where(noms != c)[0]
        if not hasattr(s, "B0"): s.B0 = s.lignes(range(len(Z)), s.M0)
        if not hasattr(s, "balaye"): s.env()
        pos_c = s.pos(c); porte = [k for k, z in enumerate(Z) if z[2] in set(moi)]
        for pc in pos_c:
            M = p.pose({**p.usuel, **pc}); X, Tc, Lc = s.points(i, M); centre = X.mean(0); B = [x.copy() for x in s.B0]
            if porte:
                for x, y in zip(B, s.lignes(porte, M)): x[porte] = y
            for nv, o in (vues(centre) if vues else vues_de(centre, s.cams)).items():
                d = X - o; l = np.linalg.norm(d, axis=1); d = d / l[:, None]; axe = d.mean(0) / np.linalg.norm(d.mean(0)); ang = np.arccos(np.clip(d @ axe, -1, 1)).max()
                # points que la pièce ne se cache pas à elle-même, puis NB au plus
                t = np.min(perce(Tc, o, d), axis=1); q = np.where(t > l - 6e-4)[0]
                if len(q) < 4: continue
                q = q[:NB]; d, l = d[q], l[q]; tan = np.tan(min(ang, 1.4))
                ce = s.c0 - o; z = ce @ axe; m = (z + s.r0 > 0) & (z - s.r0 < l.max()); k = np.where(m)[0]; per = np.linalg.norm(ce[k] - z[k, None] * axe, axis=1); k = k[per - s.r0[k] <= tan * (z[k] + s.r0[k]) + .001]; k = k[~np.isin(s.N0[k], moi)]
                H = {}                                            # nœud -> distance du premier triangle, rayon par rayon
                if len(k):
                    n = s.N0[k]; ordre = np.argsort(n, kind="stable"); k, n = k[ordre], n[ordre]; t = perce(s.T0[k], o, d); deb = np.flatnonzero(np.r_[True, n[1:] != n[:-1]]); T = np.minimum.reduceat(t, deb, axis=1); H = {int(n[b]): T[:, j] for j, b in enumerate(deb) if (T[:, j] < l).any()}
                E = s.entrees(B, o, d); mien = E[a_moi].min(0)
                def juge(nom, Hh, Ee):
                    vu = np.ones(len(d), bool)
                    for t in Hh.values(): vu &= t > l - 6e-4
                    if vu.sum() < 4: return None
                    W = Ee[reste][:, vu]; j = W.argmin(0); w = W.min(0); pris = w < mien[vu] - 1e-6; Y = d[vu]; im = int(np.linalg.norm(Y - Y.mean(0), axis=1).argmin()); qui = noms[reste][j]
                    if getattr(s, "brut", None) is not None: s.brut.append(dict(c=c, voisine=nom, position=pc, vue=nv, o=o, d=Y, mien=mien[vu], autres={v: Ee[noms == v][:, vu].min(0) for v in set(noms[reste][np.isfinite(W).any(1)])}, im=im))
                    k = CACHES.get(p.g.N[i]["name"]); q = (nom or {}).get(p.famille[p.g.nom[k]], {}).get(k, p.usuel.get(k, 0.)) if k else 100
                    return dict(commande=c, sous_cache=q < 50, position=pc, vue=nv, voisine=nom, visibles=int(vu.sum()), part=round(1 - float(pris.mean()), 3), repond=round(float((np.isfinite(mien[vu]) & ~pris).mean()), 3), au_centre=bool(np.isfinite(mien[vu][im]) and not pris[im]), centre=None if not pris[im] else str(qui[im]), voleurs=dict(collections.Counter(str(v) for v, x in zip(qui, pris) if x)))
                r = juge(None, H, E)
                if r: R.append(r)
                if not voisins: continue
                # voisines mobiles dont la boîte balayée passe entre l'œil et la commande
                En = s.entrees(s.balaye, o, d); proches = {s.qui[k] for k in np.where((En < l[None]).any(1))[0]}
                for v in sorted(proches):
                    if v == c or (seuls and v not in seuls): continue
                    dv = set(p.descend(p.noeud_de[v]))
                    if i in dv: continue                          # la commande est portée par sa voisine : elles bougent ensemble (traité avec les positions de la commande)
                    porte_v = p.noeud_de[v] in moi      # la voisine est portée par la commande : elle suit sa position
                    base = {a: t for a, t in H.items() if a not in dv}
                    for zv, (I, lo, hi), tv, ctr, ray in s.voisine(v, pc if porte_v else {}):
                        Ev = s.entrees((I, lo, hi), o, d) if len(zv) else np.zeros((0, len(d))); g = ctr - o; zz = g @ axe; ok = np.where((zz + ray > 0) & (zz - ray < l.max()))[0]; h = None
                        if len(ok): ok = ok[np.linalg.norm(g[ok] - zz[ok, None] * axe, axis=1) - ray[ok] <= tan * (zz[ok] + ray[ok]) + .001]
                        if len(ok): h = np.min(perce(tv[ok], o, d), axis=1)
                        if (h is None or not (h < l).any()) and len(base) == len(H) and not (Ev < l).any() and not (E[zv] < l).any(): continue      # dans cette position, elle ne change rien à ce qu'on voit
                        Hh = dict(base); Ee = E.copy(); Ee[zv] = Ev
                        if h is not None: Hh[-1] = h
                        r = juge({v: s.pos(v)[1:][s.rang]}, Hh, Ee)
                        if r: R.append(r)
        return R

    def voisine(s, v, pc):
        """positions d'une voisine, une par une : ses zones, leurs repères, ses triangles posés ; gardées quand elle ne dépend pas de la commande regardée"""
        s._v = getattr(s, "_v", {}); p = s.p; dv = p.descend(p.noeud_de[v]); L = s.pos(v)[1:]
        for k, pv in enumerate(L):
            cle = (v, k, tuple(sorted(pc.items())))
            if cle not in s._v:
                Mv = p.pose({**p.usuel, **pc, **pv}); zv = [n for n, z in enumerate(p.zones) if z[2] in dv]; tv = s.triangles(dv, Mv); ctr = tv.mean(1) if len(tv) else np.zeros((0, 3)); s._v[cle] = (zv, s.lignes(zv, Mv) if zv else (None,) * 3, tv, ctr, np.linalg.norm(tv - ctr[:, None], axis=2).max(1) if len(tv) else np.zeros(0))
            s.rang = k; yield s._v[cle]

    def env(s):
        """boîte balayée par chaque zone de clic qui bouge, toutes positions réunies"""
        p = s.p; A, B, s.qui = [], [], []; h = hashlib.md5(open(ICI + "TBM960_COCKPIT.xml", "rb").read() + p.g.b + json.dumps(p.g.N).encode() + json.dumps([[z[0], z[1], z[2], [x.tolist() for x in z[3]]] for z in p.zones]).encode()).hexdigest()[:16]; s.cle = h; cache = ICI + "essai/cache/positions_%s.json" % h
        if os.path.exists(cache): j = json.load(open(cache, encoding="utf-8")); s._pos, s.qui, A, B = j["pos"], j["qui"], np.array(j["a"]), np.array(j["b"]); s.balaye = (np.repeat(np.eye(4)[None], len(A), 0), A, B); return
        for z in p.zones:
            if z[0] in p.dehors or len(s.pos(z[0])) < 2: continue
            K = np.array([[x, y, w, 1] for x in (z[3][1][0], z[3][2][0]) for y in (z[3][1][1], z[3][2][1]) for w in (z[3][1][2], z[3][2][2])]); L = [(K @ (p.pose({**p.usuel, **q})[z[2]] @ z[3][0]).T)[:, :3] for q in s.pos(z[0])]; A.append(np.min([x.min(0) for x in L], 0) - .002); B.append(np.max([x.max(0) for x in L], 0) + .002); s.qui.append(z[0])
        s.balaye = (np.repeat(np.eye(4)[None], len(A), 0), np.array(A), np.array(B)); json.dump(dict(pos=s._pos, qui=s.qui, a=np.array(A).tolist(), b=np.array(B).tolist()), open(cache, "w", encoding="utf-8"))

    def pos(s, v):
        if not hasattr(s, "_pos"): s._pos = {}
        if v not in s._pos: s._pos[v] = s.positions(v)
        return s._pos[v]


def deux_positions():
    """commandes à deux positions : leur mi-course n'est qu'un passage"""
    return {e["composant"] for e in json.load(open(ICI + "commandes.json", encoding="utf-8"))["commandes"] if e.get("composant") and (len(e.get("positions") or {}) == 2 or "Toggle" in (e.get("gabarit") or ""))}


def resume(R, nom, seuil=.5):
    """conflits groupés : (commande, voleur) -> regards. Laissés de côté : ce qu'un cache fermé ou la barre de coupure baissée recouvre, et les pièces alliées"""
    G = {}; allie = lambda a, b: any(nom[a] in g and nom[b] in g for g in ALLIES)
    for r in R: r["voleurs"] = {v: n for v, n in r["voleurs"].items() if not allie(r["commande"], v)}; r["centre"] = None if r["centre"] and allie(r["commande"], r["centre"]) else r["centre"]; r["part"] = 1 - sum(r["voleurs"].values()) / r["visibles"]
    R = [r for r in R if not ((r["voisine"] or {}).get("BARRE_SECOURS", {}).get("SUP_011", 0) > 50 and r["commande"] in ("SOURCE", "GENERATRICE", "ENGINE_MODE"))]
    for r in R:
        if r["centre"] is None and r["part"] >= seuil or r.get("sous_cache"): continue
        for v in ([r["centre"]] if r["centre"] else [max(r["voleurs"], key=r["voleurs"].get)]): G.setdefault((r["commande"], v), []).append(r)
    return G


def principal():
    a = argparse.ArgumentParser(); a.add_argument("--sans-prises", action="store_true"); a.add_argument("--seul", default=""); a.add_argument("--porte", action="store_true"); a.add_argument("--xml", default=ICI + "TBM960_COCKPIT.xml"); a.add_argument("--export", default="", help="dossier d'export ; par défaut le plus récent"); a.add_argument("--duree", type=float, default=1e9, help="s'arrête après tant de secondes ; relancer pour continuer"); a.add_argument("--sortie", default="essai/boites.json"); a = a.parse_args(); t = time.time()
    p = Poste(a.export and a.export.rstrip("/") + "/model/", prises=not a.sans_prises, porte=a.porte, xml=a.xml); c = Controle(p); L = [x for x in dict.fromkeys(c.comps) if x in p.noeud_de]; seul = set(a.seul.split(",")) - {""}
    nom = {**{x: x for x in p.dehors}, **{x: p.g.N[p.noeud_de[x]]["name"] for x in L}}; L = [x for x in L if not seul or x in seul or nom[x] in seul]; R = []; print("%d zones de clic, %d prises, export %s" % (len(p.zones), sum(map(len, p.prises.values())), p.g.j.get("asset", {}).get("generator", ""))); sys.stdout.flush()
    c.B0 = c.lignes(range(len(p.zones)), c.M0); c.env(); f = ICI + "essai/cache/regards_%s.json" % c.cle; F = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}      # déjà faits, au nom de l'export, du XML et des prises
    def garde(): json.dump(F, open(f + ".neuf", "w", encoding="utf-8"), ensure_ascii=False); os.replace(f + ".neuf", f)
    for k, x in enumerate(L):
        if x not in F:
            if time.time() - t > a.duree: garde(); print("pause : %d commandes sur %d, %.0f s" % (sum(y in F for y in L), len(L), time.time() - t)); return 2
            F[x] = c.regarde(x)
        R += F[x]
    garde()
    G = resume(R, nom); D = collections.defaultdict(list)
    for (x, v), l in G.items(): D[v].append((x, l))
    vus = {r["commande"] for r in R}
    json.dump(dict(date=time.strftime("%d/%m/%Y %H:%M"), jamais_vues=sorted(nom[x] for x in L if x not in vus), noeuds=nom, resultats=R), open(ICI + a.sortie, "w", encoding="utf-8"), ensure_ascii=False)
    print("%d situations, %d commandes vues sur %d, %.0f s" % (len(R), len(vus), len(L), time.time() - t)); print("jamais vues :", ", ".join(sorted(nom[x] for x in L if x not in vus)) or "aucune")
    print("commandes gênantes : %d" % len(D))
    for v, l in sorted(D.items(), key=lambda x: -len(x[1])):
        print("== %s (%s) prend %d commandes" % (nom[v], v, len(l)))
        for x, r in sorted(l, key=lambda y: -len(y[1])): print("     %-10s %-22s %3d situations ; au pire %3.0f %% de bon ; %s" % (nom[x], x, len(r), 100 * min(y["part"] for y in r), " | ".join(sorted({y["vue"] for y in r}))[:110]))
    # commandes à prise : ce qui répond vraiment, toutes vues et positions
    T = collections.defaultdict(list); [T[r["commande"]].append(r) for r in R if any(z[0] == r["commande"] and "_PRISE" in z[1] for z in p.zones)]
    for x, l in sorted(T.items()): print("prise %-18s répond sur %3.0f %% de ce qu'on voit d'elle ; au centre %3.0f %% des regards ; vue la plus mauvaise : %s, %.0f %%" % (nom[x], 100 * np.mean([r["repond"] for r in l]), 100 * np.mean([r["au_centre"] for r in l]), min(l, key=lambda r: r["repond"])["vue"], 100 * min(r["repond"] for r in l)))
    return 1 if D else 0


if __name__ == "__main__": sys.exit(principal())
