# -*- coding: utf-8 -*-
"""Quelles faces du fuselage peut-on voir ? Calcul a la construction, avant le rangement des planches : une face jamais vue ne prend ni place sur l'image, ni sommets.
bl faces_vues.py <dossier des modules (mod_*.blend)> <sortie.npz> [fils=5] [n1=24] [n2=1500]

Une face est vue si, dans l'un des etats (tout ferme, tout ouvert, a moitie ouvert, gouvernes braquees), un rayon au hasard parti d'elle sort de l'avion, ou si un point de la cabine, du poste, d'une embrasure ou du coffre la voit.
Une piece vue de dos est transparente, comme dans le jeu ; les vitres, films et coutures ne cachent rien ; le poste simple (module cabine, planche K figee) ne cache rien non plus : il sera remplace.
Sortie : un masque par piece (une valeur par face), et sa signature (nombre de faces, somme des coordonnees) relue par construire_fus.py."""
import sys, os, json, time, subprocess
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); SF = os.path.join(os.path.dirname(ICI), "avion", "src", "fuselage"); sys.path.insert(0, os.path.dirname(SF)); sys.path.insert(0, SF)
import bpy
import numpy as np
import articulation_fus as AF, jeux_fus as JF, mouvement_fus as K
A = sys.argv[sys.argv.index("--") + 1:]; MODS, SORTIE = A[:2]; O = dict(a.split("=", 1) for a in A[2:]); T0 = time.time(); IN = .0254
HORS = ("KARMAN_CARENAGE_NERVURE_", "KARMAN_CARENAGE_RAIDISSEURS_")                # l'avion a ses ailes : ces deux pieces n'existent que sans elles (exporter_fus.py)
RETIREES = ("VITRE_PB_CADRE_INT", "VITRE_PB_MONTANT_INT", "VITRE_DROITE_CADRE_INT", "VITRE_DROITE_AERATEUR")          # l'integration les retire de l'avion (TOURS de cockpit_d/integration/outils/cabine.py) : elles ne cachent donc rien. Sans cela, le retour du pare-brise le long du montant central passait pour jamais vu, et partait en dents de scie (27/12)
ENTIERS = "VLEIJURMXHN"                                                           # vitres, lumieres, etiquettes, films, bandes et matieres repetees : jamais entames


def lis(col, prop, k, t=np.float32):
    a = np.zeros(len(col) * k, t); col.foreach_get(prop, a); return a.reshape(-1, k) if k > 1 else a


for o in list(bpy.data.objects): bpy.data.objects.remove(o)
P = {}
for m in K.MODULES:
    f = os.path.join(MODS, "mod_%s.blend" % m)
    if not os.path.exists(f): print("module absent", m); continue
    with bpy.data.libraries.load(f, link=False) as (src, dst): dst.objects = [n for n in src.objects]
    for n in json.load(open(f[:-6] + ".json", encoding="utf-8"))["ordre"]:
        o = next(x for x in dst.objects if x and x.name == n); me = o.data; me.calc_loop_triangles(); vi = lis(me.loops, "vertex_index", 1, np.int32); t = lis(me.loop_triangles, "loops", 3, np.int32); c = lis(me.vertices, "co", 3)
        P[n] = dict(os=o["os"], atlas=o["atlas"], module=m, jumeau=o.get("jumeau"), co=np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1).astype(float) / IN, tri=vi[t], pol=lis(me.loop_triangles, "polygon_index", 1, np.int32), n=len(me.polygons), somme=float(c.astype(float).sum()), aire=lis(me.polygons, "area", 1) / IN ** 2, vi=vi, tot=lis(me.polygons, "loop_total", 1, np.int32))
print("%d pieces, %d triangles, %.0f s" % (len(P), sum(len(d["tri"]) for d in P.values()), time.time() - T0), flush=True)


def points():
    """points de vue interieurs, en pouces : cabine et poste, coffre, embrasures des portes et de l'issue"""
    g = lambda X, Y, Z: [(x, y, a) for a in Z for x in X for y in Y]
    cab = g((-15, -9, 0, 9, 15), (2, 10, 18, 25, 29), range(-262, -108, 9)) + g((-6, 6), (-6, -11), range(-150, -110, 8)) + g((-14, 14), (-2, -8), range(-255, -150, 12))
    por = g((17, 24, 32, 44, 60), (-22, -12, 4, 20, 34), (-196, -203, -211, -222, -234, -243)) + g((17, 22, 27, 38, 52), (-16, -6, 6, 20, 30), (-112, -117, -127, -138, -146)) + g((-17, -24, -32), (0, 12, 24), (-150, -162, -175))
    cof = g((-12, -4, 4, 12, 20, 30), (-10, -5, 0, 6), (-77, -82, -87, -92)); return np.array(cab + por + cof, float)


