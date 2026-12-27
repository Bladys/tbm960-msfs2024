# -*- coding: utf-8 -*-
"""Controle independant des glTF du moteur et du capot (numpy seul) : noeuds, identifiants, animations, articulations,
textures, poids de chaque niveau, cotes.       python verifier_export_moteur.py <dossier model>"""
import sys, os, json, math, re, ast
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import cotes
import verifier_export as V
from verifier_export import G, IN, dit

ICI = os.path.dirname(os.path.abspath(__file__))
CHEMIN_BOUCHON = next(ast.literal_eval(n.value) for n in ast.parse(open(os.path.join(ICI, "articulations.py"), encoding="utf-8").read()).body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "CHEMIN_BOUCHON")      # lu dans le texte : ce module demande mathutils, absent hors de Blender
MOTIFS = ("TBM960_TAMIS", "TBM960_GAUFRE")                  # materiaux a motif repete : leurs UV sortent du carre, c'est voulu

D = sys.argv[1]
ANIM = dict(MOTEUR=["MOTEUR_BOUCHON_HUILE"], CAPOT=["CAPOT_PORTE_D", "CAPOT_PORTE_G"])
# taille minimale d'affichage imposee par le nombre de sommets, documentation MSFS 2024 : sommets -> % de la hauteur d'ecran
OUVERTURE = 86.0                                            # portes du capot : angle mesure sur six images de la video
AXE = cotes.calage()                                        # axe incline de l'helice et du cone, repere des glTF (x a gauche, y en haut, z vers le nez)
COURBE = np.array([(0, 0), (2500, 1), (5000, 2), (30000, 12), (60000, 24), (150000, 60), (250000, 100), (500000, 141)], float)


def mur(s):
    return float(np.interp(s, COURBE[:, 0], COURBE[:, 1]))


def angle(R):
    """Angle et axe d'une rotation."""
    a = math.acos(np.clip((np.trace(R) - 1) / 2, -1, 1)); v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]); n = np.linalg.norm(v); return math.degrees(a), v / n if n > 1e-9 else v


def image(k):
    return k / 30.0


def distance(p, T):
    """Distance d'un point au plus proche des triangles T (n, 3, 3)."""
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; n = np.cross(b - a, c - a); nn = (n * n).sum(1); T, a, b, c, n, nn = T[nn > 1e-18], a[nn > 1e-18], b[nn > 1e-18], c[nn > 1e-18], n[nn > 1e-18], nn[nn > 1e-18]
    d = ((p - a) * n).sum(1); q = p - n * (d / nn)[:, None]; dedans = np.ones(len(a), bool); best = np.full(len(a), np.inf)
    for u, v in ((a, b), (b, c), (c, a)):
        dedans &= (np.cross(v - u, q - u) * n).sum(1) >= 0; t = np.clip(((p - u) * (v - u)).sum(1) / np.maximum(((v - u) ** 2).sum(1), 1e-18), 0, 1); best = np.minimum(best, np.linalg.norm(u + (v - u) * t[:, None] - p, axis=1))
    return float(np.where(dedans, np.abs(d) / np.sqrt(nn), best).min())


