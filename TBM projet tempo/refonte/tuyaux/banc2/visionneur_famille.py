# -*- coding: utf-8 -*-
"""Extrait pour le visionneur une famille de l'atelier commun (groupe de parc : gpu ; ailes et train principal : aile), depuis son fichier maitre.
FAMILLE=<famille> blender --background --python visionneur_famille.py -- <dossier commun de l'atelier> <projet> <travail> [fichier .blend]
Ecrit <travail>/famille_<nom>.npz et .json, relus par visionneur_donnees.py. Positions dans le repere de la famille ; « base » : matrice vers le repere de l'avion.

Aile droite : une piece symetrique ne garde pas de maillage, elle renvoie a celle de gauche (« mi ») ; les etiquettes et les pieces d'un seul cote ont le leur."""
import sys, os, json, re
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[sys.argv.index("--") + 1:]; COMMUN, PROJET, TRAVAIL = A[:3]
sys.path.insert(0, ICI); from vis_maille import Sac      # avant l'atelier : ses fichiers portent parfois le meme nom
sys.path.insert(0, COMMUN); import chemin
import bpy
import numpy as np
from mathutils import Matrix
import famille as FA, mouvement as K, articulation as AF, finitions as FI, msfs

NOM = FA.NOM; FICHIER = A[3] if len(A) > 3 else os.path.join(PROJET, getattr(FA, "FICHIER", FA.COLLECTION + ".blend")); msfs.active(); bpy.ops.wm.open_mainfile(filepath=FICHIER); bpy.context.scene.frame_set(0); bpy.context.view_layer.update()
IN = .0254; VERS_H = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]]) @ np.diag([1 / IN, 1 / IN, 1 / IN, 1]); COTES = tuple(getattr(FA, "COTES", ("",))); S_ = np.diag([-1.0, 1, 1, 1])
SOURCES = {"O": "documents officiels", "M": "relevé sur photos", "R": "recherche documentaire", "P": "photos de TBM 960", "V": "vidéos", "D": "dessins officiels", "N": "normes de la prise", "C": "pièces réelles de TBM", "A": "tes planches"} if NOM != "gpu" else {"A": "tes planches du GPU TBM Series", "P": "tes planches du GPU TBM Series", "N": "normes des prises d'avion", "R": "groupes de parc réels", "O": "manuel du TBM 960", "M": "tes planches du GPU TBM Series", "V": "photos et vidéos"}
if NOM == "cales": SOURCES = {"M": "photo du fabricant", "D": "fiche du fabricant", "P": "photos de TBM 960"}


def source(r):
    l = list(dict.fromkeys(SOURCES[k] for k in re.findall(r"\[(\w+)\]", r) if k in SOURCES)); t = " et ".join([", ".join(l[:-1]), l[-1]] if len(l) > 1 else l); e = "[E]" in r
    return (t[0].upper() + t[1:] + (" ; en partie estimé" if e else "")) if l else "Forme estimée"


def teinte(l, fin):
    """couleur 0 a 255 (sRGB) d'une glace ou d'une lampe, puis sa force : opacite de la glace, ou 0 a 1 pour une lampe selon sa luminance."""
    G, L = getattr(FA, "GLACES", {}), getattr(FA, "LUMIERES", {}); _, c, k = (G.get(fin) or (0, (.90, .92, .94), .14)) if l == "V" else (L.get(fin) or L.get("L") or (0, (.95, .93, .88), 8000.0))
    s = lambda x: 12.92 * x if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055; return [int(round(255 * s(min(1.0, float(x))))) for x in c] + [round(float(k) if l == "V" else min(1.0, .35 + .13 * np.log10(max(k, 1))), 3)]


r4 = lambda v: [round(float(x), 4) for x in v]; os_ = lambda n: "%s:%s" % (NOM, n or ""); sac = Sac(); art = {os_(""): dict(fixe=[round(float(x), 7) for x in np.asarray(getattr(K.COTES, "VERS_AVION", np.eye(4)), float).T.ravel()], parent=None)}