TOUS = [("ferme", {}), ("ouvert", dict(cabine=1.0, pilote=1.0, soute=1.0, gpu=1.0, issue=1.0, oxygene=1.0)), ("entrouvert", dict(cabine=.5, pilote=.5, soute=.5, gpu=.5, issue=.5, oxygene=.5, direction=20.0, profondeur=-8.0, tab_dir=-9.0, tab_prof=12.0)), ("braque", dict(cabine=.2, pilote=.2, soute=.2, direction=-20.0, profondeur=20.0, tab_dir=9.0, tab_prof=-12.0))]
ETATS = [e for e in TOUS if e[0] in O.get("etats", "ferme,ouvert,entrouvert,braque").split(",")]; SEUL = O.get("lettres", "")      # essais : etats=ferme,ouvert lettres=AB n2=0 points=0
noms = [n for n in P if not n.startswith(HORS)]; deb = np.cumsum([0] + [len(P[n]["tri"]) for n in noms]); VU = np.zeros(deb[-1], np.uint8); X = points() if O.get("points", "1") == "1" else np.zeros((1, 3)) + 1e6; tmp = SORTIE + ".tmp"
drap = np.zeros(deb[-1], np.uint8)
for k, n in enumerate(noms):
    d = P[n]; drap[deb[k]:deb[k + 1]] = (2 if d["atlas"] in JF.PERCE or d["module"] == "cabine" or n in RETIREES else 0) | (0 if d["atlas"] in ENTIERS or JF.JEUX.get(d["atlas"], {}).get("fige") or (SEUL and d["atlas"] not in SEUL) else 4)
VIEUX = {}                                                                        # repart=<ancien npz> : les pieces inchangees (meme signature) gardent leur masque, seules les pieces changees sont recalculees, dans l'avion entier
if O.get("repart"):
    Z_ = np.load(O["repart"]); S_ = json.loads(str(Z_["signature"]))
    VIEUX = {n: Z_[n] for n in noms if n in S_ and S_[n][0] == P[n]["n"] and abs(S_[n][1] - P[n]["somme"]) < 1e-3 * max(1, 3 * len(P[n]["co"])) ** .5}
    for k, n in enumerate(noms):
        if n in VIEUX: drap[deb[k]:deb[k + 1]] &= 251
    print("repart : %d pieces gardees ; a calculer : %s" % (len(VIEUX), [n for n in noms if n not in VIEUX]), flush=True)
SG = "%d %.3f" % (deb[-1], sum(P[n]["somme"] for n in noms)); FAIT = []                       # reprise : chaque etat fini est garde, un calcul interrompu repart de la
if os.path.exists(tmp + ".etapes.json"):
    j = json.load(open(tmp + ".etapes.json", encoding="utf-8"))
    if j["signature"] in (SG, "recupere"): VU = np.fromfile(tmp + ".vu", np.uint8); FAIT = j["fait"]; print("reprise apres", len(FAIT), "etats", flush=True)
for n1, n2 in ((int(O.get("n1", 64)), 0), (0, int(O.get("n2", 1000)))):
    if not n1 + n2: continue              # d'abord un tour rapide de tous les etats, puis beaucoup de rayons pour les seules faces encore jamais vues
    for nom, e in ETATS:
        if [nom, n1, n2] in FAIT: continue
        M = AF.etat(**e); T = np.concatenate([(P[n]["co"] @ M[P[n]["os"]][:3, :3].T + M[P[n]["os"]][:3, 3])[P[n]["tri"]] for n in noms]) * IN; dr = drap.copy(); dr[(VU == 1) | ((VU > 0) & (n1 == 0))] &= 251      # deja vue : plus a chercher (au premier tour, une face vue de l'interieur est encore cherchee de dehors)
        open(tmp + ".tri", "wb").write(np.int32(len(T)).tobytes() + T.astype(np.float32).tobytes()); dr.tofile(tmp + ".drap"); open(tmp + ".pts", "wb").write(np.int32(len(X)).tobytes() + (X * IN).astype(np.float32).tobytes())
        r = subprocess.run([os.path.join(ICI, "vus.exe"), "vus", tmp + ".tri", tmp + ".drap", tmp + ".oct", str(n1), str(n2), O.get("fils", "6"), tmp + ".pts"], capture_output=True, text=True, encoding="cp850"); assert r.returncode == 0, r.stdout + r.stderr
        q = np.fromfile(tmp + ".oct", np.uint8); q[(q == 1) & (n1 == 0)] = 3; VU = np.where(VU == 0, q, np.where((VU == 2) & (q == 1), 1, VU)).astype(np.uint8)      # 1 : bien vue de dehors ; 2 : vue seulement de l'interieur ; 3 : a peine, par une fente
        print("%-10s %s" % (nom, r.stdout.strip().split("\n")[-1]), flush=True)
        FAIT.append([nom, n1, n2]); VU.tofile(tmp + ".vu"); json.dump(dict(signature=SG, fait=FAIT), open(tmp + ".etapes.json", "w", encoding="utf-8"))
