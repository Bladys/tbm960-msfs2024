# -*- coding: utf-8 -*-
"""Extrait la geometrie des fichiers maitres pour le visionneur HTML : helice, moteur, entourage, capot et train avant.
blender --background --python visionneur_donnees.py -- <projet> <travail>
Ecrit <travail>/visionneur.bin (compresse) et <travail>/visionneur.json. Unites : pouces, repere helice (x droite vu de face, y haut, z nez)."""
import sys, os, json, math, re, zlib
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import msfs, cotes as C, articulations as AR, finitions as FI, cotes_moteur as KM
from geo import IN, VERS_BLENDER
from pieces_pale import mat_pale

PROJET, TRAVAIL = sys.argv[-2:]
VERS_HELICE = np.linalg.inv(VERS_BLENDER) @ np.diag([1 / IN, 1 / IN, 1 / IN, 1.0])
VERS_PALE = np.linalg.inv(mat_pale(0, C.BETA_MILIEU))
FINITIONS = dict(alu_moyeu="aluminium forgé usiné", alu_brut="aluminium usiné", alu_poli="aluminium poli", acier="acier", acier_usine="acier usiné", acier_poli="acier rectifié", cadmium="acier cadmié",
                 bronze="bronze", caoutchouc="élastomère", peinture_noire="aluminium peint noir", contrepoids="acier peint", ressort="acier à ressort", cuivre="cuivre", isolant="isolant", bague_blanche="bague de guidage",
                 cone="aluminium peint ou poli", pale="composite carbone, bouclier métallique", vis_cone="acier", etiquette="étiquette")
ORDRE = ["PALES", "MECANISME", "INTERNE", "CONE"]
SOURCES = {"P": "planches du constructeur du moteur", "V": "vidéo du démontage", "PIM": "manuel du pilote", "D": "trois vues Daher", "F": "photo officielle", "O": "certificat EASA", "H": "manuel Hartzell"}
SOURCES_TRAIN = {"O": "manuels de l'avion, de l'atterrisseur et de la roue", "P": "photos de TBM 960", "V": "vidéos de TBM", "C": "pièces réelles de TBM 700", "D": "dessins officiels", "F": "photo officielle"}
# pieces montrees aussi avec le capot seul : le fond de la prise d'air
AVEC_CAPOT = {"TUYERE_ADMISSION", "EQUIPEMENTS_PRISE", "CONDUIT_ADMISSION", "CONDUIT_BRIDES", "VOLETS_SEPARATEUR", "SORTIES_SEPARATEUR", "DEGIVRAGE_LEVRE"}


def octaedre(n):
    n = n / np.maximum(np.abs(n).sum(1), 1e-12)[:, None]; s = np.where(n >= 0, 1.0, -1.0)
    return np.where(n[:, 2:3] >= 0, n[:, :2], (1 - np.abs(n[:, [1, 0]])) * s[:, :2])


def zigzag(d):
    """Ecarts de 16 bits signes, ranges pour que les petits nombres aient l'octet haut a zero."""
    d = d.astype(np.int32); d = (d + 32768) % 65536 - 32768; return ((d << 1) ^ (d >> 31)).astype(np.uint16)


def plans(a):
    """Octets bas puis octets hauts."""
    b = a.astype("<u2").view(np.uint8).reshape(-1, 2); return b[:, 0].tobytes() + b[:, 1].tobytes()


pieces, S_, I_ = [], [], []; ns = ni = 0