PIED = {}; BATI = None                                      # BATI : tubes blancs du bati-moteur, ou s'accrochent les barres des portes
for mod in ("MOTEUR", "CAPOT"):
    xml = open(os.path.join(D, "TBM960_%s.xml" % mod), encoding="utf-8").read(); L = [(float(a), b) for a, b in re.findall(r'minSize="([\d.]+)" ModelFile="([^"]+)"', xml)]; ref = None; avant = None
    dit(len(L) <= 7 and L[-1][0] == 0 and all(L[i][0] > L[i + 1][0] for i in range(len(L) - 1)), "TBM960_%s.xml : %d niveaux, seuils %s" % (mod, len(L), [a for a, _ in L]))
    for k, (seuil, f) in enumerate(L):
        g = G(os.path.join(D, f)); dernier = k == len(L) - 1; print(f); noms = [n["name"] for n in g.N]; ids = [n.get("extensions", {}).get("ASOBO_unique_id", {}).get("id") for n in g.N]
        dit(len(set(ids)) == len(ids) and None not in ids and ids == noms, "%d noeuds, identifiants uniques et egaux aux noms" % len(ids)); dit([noms[i] for i in g.j["scenes"][g.j["scene"]]["nodes"]] == ["TBM960_" + mod], "une seule racine TBM960_" + mod)
        A = g.j.get("animations", []); na = sorted(a["name"] for a in A); loin = dernier or (mod == "MOTEUR" and k >= len(L) - 2); dit(na == ([] if loin else ANIM[mod]), "animations : %s" % (na or "aucune (niveau lointain)"))
        if A:
            T = [float(g.acc(e["input"])[-1, 0]) for a in A for e in a["samplers"]]; dit(max(abs(t - 100 / 30) for t in T) < 1e-3, "duree %.3f s = 100 images a 30/s" % max(T))
        # textures : trois images par materiau, presentes avec leur .png.xml
        for m in g.j["materials"]:
            pb = m["pbrMetallicRoughness"]; q = [pb["baseColorTexture"]["index"], pb["metallicRoughnessTexture"]["index"], m["normalTexture"]["index"], m["occlusionTexture"]["index"]]; t = [g.j["images"][g.j["textures"][i]["source"]]["uri"] for i in q]
            bon = all(os.path.exists(os.path.join(D, u)) and os.path.exists(os.path.join(D, u + ".xml")) for u in t) and t[1] == t[3] and [u[-8:-4] for u in t[:3]] == ["ALBD", "COMP", "NORM"]
            am = m.get("alphaMode", "OPAQUE"); at = "MASK" if m["name"] == "TBM960_TAMIS" else "OPAQUE"; dit(bon and am == at and t[0].endswith(m["name"] + "_ALBD.png"), "materiau %-16s %s, 3 images et leurs .png.xml" % (m["name"], am + (" seuil %.2f, deux faces" % m["alphaCutoff"] if am == "MASK" else "")))
        # maillages
        som = tri = 0; bas = []; uvb = {}; nk = deg = 0; u16 = True; lourd = (0, "")
        for n in g.N:
            if "mesh" not in n: continue
            dit("translation" not in n and "rotation" not in n and "scale" not in n, "%-22s sans transformation propre" % n["name"]) if n["name"].endswith("_MESH") and k == 0 else None
            lourd = max(lourd, (sum(g.j["accessors"][p["attributes"]["POSITION"]]["count"] for p in g.j["meshes"][n["mesh"]]["primitives"]), n["name"]))
            for p in g.j["meshes"][n["mesh"]]["primitives"]:
                uvb.setdefault(g.j["materials"][p["material"]]["name"], []).append(g.acc(p["attributes"]["TEXCOORD_0"])); som += g.j["accessors"][p["attributes"]["POSITION"]]["count"]; tri += g.j["accessors"][p["indices"]]["count"] // 3; u16 &= g.j["accessors"][p["indices"]]["componentType"] == 5123
                no = g.acc(p["attributes"]["NORMAL"]).astype(float); nk += int((~np.isfinite(no).all(1) | (np.abs(np.linalg.norm(no, axis=1) - 1) > .02)).sum())
            v, ix, _ = g.sommets(n["name"]); bas.append((v.min(0) / IN, v.max(0) / IN)); t = v[ix]; deg += int((np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) < 1e-14).sum())
        if mod == "MOTEUR" and k == 0:
            BATI = np.vstack([v_[i_] for v_, i_, _ in (g.sommets(x) for x in noms if re.fullmatch(r"ENTOURAGE_STRUCTURE(_\d+)?", x))]) / IN
        lo, hi = np.min([b[0] for b in bas], 0), np.max([b[1] for b in bas], 0); w = mur(som)
        print("       %.2f sommet par triangle ; copie du puits de train : %d triangles" % (som / max(1, tri), sum(g.j["accessors"][p["indices"]]["count"] // 3 for n in g.N if n["name"].startswith("MOTEUR_PUITS") and "mesh" in n for p in g.j["meshes"][n["mesh"]]["primitives"])))
        print("       %d triangles, %d sommets ; boite x %.1f a %.1f, y %.1f a %.1f, z %.1f a %.1f pouces" % (tri, som, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
        dit(u16 and lourd[0] <= 65000, "indices sur 16 bits ; maillage le plus lourd : %s, %d sommets" % lourd[::-1]); dit(nk == 0 and deg == 0, "normales de longueur 1, triangles de surface nulle : %d" % deg)
        for motif, lo_, hi_, quoi in ((False, -.001, 1.001, "UV des atlas"), (True, -16, 16, "UV des motifs repetes")):
            b = [x for m_, l_ in uvb.items() if (m_ in MOTIFS) == motif for x in l_]
            if b: dit(min(x.min() for x in b) > lo_ and max(x.max() for x in b) < hi_, "%s entre %.2f et %.2f" % (quoi, min(x.min() for x in b), max(x.max() for x in b)))
        dit(seuil >= w - .01 or dernier or k == 0, "seuil %.0f %% de l'ecran ; plancher du simulateur pour %d sommets : %.1f %%" % (seuil, som, w))
        if avant: dit(tri < .56 * avant, "%.0f %% des triangles du niveau precedent" % (100 * tri / avant))
        avant = tri
        # memes noms d'un niveau a l'autre pour les noeuds animes
        an = sorted(x for x in noms if x in ("PORTE_G", "PORTE_D", "TIRANT_G", "TIRANT_D", "TIGE_G", "TIGE_D", "BOUCHON_HUILE", "ARBRE_HELICE")); ref = ref or an; print("       noeuds mobiles : %s" % an); dit(set(an) <= set(ref), "noeuds mobiles repris de LOD0")
        # articulations
        for c in ("G", "D"):
            if mod == "CAPOT" and "PORTE_" + c in g.id:
                i = g.id["PORTE_" + c]; M = [g.pose(image(q))[i] for q in (0, 4, 37, 70, 100)]; R = [m[:3, :3] for m in M]; a = [angle(r @ R[0].T) for r in R]; axe = a[3][1]
                dit(np.allclose(M[0], g.pose()[i], atol=1e-5) and a[1][0] < .1, "PORTE_%s fermee aux images 0 a 4, meme pose qu'au repos" % c); dit(abs(a[3][0] - OUVERTURE) < .1 and abs(a[4][0] - OUVERTURE) < .1, "PORTE_%s ouverte de %.2f deg a l'image 70, axe (%.3f %.3f %.3f), mi-course %.1f deg" % (c, a[3][0], *axe, a[2][0]))
                dit(max(np.linalg.norm(m[:3, 3] - M[0][:3, 3]) for m in M) < 1e-6, "PORTE_%s : charniere immobile" % c)
                v0, v1 = g.sommets("PORTE_%s_MESH" % c, 0)[0] / IN, g.sommets("PORTE_%s_MESH" % c, image(100))[0] / IN; s = 1 if c == "G" else -1; dit(v1[:, 1].min() > 12 and v1[:, 1].max() > 35 and (s * v1[:, 0]).min() > 0, "PORTE_%s : bas a y %.1f in fermee ; ouverte, elle occupe y %.1f a %.1f in et |x| %.1f a %.1f in, acces au moteur degage" % (c, v0[:, 1].min(), v1[:, 1].min(), v1[:, 1].max(), (s * v1[:, 0]).min(), (s * v1[:, 0]).max()))
                if "TIRANT_" + c in g.id:
                    j = g.id["TIRANT_" + c]; Rt = [np.linalg.inv(g.pose(image(q))[i][:3, :3]) @ g.pose(image(q))[j][:3, :3] for q in (0, 70, 100)]; b = [angle(r @ Rt[0].T)[0] for r in Rt]
                    t1 = g.sommets("TIGE_%s_MESH" % c, image(100))[0] / IN; bas_ = t1[t1[:, 1] < t1[:, 1].min() + .6]; d = min(distance(p, BATI) for p in bas_); PIED.setdefault(c, bas_.mean(0)); ec = np.linalg.norm(bas_.mean(0) - PIED[c])
                    dit(b[1] < .1 and b[2] > 20, "TIRANT_%s replie jusqu'a l'image 70, deplie de %.1f deg a l'image 100" % (c, b[2])); dit(d < .3 if k < 2 else ec < 1, ("TIGE_%s : crochet a %.2f in du tube du bati-moteur" % (c, d)) if k < 2 else ("TIGE_%s : crochet a %.2f in de sa place de LOD0" % (c, ec)))
        if "BOUCHON_HUILE" in g.id and "BOUCHON_HUILE_MESH" in g.id:
            fin = np.linalg.norm(np.sum([v for v, _ in CHEMIN_BOUCHON], 0))
            i = g.id["BOUCHON_HUILE"]; M = [g.pose(image(q))[i] for q in (0, 28, 98, 100)]; a = [angle(m[:3, :3] @ M[0][:3, :3].T)[0] for m in M]; d = [np.linalg.norm(m[:3, 3] - M[0][:3, 3]) / IN for m in M]; dit(abs(a[1] - 90) < .1 and d[1] < .01 and abs(d[2] - fin) < .01 and abs(d[3] - fin) < .01, "bouchon d'huile : quart de tour (%.1f deg), puis sortie de %.2f in par la porte gauche" % (a[1], d[2]))
            if k < len(L) - 3: dit("ATTACH_POINT_Oil_Dipstick" in g.id and g.par[g.id["ATTACH_POINT_Oil_Dipstick"]] == i, "point d'attache de la jauge sous le bouchon")
        if "ARBRE_HELICE" in g.id:
            M = g.pose()[g.id["ARBRE_HELICE"]]; dit(np.allclose(M[:3, 1], AXE[:3, 2], atol=1e-5) and np.allclose(M[:3, 3], AXE[:3, 3] * IN, atol=1e-6), "arbre d'helice : pivot et direction de l'axe incline de l'helice (%.2f deg a droite, %.2f vers le bas)" % (math.degrees(math.atan2(-M[0, 1], M[2, 1])), math.degrees(math.asin(-M[1, 1]))))
print("RESULTAT :", "tout est conforme" if V.ok else "au moins un controle a echoue"); sys.exit(0 if V.ok else 1)