if O.get("oeil", "1") == "1":                                                      # troisieme passage : toutes les places ou un oeil peut aller (vues.oeil), pour les faces encore jamais vues ; les points choisis a la main en laissaient 4 124 de visibles
    import vues as VO
    CAB = np.concatenate([np.full(len(P[n]["tri"]), P[n]["module"] == "cabine") for n in noms])
    for nom, e in ETATS:
        if [nom, "oeil"] in FAIT: continue
        M = AF.etat(**e); T = np.concatenate([(P[n]["co"] @ M[P[n]["os"]][:3, :3].T + M[P[n]["os"]][:3, 3])[P[n]["tri"]] for n in noms]) * IN; dr = drap.copy(); dr[VU > 0] &= 251; dr[CAB] |= 16
        z, t = VO.oeil(T, dr, dossier=os.path.dirname(os.path.abspath(SORTIE)), fils=int(O.get("fils", "6"))); q = (z > 0) & (VU == 0); VU[q] = 2
        print("oeil %-10s %d faces rendues ; %s" % (nom, int(q.sum()), t.split("\n")[-1]), flush=True); FAIT.append([nom, "oeil"]); VU.tofile(tmp + ".vu"); json.dump(dict(signature=SG, fait=FAIT), open(tmp + ".etapes.json", "w", encoding="utf-8"))
for x in (".tri", ".drap", ".pts", ".oct", ".vu", ".etapes.json"):
    if os.path.exists(tmp + x): os.remove(tmp + x)
R = {}; S = {}; CODE = {}
for k, n in enumerate(noms):
    d = P[n]; g = np.zeros(d["n"], bool); v = np.full(d["n"], 9, np.uint8); w = VU[deb[k]:deb[k + 1]]; np.minimum.at(v, d["pol"], np.where(w > 0, w, 9).astype(np.uint8)); v[v == 9] = 3; CODE[n] = v      # le meilleur code des triangles de la face
    if d["atlas"] in ENTIERS or JF.JEUX.get(d["atlas"], {}).get("fige") or (SEUL and d["atlas"] not in SEUL): g[:] = True; v[:] = 1
    else:
        np.logical_or.at(g, d["pol"], w > 0)
        fl = np.repeat(np.arange(d["n"]), d["tot"]); s = np.zeros(len(d["co"]), bool); s[d["vi"][g[fl]]] = True; touche = np.zeros(d["n"], int); np.add.at(touche, fl, s[d["vi"]]); g |= (touche >= 2) & (d["aire"] < .6)      # une petite face qui touche une face vue par une arete est gardee : marge contre une erreur de tirage
    R[n] = g
    if n in VIEUX: R[n] = VIEUX[n] > 0; CODE[n] = np.where(VIEUX[n] > 0, VIEUX[n], 3).astype(np.uint8)
for n in P:
    if n.startswith(HORS): R[n] = np.zeros(P[n]["n"], bool); CODE[n] = np.full(P[n]["n"], 3, np.uint8)
fam = {}
for n, d in P.items(): fam.setdefault(d["jumeau"] or n, []).append(n)
for a, L in fam.items():                                                         # pieces jumelles : memes faces gardees partout, elles partagent leurs UV
    if len(L) > 1:
        g = np.logical_or.reduce([R[n] for n in L])
        c = np.minimum.reduce([CODE[n] for n in L])
        for n in L: R[n] = g; CODE[n] = c
S = {n: (P[n]["n"], P[n]["somme"]) for n in P}; np.savez_compressed(SORTIE, signature=json.dumps(S), **{n: np.where(R[n], CODE[n], 0).astype(np.uint8) for n in R})      # par face : 0 jamais vue, 1 bien vue de dehors, 2 vue seulement de l'interieur, 3 a peine
print("lettre  faces -> gardees   aire po2 -> gardee (bien vue de dehors, de l'interieur, a peine)")
for l in sorted({d["atlas"] for d in P.values()}):
    L = [n for n in P if P[n]["atlas"] == l]; print("  %s  %7d -> %7d   %8.0f -> %8.0f  (%6.0f %6.0f %6.0f)" % (l, sum(P[n]["n"] for n in L), sum(int(R[n].sum()) for n in L), sum(P[n]["aire"].sum() for n in L), sum(P[n]["aire"][R[n]].sum() for n in L), *[sum(P[n]["aire"][R[n] & (CODE[n] == c)].sum() for n in L) for c in (1, 2, 3)]))
vides = [n for n in P if not R[n].any()]; print("pieces entierement cachees :", vides); print("total : %d faces sur %d gardees, %.0f s" % (sum(int(g.sum()) for g in R.values()), sum(len(g) for g in R.values()), time.time() - T0), flush=True)