def pose_q(M, p, der):
    q = Matrix(np.asarray(M)[:3, :3].tolist()).to_quaternion(); q = -q if der is not None and der.dot(q) < 0 else q; d = (np.asarray(M) @ np.r_[p, 1])[:3] - p; return q, [round(float(v), 5) for v in (q.x, q.y, q.z, q.w, *d)]


def echant(c):
    n = AF.ANIMS[c][1]; pas = 5 if c in AF.GOUV else max(1, n // 60); return sorted(set(range(0, n + 1, pas)) | {n})


for n, d in AF.NOEUDS.items():
    c = d["cle"]; p = np.array(d["origine"], float); L = []; der = None; I = echant(c)
    for i in I: der, l = pose_q(AF.relatif(d["groupe"], **{c: AF.valeur(c, i)}), p, der); L += l
    art[os_(n)] = dict(p=r4(p), parent=os_(d["parent"]), v="%s_%s" % (NOM, c), s=[round(i / AF.ANIMS[c][1], 5) for i in I], q=L)
if NOM == "gpu":                                                                  # cable pendu entre le chariot et la prise, comme dans le jeu (cable_suspendu.py) ; le fichier Blender garde le cable pose au sol
    import cable_suspendu as CS
    S_CABLE = [round(float(v), 5) for v in CS.V]; assert S_CABLE[0] == 0 and S_CABLE[-1] == 1; a = art[os_("FICHE")]; p = np.array(AF.NOEUDS["FICHE"]["origine"], float); L = []; der = None
    for M in CS.FI: der, l = pose_q(M @ CS.C._FS, p, der); L += l
    a.update(s=S_CABLE, q=L)
    P = [o for o in bpy.data.objects if o.type == "MESH" and o.get("os") == "CABLE_FIXE" and len(o.data.polygons)]; X, N, U = [], [], []; assert P
    for k, o in enumerate(P):
        me = o.data; me.calc_loop_triangles(); T = np.zeros(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get("loops", T); M = VERS_H @ np.array(o.matrix_world); R = M[:3, :3] / np.cbrt(abs(np.linalg.det(M[:3, :3])))
        c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); vi = np.zeros(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", vi); nr = np.zeros(len(me.loops) * 3); me.corner_normals.foreach_get("vector", nr); uv = np.zeros(len(me.loops) * 2); me.uv_layers.active.data.foreach_get("uv", uv)
        X.append((c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])[vi[T]]); N.append((nr.reshape(-1, 3) @ R.T)[T]); U.append(uv.reshape(-1, 2)[T] + (10.0 * k, 0))
    X, N, U = np.vstack(X), np.vstack(N), np.vstack(U); X, N, U, I, c1, c2 = CS.raccourcit(X, N, U, np.arange(len(X)).reshape(-1, 3)); qui = np.floor(U[I[:, 0], 0] / 10 + .05).astype(int)      # 10 k ajoute a l'image : numero de l'objet
    for k, o in enumerate(P):
        F = I[qui == k]; assert len(F), o.name; v, F = np.unique(F, return_inverse=True); F = F.reshape(-1, 3); M = np.linalg.inv(VERS_H @ np.array(o.matrix_world)); R = M[:3, :3] / np.cbrt(abs(np.linalg.det(M[:3, :3]))); me = bpy.data.meshes.new(o.name + "_PENDU")
        me.from_pydata((X[v] @ M[:3, :3].T + M[:3, 3]).tolist(), [], F.tolist()); me.uv_layers.new(name="UVMap").data.foreach_set("uv", (U[v] - (10.0 * k, 0))[F.ravel()].ravel()); me.normals_split_custom_set((N[v] @ R.T)[F.ravel()].tolist()); o.data = me
    print("cable pendu : partie fixe coupee de %.1f a %.1f pouces, %d objets, %d triangles" % (c1, c2, len(P), len(I)))
OBJ = [o for o in bpy.data.objects if o.type == "MESH" and len(o.data.polygons) and "atlas" in o]; cote = lambda o: o["cote"] if len(COTES) == 2 else ""; H = lambda o: VERS_H @ np.array(o.matrix_world)
def base(o): return re.sub("_[GD]$", "", o.name) if len(COTES) == 2 else o.name


POIDS = {}
for g, d in AF.ETIRES.items():                                                    # cable etire : une table par bout
    P = [o for o in OBJ if o["os"] == g]
    if not P: continue
    s_ = -1 if cote(P[0]) == "d" else 1; P = [o for o in P if cote(o) == cote(P[0])]; V = np.vstack([np.array([v.co for v in o.data.vertices]) @ H(o)[:3, :3].T + H(o)[:3, 3] for o in P]) * (s_, 1, 1); u = AF.axe_etire(g); m = V.mean(0); s = (V - m) @ u; pA, pB = m + s.min() * u, m + s.max() * u; c = d["cle"]; I = echant(c); T = [[], []]; der = [None, None]
    for i in I:
        for k, (B, p) in enumerate(zip(AF.bouts(g, AF.valeur(c, i), pA, pB), (pA, pB))): der[k], l = pose_q(B, p, der[k]); T[k] += l
    for k, p in ((0, pA), (1, pB)): art[os_("CABLE_" + g) + ("_A" if k == 0 else "")] = dict(p=r4(p), parent=os_(d["parent"]), v="%s_%s" % (NOM, c), s=[round(i / AF.ANIMS[c][1], 5) for i in I], q=T[k])
    POIDS[g] = lambda Q, pA=pA, u=u, L_=float(np.linalg.norm(pB - pA)): (Q - pA) @ u / L_
for g, ch in K.CHAINES.items():                                                   # cable souple : une table par os
    if not any(o["os"] == g for o in OBJ): continue
    R0 = np.asarray(ch["repos"], float); inv = np.linalg.inv(R0); n = len(R0); c = ch["cle"]; I = sorted(set(range(0, AF.ANIMS[c][1] + 1, max(1, AF.ANIMS[c][1] // 100))) | {AF.ANIMS[c][1]}); T = [[] for _ in range(n)]; der = [None] * n
    ETATS = CS.OS if NOM == "gpu" else [np.asarray(ch["poses"](AF.valeur(c, i)), float) for i in I]
    for E in ETATS:
        for k, B in enumerate(np.asarray(E, float) @ inv): der[k], l = pose_q(B, R0[k, :3, 3], der[k]); T[k] += l
    art[os_("CHAINE_" + g)] = dict(os=[dict(p=r4(R0[k, :3, 3]), q=T[k]) for k in range(n)], parent=os_(AF.PORTEUR.get(ch["parent"]) if ch.get("parent") else None), v="%s_%s" % (NOM, c), s=S_CABLE if NOM == "gpu" else [round(i / AF.ANIMS[c][1], 5) for i in I])
    POIDS[g] = lambda Q, g=g, n=n: K.poids(g, Q) @ np.arange(n) / (n - 1)
PLACES = FA.PLACES_VISIONNEUR() if hasattr(FA, "PLACES_VISIONNEUR") else ()         # famille posee a plusieurs endroits de l'avion (cales de roue) : chaque jeu a son maillage, deja a sa place, et suit un noeud de l'avion
for cle, filtre, M, groupe, parent, c in PLACES:
    art[os_(cle)] = dict(p=[0, 0, 0], parent=parent, v=NOM, s=[0, 1], q=[0, 0, 0, 1, 0, 0, 0] * 2); M = np.asarray(M, float)
    for o in sorted((o for o in OBJ if filtre(o.name, o)), key=lambda o: (o["atlas"], o.name)):
        l = o["atlas"]; d = dict(n=o.name + "_" + cle, l=o["libelle"], r=source(o["ref"]), g=groupe, os=os_(cle), e=[round(float(x), 2) for x in M[:3, :3] @ np.array(o["eclate"], float)], pale=0, c=0, a=NOM + l, f=[] if l == "E" else [FI.F[k][7] for k in o["finitions"].split("|") if k in FI.F])
        if c == "d": d["d"] = d["pr"] = 1
        sac.ajoute(o, M @ H(o), d, 1.0, 0.0)
if PLACES: OBJ = []
CACHES = getattr(FA, "CACHES", {}); GROUPE = getattr(FA, "GROUPE_VISIONNEUR", lambda n, o: NOM.upper()); rang = {}
for o in sorted(OBJ, key=lambda o: (cote(o) == "d", o["atlas"], o.name)):
    g, l, c = o["os"], o["atlas"], cote(o); b = base(o); n = "CHAINE_" + g if g in K.CHAINES else "CABLE_" + g if g in AF.ETIRES else AF.PORTEUR.get(g)
    d = dict(n=o.name, l=o["libelle"], r=source(o["ref"]), g=GROUPE(b, o), os=os_(n), e=[round(float(x), 2) for x in o["eclate"]], pale=0, c=0, a=NOM + l, f=[] if l == "E" else [FI.F[k][7] for k in o["finitions"].split("|") if k in FI.F])
    if l in "VL": d["a"] = "V" if l == "V" else "Z"; d["te"] = teinte(l, o["finitions"].split("|")[0])
    if b.startswith(tuple(getattr(FA, "PEAUX_VISIONNEUR", ("\0",)))) or g in getattr(FA, "GROUPES_PEAUX", ()): d["px"] = 1       # tole que la page sait retirer
    if g in CACHES: d["h"] = g                                                    # groupe montre ou cache selon l'etat
    if c == "d":
        d["d"] = 1
        if l != "E" and b in rang: d["mi"] = rang[b]; p = sac.pieces[rang[b]]; d.update({k: p[k] for k in ("v", "i", "lo", "t", "tri")}); sac.pieces.append(d); continue      # meme maillage que l'aile gauche, retourne a l'affichage
        d["pr"] = 1                                                               # etiquette (elle se lit a l'endroit) ou piece de l'aile droite seule : son propre maillage, deja a sa place
    pw = POIDS.get(g); f_ = pw if pw is None or c != "d" else (lambda Q, pw=pw: pw(Q * (-1, 1, 1)))
    if c != "d": rang[b] = len(sac.pieces)
    sac.ajoute(o, H(o), d, *((0.0, .5) if l in "VL" else (1.0, 0.0)), poids=f_)
Q = [p for p in sac.pieces if p.get("px")] or (sac.pieces if not PLACES else [p for p in sac.pieces if p["os"] == os_(PLACES[0][0])]); lo, hi = np.min([p["lo"] for p in Q], axis=0), np.max([np.add(p["lo"], p["t"]) for p in Q], axis=0); boite = r4((np.asarray(getattr(K.COTES, "VERS_AVION", np.eye(4)), float) @ np.r_[(lo + hi) / 2, 1])[:3])
np.savez(os.path.join(TRAVAIL, "famille_%s.npz" % NOM), S=np.vstack(sac.S), I=np.concatenate(sac.I))
json.dump(dict(nom=NOM, pieces=sac.pieces, art=art, cles={"%s_%s" % (NOM, c): [n, m] for c, (n, m) in AF.ANIMS.items()}, limites={c: list(FA.LIMITES[c]) for c in FA.GOUV}, boite=boite), open(os.path.join(TRAVAIL, "famille_%s.json" % NOM), "w", encoding="utf-8"), ensure_ascii=False)
print("famille %s : %d pieces, %d sommets, %d triangles ranges, %d affiches, %d noeuds" % (NOM, len(sac.pieces), sac.ns, sac.ni // 3, sum(p["tri"] for p in sac.pieces), len(art)))
