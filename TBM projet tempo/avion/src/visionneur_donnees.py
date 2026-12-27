# -*- coding: utf-8 -*-
"""Extrait la geometrie des fichiers maitres pour le visionneur HTML : helice, moteur, entourage, capot, train avant et fuselage.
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
FINITIONS = dict(alu_moyeu="aluminium forgé, peint en gris clair", alu_brut="aluminium usiné", alu_poli="aluminium poli", acier="acier", acier_usine="acier usiné", acier_poli="acier rectifié", cadmium="acier cadmié",
                 bronze="bronze", caoutchouc="élastomère", peinture_noire="aluminium peint noir", contrepoids="acier nu", ressort="acier à ressort", cuivre="cuivre", isolant="isolant", bague_blanche="bague de guidage",
                 cone="aluminium peint ou poli", pale="composite carbone, bouclier métallique", vis_cone="acier", etiquette="étiquette")
ORDRE = ["PALES", "MECANISME", "INTERNE", "CONE"]
SOURCES = {"P": "planches du constructeur du moteur", "V": "vidéo du démontage", "PIM": "manuel du pilote", "D": "trois vues Daher", "F": "photo officielle", "O": "certificat EASA", "H": "manuel Hartzell", "A": "photos de TBM 960"}
HELICE_SANS_REPERE = {"PALE_86DB01B": "Manuel du pilote et certificat EASA ; contour relevé sur photos, épaisseur et vrillage estimés", "CONE_HELICE": "Photo officielle et vidéo", "VIS_CONE": "Vidéo du démontage ; nombre et place relevés sur photo", "CONTREPOIDS": "Manuel Hartzell ; forme lue sur la figure", "FAISCEAUX_DEGIVRAGE": "Manuel Hartzell ; tracé estimé",
                      "BAGUE_DEGIVRAGE": "Manuel Hartzell ; dessin estimé"}
SOURCES_FUS = {"O": "documents officiels", "M": "relevé sur photos", "R": "recherche documentaire", "P": "photos de TBM 960", "V": "vidéos"}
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
    uv = np.zeros(nl * 2); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); uv[:, 1] = 1 - uv[:, 1]; uv = (uv if uv_ech == 1 else uv - np.round((uv.min(0) + uv.max(0)) / 2)) * uv_ech + uv_dec; assert uv.min() > -.002 and uv.max() < 1.002, (o.name, uv.min(), uv.max())
    poids = np.ones(nv)
    if len(o.vertex_groups) == 2:                     # ressorts et cables : etires entre deux os
        mob = o.vertex_groups["FOURCHE" if "FOURCHE" in o.vertex_groups else "BETA" if "BETA" in o.vertex_groups else next(g.name for g in o.vertex_groups if g.name.endswith("_B"))].index; poids = np.array([next((g.weight for g in v.groups if g.group == mob), 0.0) for v in me.vertices])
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
    ajoute(o, M, dict(n=o.name[:-2] if par_pale else o.name, l=o["libelle"], r=o["ref"], so="Planches du manuel Hartzell ; dimensions en partie estimées" if o["ref"] and o["ref"][0].isdigit() and not o["ref"].startswith("86DB") else HELICE_SANS_REPERE.get(o.name[:-2] if par_pale else o.name, "Forme déduite des planches Hartzell, dessin estimé"), g=o["groupe"], os=o["os"].split("_1")[0] if par_pale else o["os"], e=[round(float(x), 2) for x in o["eclate"]], pale=int(par_pale),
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


FUS = os.path.join(PROJET, "TBM960_FUSELAGE.blend"); AVEC_FUS = os.path.exists(FUS)
REMPLACEES = ("VIROLE_AR", "VIROLE_AR_INT", "VIS_VIROLE_AR") if AVEC_FUS else ()      # amorce du fuselage : la vraie peau la remplace
rang = {}; T_uv = {}
for o in sorted((o for o in OB.values() if o.name not in REMPLACEES), key=lambda o: (["MOTEUR", "ENTOURAGE", "CAPOT"].index(o["groupe"]), maitre(o.name) is not None, o["atlas"], o.name)):
    M = VERS_HELICE @ np.array(o.matrix_world); m = maitre(o.name); base = dict(n=o.name, l=o["libelle"], r=source(o["ref"]), g=o["groupe"], os=o["os"], e=[round(float(x), 2) for x in o["eclate"]], pale=0, c=0, a=o["atlas"], f=[FI.F[k][7] for k in o["finitions"].split("|") if k in FI.F])
    if m:
        base["m"] = rang[m]; base["e"] = [round(float(x), 2) for x in OB[m]["eclate"]]
    if o.name in AVEC_CAPOT:
        base["k"] = 1
    rang[o.name] = len(pieces); u = np.zeros(len(o.data.loops) * 2); o.data.uv_layers.active.data.foreach_get("uv", u)
    if o["atlas"] in "GW":                            # tamis, feuille gaufree du caisson (lettre F du visionneur) : motif repete, UV ramenees entre 0 et 1 puis remises a l'echelle dans le shader
        ech = 1 / 64; dec = .5; base["u"] = [64, -32]; base["a"] = {"G": "G", "W": "F"}[o["atlas"]]; ajoute(o, M, base, ech, dec)
    else:
        ajoute(o, M, base)
art = {}
for n, d in AR.liste(SC["portes"]).items():
    r = VERS_HELICE @ np.array(d["repos"]); art[n] = dict(p=[round(float(x), 4) for x in r[:3, 3]], a=[round(float(x), 6) for x in r[:3, 2] / np.linalg.norm(r[:3, 2])], g=d["angle"], t=[x / AR.IMAGES for x in d["plage"]], parent=d["parent"])
for n, d in AR.liste(SC["portes"]).items():
    if d.get("course"):                               # tige telescopique : elle coulisse dans le tube du tirant
        art[n]["chemin"] = [[*[round(float(x) * d["course"], 4) for x in art[n]["a"]], *art[n]["t"]]]
art["BOUCHON"] = dict(p=[round(float(x), 4) for x in AR.P_BOUCHON], a=[round(float(x), 6) for x in AR.D_BOUCHON], g=AR.TOUR_BOUCHON, t=[x / AR.IMAGES for x in AR.VISSE], chemin=[[*d, p[0] / AR.IMAGES, p[1] / AR.IMAGES] for d, p in AR.CHEMIN_BOUCHON], parent=None)

for n, a in art.items():
    a["v"] = "bouchon" if n == "BOUCHON" else "porte"

# ------------------------------------------------------------------ train avant : chaque groupe suit une table de positions, calculee par la cinematique
train = {}
if os.path.exists(os.path.join(PROJET, "TBM960_TRAIN.blend")):
    import cotes_train as KT, mouvement_train as MV
    from mathutils import Matrix
    bpy.ops.wm.open_mainfile(filepath=os.path.join(PROJET, "TBM960_TRAIN.blend")); bpy.context.scene.frame_set(410); bpy.context.view_layer.update()
    for o in sorted((o for o in bpy.data.objects if o.type == "MESH" and not (AVEC_FUS and o.name in MV.REMPLACEES)), key=lambda o: ("TSRLV".index(o["atlas"]), KT.GROUPES.index(o["os"]), o.name)):
        ajoute(o, VERS_HELICE @ np.array(o.matrix_world), dict(n=o.name, l=o["libelle"], r=source(o["ref"], SOURCES_TRAIN), g="TRAIN", os="T_" + o["os"], e=[round(float(x), 2) for x in o["eclate"]], pale=0, c=0, a="T" if o["atlas"] == "L" else o["atlas"], lu=int(o["atlas"] == "L"), f=[FI.F[k][7] for k in o["finitions"].split("|") if k in FI.F]))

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

# ------------------------------------------------------------------ fuselage : meme principe, une table de positions par noeud mobile et par ouvrant
fus = None
if AVEC_FUS:
    import importlib.util as IU
    from mathutils import Matrix
    ICI = os.path.dirname(os.path.abspath(__file__)); DOS = next(d for d in (os.path.join(ICI, "fuselage"), ICI) if os.path.exists(os.path.join(d, "articulation_fus.py"))); sys.path.append(DOS)
    sp = IU.spec_from_file_location("finitions_fuselage", os.path.join(DOS, "finitions.py")); FF = IU.module_from_spec(sp); sp.loader.exec_module(FF)
    import articulation_fus as AF, cotes_fuselage as CF
    LETTRE = dict(A="a", B="b", Q="q", D="d", C="c", E="e", I="i", V="V", L="Z", J="j")      # j : immatriculation de la derive, livree NOIR_INTEGRAL
    FAMILLE = [("PEAU", "PEAU_ VITRE_ KARMAN_"), ("OUVRANTS", "PC_ PP_ ESC_ RAMPE_ MP_ SOUTE_ GPU_ ISSUE_ CARB_"), ("CABINE", "CABINE_"), ("EMPENNAGE", "QUEUE_"), ("EQUIPEMENTS", "EQ_")]
    COQUE = ("PEAU_", "VITRE_", "ISSUE_", "CABINE_GARNI", "CABINE_MUR", "CABINE_PLAFOND", "CABINE_COFFRET", "CABINE_ARCHE", "CABINE_SOFFITE", "CABINE_PAROIS", "CABINE_FEU", "CABINE_SOUTE", "KARMAN_", "CABINE_TABLE", "CABINE_ACCOUDOIR", "CABINE_ECRAN_CONFORT", "IMMAT_")      # pieces que la vue interieure coupe dans le plan de symetrie
    bpy.ops.wm.open_mainfile(filepath=FUS); bpy.context.scene.frame_set(0); bpy.context.view_layer.update(); OF = {o.name: o for o in bpy.data.objects if o.type == "MESH"}

    def famille(o):
        n = o.name if o["atlas"] != "E" else str(o.get("porteur", "PEAU_"))
        for f, L in FAMILLE:
            if n.startswith(tuple(L.split())): return f
        return "PEAU"
    for o in sorted(OF.values(), key=lambda o: ("ABQDCEIJLV".index(o["atlas"]), o.name)):
        g = o["os"]; n = AF.PORTEUR.get(g); os_ = "F_CABLE_" + g if g in AF.ETIRES else "F_" + n if n else "F_FUSELAGE"
        ajoute(o, VERS_HELICE @ np.array(o.matrix_world), dict(n=o.name, l=o["libelle"], r=source(o["ref"], SOURCES_FUS), g=famille(o), os=os_, e=[round(float(x), 2) for x in o["eclate"]], pale=0, c=0, a=LETTRE[o["atlas"]], x=int(o.name.startswith(COQUE) or o["atlas"] == "E" and str(o.get("porteur", "")).startswith(COQUE)),
                                                              f=[] if o["atlas"] in "EIJ" else [FF.F[k][7] for k in o["finitions"].split("|") if k in FF.F]), *((0.0, .5) if o["atlas"] in "VL" else (1.0, 0.0)))

    def pose_q(M, p, der):
        q = Matrix(np.asarray(M)[:3, :3].tolist()).to_quaternion(); q = -q if der is not None and der.dot(q) < 0 else q; d = (np.asarray(M) @ np.r_[p, 1])[:3] - p; return q, [round(float(v), 5) for v in (q.x, q.y, q.z, q.w, *d)]

    def echant(c):
        n = AF.ANIMS[c][1]; return sorted(set(range(0, n + 1, 2)) | {n}) if c not in AF.GOUV else list(range(0, n + 1, 5))
    for n, d in AF.NOEUDS.items():
        c = d["cle"]; p = np.array(d["origine"], float); L = []; der = None; I = echant(c)
        for i in I: der, l = pose_q(AF.relatif(d["groupe"], **{c: AF.valeur(c, i)}), p, der); L += l
        art["F_" + n] = dict(p=[round(float(v), 4) for v in p], parent="F_" + d["parent"] if d["parent"] else None, v="f_" + c, s=[i / AF.ANIMS[c][1] for i in I], q=L)
    for g, d in AF.ETIRES.items():                     # cable : une table par bout, melangees par le poids de chaque sommet
        P = [o for o in OF.values() if o["os"] == g]
        if not P: continue
        V = np.vstack([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in P]) / IN; V = np.c_[V[:, 0], V[:, 2], -V[:, 1]]; u = AF.axe_etire(g); m = V.mean(0); s = (V - m) @ u; pA, pB = m + s.min() * u, m + s.max() * u; c = d["cle"]; I = echant(c); T2 = [[], []]; der = [None, None]
        for i in I:
            for k, (B, p) in enumerate(zip(AF.bouts(g, AF.valeur(c, i), pA, pB), (pA, pB))): der[k], l = pose_q(B, p, der[k]); T2[k] += l
        for k, p in ((0, pA), (1, pB)): art["F_CABLE_" + g + ("_A" if k == 0 else "")] = dict(p=[round(float(v), 4) for v in p], parent="F_" + d["parent"] if d["parent"] else None, v="f_" + c, s=[i / AF.ANIMS[c][1] for i in I], q=T2[k])
    ici = [p for p in pieces if p["os"].startswith("F_")]; bo = lambda f, L=ici: [[round(float(x), 2) for x in np.min([p["lo"] for p in L if f(p)], 0)], [round(float(x), 2) for x in np.max([np.add(p["lo"], p["t"]) for p in L if f(p)], 0)]] if any(f(p) for p in L) else bo(lambda p: True)      # sans piece concernee (essai partiel) : la boite de tout
    present = {a["v"] for k, a in art.items() if k.startswith("F_")}; TITRES = dict(cabine=("Porte de cabine", "La porte se lève, puis l'escalier se déplie et la main courante se redresse"), pilote=("Porte pilote", "La porte s'ouvre vers l'avant, puis le marchepied et son échelon se déplient"), soute=("Coffre avant", "Deux loquets, puis la porte se lève, tenue par un vérin à gaz"), gpu=("Prise de parc", "Trappe de la prise du groupe de parc (GPU)"), issue=("Issue de secours", "Le hublot droit bascule, puis sort"), oxygene=("Porte à oxygène", "Trappe de remplissage de la bouteille d'oxygène"))
    fus = dict(ouvrants=[[c, TITRES[c][0], round(AF.ANIMS[c][1] / 30, 2), TITRES[c][1]] for c in TITRES if "f_" + c in present], gouvernes=[[c, *CF.GOUVERNES[c]] for c in ("direction", "profondeur", "tab_dir", "tab_prof") if "f_" + c in present], tout=bo(lambda p: p["a"] != "E" and not p["n"].startswith(("GPU_CABLE", "QUEUE_PERDITANCE"))), largeur=bo(lambda p: p["n"].startswith("PEAU_MI")), plan=bo(lambda p: p["g"] == "EMPENNAGE"), sol=float(CF.SOL) if hasattr(CF, "SOL") else None)

ex, inn = C.section(30.0, 20); boite = lambda f: [[round(float(x), 2) for x in np.min([p["lo"] for p in pieces if f(p)], 0)], [round(float(x), 2) for x in np.max([np.add(p["lo"], p["t"]) for p in pieces if f(p)], 0)]]
meta = dict(pieces=pieces, sommets=ns, indices=ni, triangles=sum(p["tri"] * (5 if p["pale"] else 1) for p in pieces), articulations=art,
            beta=dict(drapeau=C.BETA_DRAPEAU, petit=C.BETA_PETIT_PAS, inversion=C.BETA_REVERSE, milieu=C.BETA_MILIEU), bras=C.R_TOURILLON, contact=C.X_CONTACT, theta=C.THETA_PALES,
            rayon=C.R_HELICE, calage=[round(float(x), 9) for x in C.calage().T.ravel()], cone=[float(C.A_CONE_AR), float(C.A_CONE_AV), max(float(C.rayon_cone(a)) for a in np.linspace(C.A_CONE_AR, C.A_CONE_AV, 200))],
            profil=[[round(float(x), 3), round(float(y), 3)] for x, y in np.vstack([ex, inn[::-1]])],
            moteur=boite(lambda p: p["g"] == "MOTEUR" and p["n"] not in ("CALCULATEUR_EEC", "BOITIER_ALLUMAGE")), capot=boite(lambda p: p["g"] == "CAPOT" and "ECHAPPEMENT" not in p["n"] and p["n"] not in ("DRAINS", "GOULOTTE_VENTRE", "OUIES_VENTRE") and not p["n"].startswith("VIS_")),
            joint=round(-3.85 - 69.3, 2), bouche=[round(float(x), 3) for x in KM.NEZ], echappement=boite(lambda p: p["n"] == "ECHAPPEMENT_G"), train=train, fus=fus)
def numerote(L):
    """pieces de meme nom dans la liste : cote, puis rang de l'avant vers l'arriere, pour les distinguer."""
    import re
    par = {}
    for p in L:
        if p.get("m") is None: par.setdefault((p["g"], re.split(r" : (?![^(]*\))", p["l"])[0]), []).append(p)
    for (_, nom), Q in par.items():
        if len(Q) < 2: continue
        c = [(np.array(p["lo"]) + np.array(p["t"]) / 2) * ((-1, 1, 1) if "mi" in p else (1, 1, 1)) for p in Q]; cote = ["" if abs(x[0]) < 1.5 else "gauche" if x[0] > 0 else "droite" for x in c]; bas = nom.lower()
        for k in sorted(set(cote)):
            M = sorted((i for i, s in enumerate(cote) if s == k), key=lambda i: (-c[i][2], -c[i][1]))
            for n, i in enumerate(M, 1):
                s = ", ".join(x for x in (k if k and len(set(cote)) > 1 and "gauche" not in bas and "droit" not in bas else "", "n° %d" % n if len(M) > 1 else "") if x)
                if s: Q[i]["l"] = nom + " (" + s + ")" + Q[i]["l"][len(nom):]


# ------------------------------------------------------------------ familles de l'atelier commun (ailes et train principal, groupe de parc) : extraites a part par visionneur_famille.py
familles = {}
for nom in ("aile", "gpu", "cales"):
    f = os.path.join(TRAVAIL, "famille_%s.json" % nom)
    if not os.path.exists(f): continue
    F_ = json.load(open(f, encoding="utf-8")); Z = np.load(f.replace(".json", ".npz")); n0 = len(pieces)
    for p in F_["pieces"]:
        p["v"][0] += ns; p["i"][0] += ni
        if "mi" in p: p["mi"] += n0
        pieces.append(p)
    S_.append(Z["S"]); I_.append(Z["I"]); ns += len(Z["S"]); ni += len(Z["I"]); art.update(F_["art"]); familles[nom] = dict(cles=F_["cles"], limites=F_["limites"], boite=F_.get("boite"))
if "gpu" in familles:                                                             # notre groupe de parc remplace le cable du service ordinaire du simulateur
    for p in pieces: p["n"].startswith("GPU_CABLE") and p.update(jamais=1)
if "aile" not in familles:                                                        # pas encore d'ailes : pas de roues principales, donc pas de cales a leur pied
    for p in pieces: p["g"] == "CALES_TRAIN" and p.update(jamais=1)
if "aile" in familles:                                                            # les ailes sont montees : la nervure de fermeture de l'emplanture ne se voit plus
    for p in pieces: p["n"].startswith(("KARMAN_CARENAGE_NERVURE", "KARMAN_CARENAGE_RAIDISSEURS")) and p.update(jamais=1)
else:
    for p in pieces: p["n"].startswith("KARMAN_CARENAGE_FERMETURE") and p.update(jamais=1)
meta.update(familles=familles, sommets=ns, indices=ni, triangles=sum(p["tri"] * (5 if p["pale"] else 1) for p in pieces))
numerote([p for p in pieces[n_h:] if not p.get("jamais")])
S = np.vstack(S_); I = np.concatenate(I_); brut = b"".join(plans(S[:, k].copy()) for k in range(8)) + plans(I); b = zlib.compress(brut, 9)
open(os.path.join(TRAVAIL, "visionneur.bin"), "wb").write(b); json.dump(meta, open(os.path.join(TRAVAIL, "visionneur.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("visionneur : %d pieces dont %d d'helice, %d sommets, %d triangles uniques, %d affiches, %.2f Mo dont il reste %.2f Mo compresses" % (len(pieces), n_h, ns, ni // 3, meta["triangles"], len(brut) / 1e6, len(b) / 1e6))
print("moteur", meta["moteur"], "capot", meta["capot"], "articulations", list(art))
for r in sorted({p["r"] for p in pieces[n_h:]}):
    print("  source :", r)