def ajoute(o, M, base, uv_ech=1.0, uv_dec=0.0):
    """Ajoute un maillage : sommets uniques dans l'ordre d'apparition, positions sur 16 bits, normales octaedriques."""
    global ns, ni
    me = o.data; nv, nl = len(me.vertices), len(me.loops); co = np.zeros(nv * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    vi = np.zeros(nl, np.int64); me.loops.foreach_get("vertex_index", vi); nr = np.zeros(nl * 3); me.corner_normals.foreach_get("vector", nr); R = M[:3, :3] / np.cbrt(abs(np.linalg.det(M[:3, :3]))); nr = nr.reshape(-1, 3) @ R.T
    uv = np.zeros(nl * 2); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); uv[:, 1] = 1 - uv[:, 1]; uv = uv * uv_ech + uv_dec; assert uv.min() > -.002 and uv.max() < 1.002, (o.name, uv.min(), uv.max())
    poids = np.ones(nv)
    if len(o.vertex_groups) == 2:                     # ressorts : etires entre deux os
        mob = o.vertex_groups["FOURCHE" if "FOURCHE" in o.vertex_groups else "BETA"].index; poids = np.array([next((g.weight for g in v.groups if g.group == mob), 0.0) for v in me.vertices])
    lo, hi = co.min(0), co.max(0); t = np.maximum(hi - lo, 1e-6)
    S = np.zeros((nl, 8), np.uint16); S[:, :3] = np.round((co[vi] - lo) / t * 65535); S[:, 3] = np.round(poids[vi] * 65535)
    S[:, 4:6] = np.round(np.clip(octaedre(nr), -1, 1) * 32767).astype(np.int16).view(np.uint16); S[:, 6:8] = np.round(np.clip(uv, 0, 1) * 65535)
    me.calc_loop_triangles(); T = np.zeros(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get("loops", T)
    _, prem, inv = np.unique(S[T].copy().view("V16")[:, 0], return_index=True, return_inverse=True); rang = np.empty(len(prem), np.int64); od = np.argsort(prem); rang[od] = np.arange(len(prem)); I = rang[inv.ravel()]; U = S[T][prem[od]]; assert len(U) < 65536, o.name
    haut = np.maximum.accumulate(np.r_[-1, I[:-1]]) + 1; I_.append((haut - I).astype(np.uint16)); S_.append(zigzag(np.diff(U.astype(np.int32), axis=0, prepend=np.zeros((1, 8), np.int32))))
    base.update(v=[ns, len(U)], i=[ni, len(I)], lo=[round(float(x), 5) for x in lo], t=[round(float(x), 5) for x in t], tri=len(I) // 3); pieces.append(base); ns += len(U); ni += len(I)


# ------------------------------------------------------------------ helice
msfs.active(); bpy.ops.wm.open_mainfile(filepath=os.path.join(PROJET, "TBM960_HELICE.blend")); bpy.data.objects["SQUELETTE_HELICE"].data.pose_position = "REST"; bpy.context.view_layer.update()
for o in sorted((o for o in bpy.data.objects if o.type == "MESH" and not (o.name[-2] == "_" and o.name[-1] in "2345")), key=lambda o: (ORDRE.index(o["groupe"]), o.name)):
    par_pale = o.name.endswith("_1"); M = VERS_HELICE @ np.array(o.matrix_world); M = VERS_PALE @ M if par_pale else M; fin = [FINITIONS[m] for m in dict.fromkeys(o["finitions"].split("|")) if m in FINITIONS] if "finitions" in o else []
    ajoute(o, M, dict(n=o.name[:-2] if par_pale else o.name, l=o["libelle"], r=o["ref"], g=o["groupe"], os=o["os"].split("_1")[0] if par_pale else o["os"], e=[round(float(x), 2) for x in o["eclate"]], pale=int(par_pale),
                      c={"BAGUE_DEGIVRAGE": 2, "ETIQUETTE": 2}.get(o.name, int(o.get("coupe", 0))), a="C" if o["atlas"] in ("C", "CONE") else "H", f=fin))
n_h = len(pieces)

# ------------------------------------------------------------------ moteur, entourage, capot
bpy.ops.wm.open_mainfile(filepath=os.path.join(PROJET, "TBM960_MOTEUR.blend")); bpy.context.view_layer.update(); SC = bpy.context.scene
OB = {o.name: o for o in bpy.data.objects if o.type == "MESH"}


def source(r, noms=SOURCES):
    """Phrase de provenance a partir des reperes [P], [V]..."""
    l = [noms[k] for k in dict.fromkeys(re.findall(r"\[(\w+)\]", r)) if k in noms]; t = " et ".join([", ".join(l[:-1]), l[-1]] if len(l) > 1 else l); e = "[E]" in r
    if not l:
        return "Estimation d'après l'implantation générale"
    q = "tracé estimé" if e and "tracé" in r else "côté droit par symétrie, estimé" if e and "symétrie" in r else "position estimée" if e else "tracé arrière adapté au plénum" if "adapté au plénum" in r else "fonction des embouts non identifiée" if "non identifiée" in r else ""
    return t[0].upper() + t[1:] + (" ; " + q if q else "")


def maitre(n):
    m = n[4:] if n.startswith("VIS_") else n[:-4] if n.endswith("_INT") else None; return m if m in OB and OB[n]["groupe"] == "CAPOT" else None


rang = {}; T_uv = {}
for o in sorted(OB.values(), key=lambda o: (["MOTEUR", "ENTOURAGE", "CAPOT"].index(o["groupe"]), maitre(o.name) is not None, o["atlas"], o.name)):
    M = VERS_HELICE @ np.array(o.matrix_world); m = maitre(o.name); base = dict(n=o.name, l=o["libelle"], r=source(o["ref"]), g=o["groupe"], os=o["os"], e=[round(float(x), 2) for x in o["eclate"]], pale=0, c=0, a=o["atlas"], f=[FI.F[k][7] for k in o["finitions"].split("|") if k in FI.F])
    if m:
        base["m"] = rang[m]; base["e"] = [round(float(x), 2) for x in OB[m]["eclate"]]
    if o.name in AVEC_CAPOT:
        base["k"] = 1
    rang[o.name] = len(pieces); u = np.zeros(len(o.data.loops) * 2); o.data.uv_layers.active.data.foreach_get("uv", u)
    if o["atlas"] == "G":                             # tamis : motif repete, UV ramenees entre 0 et 1 puis remises a l'echelle dans le shader
        ech = 1 / 64; dec = .5; base["u"] = [64, -32]; ajoute(o, M, base, ech, dec)
    else:
        ajoute(o, M, base)
art = {}
for n, d in AR.liste(SC["portes"]).items():
    r = VERS_HELICE @ np.array(d["repos"]); art[n] = dict(p=[round(float(x), 4) for x in r[:3, 3]], a=[round(float(x), 6) for x in r[:3, 2] / np.linalg.norm(r[:3, 2])], g=d["angle"], t=[x / AR.IMAGES for x in d["plage"]], parent=d["parent"])
art["BOUCHON"] = dict(p=[round(float(x), 4) for x in AR.P_BOUCHON], a=[round(float(x), 6) for x in AR.D_BOUCHON], g=AR.TOUR_BOUCHON, t=[x / AR.IMAGES for x in AR.VISSE], chemin=[[*d, p[0] / AR.IMAGES, p[1] / AR.IMAGES] for d, p in AR.CHEMIN_BOUCHON], parent=None)

for a in art.values():
    a["v"] = "bouchon" if "chemin" in a else "porte"

# ------------------------------------------------------------------ train avant : chaque groupe suit une table de positions, calculee par la cinematique
train = {}
if os.path.exists(os.path.join(PROJET, "TBM960_TRAIN.blend")):
    import cotes_train as KT, mouvement_train as MV
    from mathutils import Matrix
    bpy.ops.wm.open_mainfile(filepath=os.path.join(PROJET, "TBM960_TRAIN.blend")); bpy.context.scene.frame_set(410); bpy.context.view_layer.update()
    for o in sorted((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: ("TSRLV".index(o["atlas"]), KT.GROUPES.index(o["os"]), o.name)):
        ajoute(o, VERS_HELICE @ np.array(o.matrix_world), dict(n=o.name, l=o["libelle"], r=source(o["ref"], SOURCES_TRAIN), g="TRAIN", os="T_" + o["os"], e=[round(float(x), 2) for x in o["eclate"]], pale=0, c=0, a=o["atlas"], f=[FI.F[k][7] for k in o["finitions"].split("|") if k in FI.F]))

    def table(g, anim, images):
        """Deplacement du groupe par rapport a son parent, image par image : quaternion, puis deplacement de l'origine du noeud."""
        pa, an, p, z, x = MV.NOEUDS[g]; p = np.array(p, float); L = []; der = None
        for i in images:
            S = MV.etat_image(anim, i); M = np.linalg.inv(S[pa]) @ S[g]; q = Matrix(M[:3, :3].tolist()).to_quaternion(); q = -q if der is not None and der.dot(q) < 0 else q; der = q; d = (M @ np.r_[p, 1])[:3] - p; L += [round(float(v), 5) for v in (q.x, q.y, q.z, q.w, *d)]
        return L
    REL = list(range(0, 201, 2)) + list(range(210, 401, 10)); DIR = list(range(-30, 31, 2))
    for g, (pa, an, p, z, x) in MV.NOEUDS.items():
        base = dict(p=[round(float(v), 4) for v in p], parent=None if pa == "FIXE" else "T_" + pa)
        if an == "G": art["T_" + g] = dict(base, v="train", s=[i / 400 for i in REL], q=table(g, "G", REL))
        elif an == "D": art["T_" + g] = dict(base, v="braquage", s=DIR, q=table(g, "D", [(-i) % 360 for i in DIR]))
        else: art["T_" + g] = dict(base, v="roue", a=[round(float(v), 6) for v in np.array(z) / np.linalg.norm(z)], g=1.0)
    faisceau = np.array(KT.dt(0, -.218, .976)); train = dict(pose=round(MV.STATIQUE / 400, 5), phare=[round(float(v), 3) for v in KT.t(*KT.PHARE_T)], faisceau=[round(float(v), 4) for v in faisceau], axe=[round(float(v), 3) for v in KT.t(*KT.AXE)], pivot=[round(float(v), 3) for v in KT.PIVOT], sol=round(float(KT.SOL), 2), detente=KT.DETENTE, ecrasement=KT.ECRASEMENT)

ex, inn = C.section(30.0, 20); boite = lambda f: [[round(float(x), 2) for x in np.min([p["lo"] for p in pieces if f(p)], 0)], [round(float(x), 2) for x in np.max([np.add(p["lo"], p["t"]) for p in pieces if f(p)], 0)]]
meta = dict(pieces=pieces, sommets=ns, indices=ni, triangles=sum(p["tri"] * (5 if p["pale"] else 1) for p in pieces), articulations=art,
            beta=dict(drapeau=C.BETA_DRAPEAU, petit=C.BETA_PETIT_PAS, inversion=C.BETA_REVERSE, milieu=C.BETA_MILIEU), bras=C.R_TOURILLON, contact=C.X_CONTACT, theta=C.THETA_PALES,
            rayon=C.R_HELICE, cone=[float(C.A_CONE_AR), float(C.A_CONE_AV), max(float(C.rayon_cone(a)) for a in np.linspace(C.A_CONE_AR, C.A_CONE_AV, 200))],
            profil=[[round(float(x), 3), round(float(y), 3)] for x, y in np.vstack([ex, inn[::-1]])],
            moteur=boite(lambda p: p["g"] == "MOTEUR" and p["n"] not in ("CALCULATEUR_EEC", "BOITIER_ALLUMAGE")), capot=boite(lambda p: p["g"] == "CAPOT" and "ECHAPPEMENT" not in p["n"] and p["n"] not in ("DRAINS", "GOULOTTE_VENTRE", "OUIES_VENTRE") and not p["n"].startswith("VIS_")),
            joint=round(-3.85 - 69.3, 2), bouche=[round(float(x), 3) for x in KM.NEZ], echappement=boite(lambda p: p["n"] == "ECHAPPEMENT_G"), train=train)
S = np.vstack(S_); I = np.concatenate(I_); brut = b"".join(plans(S[:, k].copy()) for k in range(8)) + plans(I); b = zlib.compress(brut, 9)
open(os.path.join(TRAVAIL, "visionneur.bin"), "wb").write(b); json.dump(meta, open(os.path.join(TRAVAIL, "visionneur.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("visionneur : %d pieces dont %d d'helice, %d sommets, %d triangles uniques, %d affiches, %.2f Mo dont il reste %.2f Mo compresses" % (len(pieces), n_h, ns, ni // 3, meta["triangles"], len(brut) / 1e6, len(b) / 1e6))
print("moteur", meta["moteur"], "capot", meta["capot"], "articulations", list(art))
for r in sorted({p["r"] for p in pieces[n_h:]}):
    print("  source :", r)
