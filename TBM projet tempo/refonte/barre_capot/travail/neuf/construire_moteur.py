# -*- coding: utf-8 -*-
"""Construit le fichier maitre du moteur PT6E-66XT, de son entourage et du capot du TBM 960.
blender --background --python construire_moteur.py -- <dossier de travail> [brut]
brut : s'arrete avant le rangement des UV (controles de collisions et rendus d'essai)."""
import sys, os, math, json, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from geo import *
from formes import *
import cotes_moteur as K
import atlas as AT, decors as DE
import pieces_moteur as PM, pieces_alentour as PA, pieces_capot as PC

ARGS = sys.argv[sys.argv.index("--") + 1:]
SORTIE = ARGS[0]; BRUT = len(ARGS) > 1 and ARGS[1] == "brut"
T0 = time.time()
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
SC = bpy.context.scene
PIECES = []
DEPLIES = {"PLENUM", "CONDUIT_ADMISSION"}                                      # solides booleens redeplies par coutures
import geo as GEO_; GEO_.SENS_SUIT = True                                     # la marque de garde_sens suit les faces a travers T, + et somme


def collection(nom, parent=None):
    c = bpy.data.collections.get(nom)
    if c is None:
        c = bpy.data.collections.new(nom); (parent or SC.collection).children.link(c)
    return c


def enregistre(o, nom, groupe, libelle, ref="", eclate=(0, 0, 0), atlas="M", densite=1.0, os_="FIXE", coupe=0):
    o.name = nom; o.data.name = nom
    for c in list(o.users_collection):
        c.objects.unlink(o)
    collection(groupe).objects.link(o)
    o["groupe"] = groupe; o["os"] = os_; o["libelle"] = libelle; o["ref"] = str(ref); o["repere"] = "helice"; o["eclate"] = [float(x) for x in eclate]; o["atlas"] = atlas; o["densite"] = densite; o["coupe"] = int(coupe)
    PIECES.append(o); return o


def pose(p, nom, *a, **k):
    return enregistre(p if hasattr(p, "data") else objet(p, nom, angle=getattr(p, "angle", 35.0)), nom, *a, **k)


def poses(ps, noms, *a, **k):
    for p, (n, lib) in zip(ps, noms):
        pose(p, n, a[0], lib, *a[1:], **k)


# ================================================================== 1. moteur PT6E-66XT
def z(d):
    return (0, 0, -float(d))


M = "MOTEUR"; P = PM
pose(P.arbre_helice(), "ARBRE_HELICE", M, "Arbre d'hélice et sa bride, huit boulons", "[O] EASA P.136", z(12), os_="ARBRE")
pose(P.nez_reducteur(), "NEZ_REDUCTEUR", M, "Couvercle du roulement de butée et bride avant du réducteur", "[P]", z(15))
pose(P.carter_reducteur(), "CARTER_REDUCTEUR", M, "Carter du réducteur planétaire à deux étages (1 : 15,5 environ)", "[O] [P]", z(18))
pose(P.boulons_bride_a(), "BOULONS_BRIDE_A", M, "Boulons de la bride du réducteur", "[P]", z(18))
pose(P.couvercles_lateraux(), "COUVERCLES_LATERAUX", M, "Semelles d'accessoires latérales du réducteur", "[P]", (0, 0, -18))
pose(P.brides_reducteur(), "BRIDES_REDUCTEUR", M, "Capteurs, bouchons et raccords du réducteur", "[P]", z(18))
pose(P.bride_arriere(), "BRIDE_ARRIERE", M, "Bride arrière du réducteur et anneau de levage", "[P]", z(21))
pose(P.capteurs_beta(), "CAPTEURS_BETA", M, "Capteurs de régime et de pas, face à l'anneau bêta denté", "[P] [H]", z(13))
pose(P.regulateur_helice(), "REGULATEUR_HELICE", M, "PCU : régulateur d'hélice et de survitesse, piloté par l'EPECS", "[P] [PIM]", (0, 14, -18))
pose(P.capteur_couple(), "CAPTEUR_COUPLE", M, "Capteur de couple et ses tuyauteries", "[P] [PIM]", (-14, 0, -18))
pose(P.balais_degivrage(), "BALAIS_DEGIVRAGE", M, "Porte-balais du dégivrage électrique des pales", "[H] principe, position [E]", (-10, -6, -10))
pose(P.detecteur_limaille(), "DETECTEUR_LIMAILLE", M, "Détecteur magnétique de limaille du réducteur", "[PIM]", (0, -8, -18))
pose(P.conduit(), "CONDUIT_ECHAPPEMENT", M, "Conduit d'échappement, deux sorties latérales", "[P]", z(28))
pose(P.cone_interne(), "TURBINE_PUISSANCE", M, "Cône interne et sortie de la turbine de puissance (deux étages)", "[P] [O]", z(31))
pose(P.ferrures_conduit(), "FERRURES_CONDUIT", M, "Platine et tube au-dessus du conduit", "[P]", z(28))
pose(P.bride_c(), "BRIDE_C", M, "Bride C : jonction section de puissance / générateur de gaz", "[P]", z(34))
pose(P.carter_gaz(), "CARTER_GAZ", M, "Carter du générateur de gaz : chambre annulaire et turbine à un étage", "[P] [O]", z(38))
poses(P.injecteurs(), (("INJECTEURS", "Quatorze injecteurs de carburant"), ("RAMPES_CARBURANT", "Double rampe de carburant")), M, "[P]", z(38))
pose(P.allumeurs(), "ALLUMEURS", M, "Deux allumeurs haute énergie", "[P] [PIM]", z(38))
for i, (f, d) in enumerate(((P.cloison_1, 43), (P.cloison_2, 45), (P.cloison_3, 47))):
    pose(f(), "CLOISON_MOTEUR_%d" % (i + 1), M, "Écran de tôle du moteur, n° %d" % (i + 1), "[P]", z(d))
pose(P.anneau_fixation(), "ANNEAU_FIXATION", M, "Anneau de fixation au bâti, quatre plages de vis", "[P]", z(44))
pose(P.vis_anneau(), "VIS_ANNEAU", M, "Vis de l'anneau de fixation", "[P]", z(44))
pose(P.carter_compresseur(), "CARTER_COMPRESSEUR", M, "Carter du compresseur : quatre étages axiaux et un centrifuge", "[O] [P]", z(49))
pose(P.bossage_p3(), "PRISE_P3", M, "Prise de pression P3", "[P]", (0, 8, -49))
pose(P.vanne_decharge(), "VANNE_DECHARGE", M, "Vanne de décharge du compresseur", "[P]", (-12, 0, -49))
poses(P.joints_bleus(), (("JOINT_ENTREE_AV", "Joint silicone avant de l'entrée d'air"), ("JOINT_ENTREE_AR", "Joint silicone arrière de l'entrée d'air")), M, "[P]", z(55))
pose(P.grille(), "GRILLE_ENTREE", M, "Tamis de protection de l'entrée d'air", "[P]", z(57), atlas="G")
pose(P.entree_air(), "ENTREE_AIR", M, "Carter d'entrée d'air et premier étage du compresseur", "[P]", z(57))
pose(P.reservoir(), "RESERVOIR_HUILE", M, "Réservoir d'huile intégré, 12 litres", "[P] [PIM]", z(64))
pose(P.voyant(), "VOYANT_HUILE", M, "Voyant du niveau d'huile", "[PIM]", (12, 0, -64))
pose(P.platines_droites(), "PLATINES_DROITES", M, "Platines de raccordement du réservoir", "[P]", (-8, 0, -64))
pose(P.bouchon_huile(), "BOUCHON_HUILE", M, "Remplissage d'huile, bouchon et jauge", "[P] [PIM]", (0, 10, -64))
pose(P.boitier_accessoires(), "BOITIER_ACCESSOIRES", M, "Boîtier d'accessoires (AGB)", "[P]", z(72))
pose(P.regulateur_carburant(), "REGULATEUR_CARBURANT", M, "FCU : régulateur de carburant et alternateur à aimants", "[P] [PIM]", (-6, 0, -84))
pose(P.echangeur_huile(), "ECHANGEUR_HUILE", M, "Réchauffeur de carburant par l'huile", "[P]", (-6, -10, -78))
pose(P.pompe_recuperation(), "POMPE_RECUPERATION", M, "Pompe de récupération d'huile", "[P]", (0, -14, -78))
pose(P.tubes_huile(), "TUBES_HUILE", M, "Retours d'huile du réducteur, côté gauche", "[P]", (16, 0, -44))
pose(P.tubes_droite(), "TUBES_DROITE", M, "Drains et pressurisation des joints, côté droit", "[P]", (-16, 0, -44))
pose(P.raccords_superieurs(), "RACCORDS_SUPERIEURS", M, "Raccords et sonde au sommet du boîtier d'accessoires", "[P]", (0, 8, -76))
poses(P.harnais(), (("FAISCEAUX", "Faisceaux électriques du moteur"), ("COLLIERS", "Colliers des faisceaux"), ("CONNECTEURS", "Connecteurs du moteur")), M, "[P] tracé arrière adapté au plénum", (0, 0, -44))
pose(P.boitier_allumage(), "BOITIER_ALLUMAGE", M, "Boîtier d'allumage, sur la cloison pare-feu", "[P] position [E]", z(100))
print("moteur : %.1f s, %d objets" % (time.time() - T0, len(PIECES)), flush=True)

# ================================================================== 2. entourage
A = "ENTOURAGE"; P = PA; k = dict(atlas="N")
poses(P.bati_moteur(), (("BATI_MOTEUR", "Bâti moteur en tubes d'acier soudés"), ("SILENTBLOCS", "Silentblocs et ferrures de fixation")), A, "[V]", (0, 0, -50), **k)
pose(P.rubans_bati(), "RUBANS_BATI", A, "Rubans, colliers et ligne inox portés par le bâti", "[V]", (0, 0, -50), **k)
a, b = P.plenum()
pose(a, "PLENUM", A, "Plénum : étanche l'entrée d'air du moteur", "[V]", (0, 0, -62), **k); pose(b, "PLENUM_RACCORD", A, "Raccord inférieur et collerettes du plénum", "[V]", (0, 0, -62), **k)
pose(P.tubes_prelevement(), "TUBES_PRELEVEMENT", A, "Tubes de prélèvement d'air du compresseur (pressurisation)", "[V] [PIM]", (24, 0, -50), **k)
pose(P.colliers_prelevement(), "COLLIERS_PRELEVEMENT", A, "Colliers en V et joints à rotule", "[V]", (24, 0, -50), **k)
pose(P.vannes_prelevement(), "VANNES_PRELEVEMENT", A, "Vannes de prélèvement et actionneur électrique", "[V]", (28, 0, -50), **k)
pose(P.ferrures_vertes(), "FERRURES_VERTES", A, "Ferrures support, primaire vert", "[V]", (22, 0, -50), **k)
a, b = P.caisson(); pose(a, "CAISSON_ISOLE", A, "Caisson de la batterie, habillé d'une feuille d'inox gaufrée", "[V]", (30, -10, -60), atlas="W"); pose(b, "CAISSON_FERRURES", A, "Ourlets, prises et ferrures du caisson de la batterie", "[V]", (30, -10, -60), **k)
pose(P.alternateur_secours(), "ALTERNATEUR_SECOURS", A, "Génératrice de secours", "[V] [PIM]", (16, 0, -68), **k)
pose(P.compresseur_clim(), "COMPRESSEUR_CLIM", A, "Compresseur de climatisation", "[V] [PIM]", (6, 18, -66), **k)
pose(P.bras_tendeur(), "BRAS_TENDEUR", A, "Bras et bielle de réglage des courroies", "[V]", (12, 10, -66), **k)
pose(P.demarreur_generateur(), "DEMARREUR_GENERATEUR", A, "Démarreur-générateur principal", "[PIM] position [E]", (0, 0, -92), **k)
pose(P.courroies(), "COURROIES", A, "Courroies de l'alternateur et du compresseur", "[E]", (4, 4, -80), **k)
poses(P.durites(), (("GAINES_ANTIFEU", "Gaines anti-feu orange"), ("GAINES_ANNELEES", "Gaines d'air annelées"), ("TRESSES", "Faisceaux sous tresse verte"), ("COLLIERS_DURITES", "Colliers des gaines")), A, "[V]", (18, 6, -60), **k)
pose(P.faisceaux_cloison(), "FAISCEAUX_CLOISON", A, "Faisceaux du moteur vers le calculateur", "[E]", (-4, -8, -70), **k)
pose(P.boitiers_divers(), "BOITIERS_DIVERS", A, "Boîtier électronique, miroir de lecture d'huile", "[V]", (4, 16, -70), **k)
pose(P.vanne_cloison(), "VANNE_CLOISON", A, "Vanne noire de la cloison, sa ferrure ; soufflet derrière l'alternateur", "[V] fonction du soufflet non identifiée", (16, 4, -86), **k)
pose(P.radiateur_huile(), "RADIATEUR_HUILE", A, "Radiateur d'huile, bloc thermostatique et boîte à air", "[PIM] position [E]", (14, -22, -56), **k)
pose(P.climatisation_droite(), "CONDENSEUR_CLIM", A, "Condenseur de climatisation, sa grille et sa soufflante", "[PIM] position [E]", (-28, -6, -56), **k)
a, b = P.conduit_admission()
pose(a, "CONDUIT_ADMISSION", A, "Conduit d'admission d'air, de la lèvre au plénum", "[PIM] [D]", (0, -26, -30), **k); pose(b, "CONDUIT_BRIDES", A, "Brides du conduit d'admission", "[E]", (0, -26, -30), **k)
o = pose(P.tuyere(), "TUYERE_ADMISSION", A, "Tuyère d'entrée en composite tissé, sa bague et sa couronne", "[V]", (0, -36, -8), **k); u = np.empty(len(o.data.loops) * 2, np.float32); o.data.uv_layers["UVMap"].data.foreach_get("uv", u); o.data.uv_layers.new(name="TISSU").data.foreach_set("uv", u); o.data.uv_layers.active = o.data.uv_layers["UVMap"]      # trame du tissu, en pouces
pose(P.equipements_prise(), "EQUIPEMENTS_PRISE", A, "Équerre, pattes, embouts et rivets au fond de la prise d'air", "[V] fonction des embouts non identifiée", (0, -26, -30), **k)
pose(P.degivrage_levre(), "DEGIVRAGE_LEVRE", A, "Réchauffage de la lèvre par les gaz d'échappement", "[PIM] principe, tracé [E]", (0, -20, 6), **k)
poses(P.separateur(), (("VOLETS_SEPARATEUR", "Volets du séparateur inertiel"), ("VERIN_SEPARATEUR", "Vérin électrique et tringlerie du séparateur")), A, "[PIM]", (0, -26, -30), **k)
pose(P.sorties_separateur(), "SORTIES_SEPARATEUR", A, "Dérivation du séparateur inertiel : chambre et ses deux gaines vers les trous ronds du ventre", "[PIM] principe, tracé [E]", (0, -34, -44), densite=.6, **k)
pose(P.cloison_pare_feu(), "CLOISON_PAREFEU", A, "Cloison pare-feu", "[V] forme [D]", z(98), densite=.55, **k)
pose(P.longeron(), "POUTRE_CENTRALE", A, "Poutre centrale, charnières des portes", "[V]", (0, 20, -50), **k)
print("entourage : %.1f s, %d objets" % (time.time() - T0, len(PIECES)), flush=True)

# ================================================================== 3. capot, prise d'air, echappements
G = "CAPOT"; P = PC


def joint(objs, nom):
    """Reunit plusieurs objets en un seul."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); objs[0].name = nom; return objs[0]


def separe(o, fin):
    """Detache les faces de la finition donnee dans un nouvel objet."""
    i = [k for k, m in enumerate(o.data.materials) if m.name == fin]
    if not i:
        return None
    q = o.copy(); q.data = o.data.copy(); SC.collection.objects.link(q)
    for ob, garde in ((o, False), (q, True)):
        bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.material_index in i) != garde], context="FACES"); bm.to_mesh(ob.data); bm.free()
        us = sorted({p.material_index for p in ob.data.polygons}); ms = [ob.data.materials[k] for k in us]; idx = np.zeros(len(ob.data.polygons), np.int32); ob.data.polygons.foreach_get("material_index", idx)
        ob.data.materials.clear()
        for m in ms:
            ob.data.materials.append(m)
        ob.data.polygons.foreach_set("material_index", np.searchsorted(us, idx).astype(np.int32)); ob.data.update()
    return q


LIB = dict(CAPOT_AV_SUP=("Capot avant supérieur", (0, 42, 0), "FIXE"), CAPOT_AV_INF=("Capot avant inférieur : menton, écopes, prise d'air", (0, -46, 0), "FIXE"), PORTE_G=("Porte supérieure gauche", (44, 22, -20), "PORTE_G"),
           PORTE_D=("Porte supérieure droite", (-44, 22, -20), "PORTE_D"), BANDE_CENTRALE=("Bande centrale entre les portes", (0, 48, -20), "FIXE"), CAPOT_INF=("Capot inférieur : ouverture du train avant, entrée NACA gauche, joints à vis quart de tour", (0, -52, -20), "FIXE"),
           VIROLE_AR=("Amorce du fuselage derrière le joint", (0, 0, -100), "FIXE"))
REF = None if BRUT else AT.Peau(PC)                     # surface de reference de la peau, pour les UV
pan = P.panneaux(); vis = P.visserie_capot(); loq = P.loquets(); dedans = {"PORTE_G": P.raidisseurs(1), "PORTE_D": P.raidisseurs(-1)}
for nom, o in pan.items():
    lib, ec, os_ = LIB[nom]; i = separe(o, "composite_int")
    pose(o, nom, G, lib, "[D] [F]", ec, "K", 1.0, os_)
    s = [objet(q, "q") for q in (vis[nom],) if len(q.f)] + ([objet(loq[nom], "q")] if nom in loq else [])
    if s:
        pose(joint(s, "v"), "VIS_" + nom, G, "Visserie et loquets — " + lib.lower(), "[F] [D]", ec, "K", 1.0, os_)
    if nom in dedans:                                     # portes : toute la face interieure vient de raidisseurs() (nervures, retour sur le chant, charniere, crochet du milieu, coupelle) ; la face interieure grossiere du panneau ne sert plus
        if i is not None: bpy.data.objects.remove(i)
        pose(dedans[nom], nom + "_INT", G, "Dedans de la " + lib.lower() + " : nervures, raidisseur du bord libre, feuille de charnière, crochet du milieu", "[V] à gauche ; droite par symétrie [E]", ec, "I", 1.0, os_)
    elif i is not None:
        if REF:
            AT.interieur_capot([i], REF)
        pose(joint([i], "i"), nom + "_INT", G, "Face intérieure — " + lib.lower(), "[V]", ec, "I", 1.0, os_)
a, b = P.cadre_joints()
pose(a, "CADRE_PORTES", G, "Encadrement des portes, cornières et primaire", "[V]", (0, 0, -20), "I", 1.0); pose(b, "JOINT_ROUGE", G, "Joint silicone rouge et ses languettes", "[V]", (0, 0, -20), "I", 1.0)
pose(P.levre(), "LEVRE_POLIE", G, "Lèvre de prise d'air, dégivrée par les gaz d'échappement", "[D] [F] [V] [PIM]", (0, -46, 14), "K", 1.0)
pose(P.col_prise(), "COL_PRISE", G, "Tôle polie entre le cône et la lèvre", "[V] [D]", (0, -30, 24), "K", 1.0)
for c, nom, cote in ((1, "G", "gauche"), (-1, "D", "droit")):
    pose(P.echappement(c), "ECHAPPEMENT_" + nom, G, "Tube d'échappement " + cote, "[D] [F]", (c * 34, 0, 0), "K", 1.0)
    pose(P.bride_echappement(c), "BRIDE_ECHAPPEMENT_" + nom, G, "Bride du tube d'échappement " + cote, "[P]", (c * 20, 0, -14), "K", .8)
    pose(P.joint_decoupe(c), "JONC_ECHAPPEMENT_" + nom, G, "Jonc de protection de la découpe d'échappement", "[F]", (c * 10, -46, 0), "K", .5)
pose(P.lames_ecopes(), "LAMES_ECOPES", G, "Lames horizontales à l'entrée des deux conduits latéraux", "[V] vue de face", (0, -34, -16), "I", .6)
pose(P.ouies_ventre(), "OUIES_VENTRE", G, "Ouïes de ventilation du ventre, trois par côté, et bagues des deux sorties rondes du séparateur", "[A] [V]", (0, -56, -20), "K", .8)
pose(P.goulotte_ventre(), "GOULOTTE_VENTRE", G, "Goulotte de sortie d'air du côté droit, son conduit et son volet", "[A] [V]", (-6, -58, -20), "K", 1.0)
pose(P.purges(), "DRAINS", G, "Mât de drainage, tube blanc et purge, à gauche sous le ventre", "[A]", (0, -60, -20), "K", .8)
TIR = {}
for c, nom, cote in ((1, "G", "gauche"), (-1, "D", "droite")):
    p, t_, T_ = P.tirant_porte(c); q, ax, ang, L = T_["q"], T_["ax"], T_["ang"], T_["L"]
    pose(p, "TIRANT_" + nom, G, "Fût du tirant télescopique de la porte " + cote, "[V] cote gauche ; droite par symétrie [E]", LIB["PORTE_" + nom][1], "I", 1.6, "TIRANT_" + nom)
    pose(t_, "TIGE_" + nom, G, "Tige coulissante du tirant : crochet vert en Z qui entre dans le gros tube blanc du bâti, épingle, câble", "[V] cote gauche ; droite par symétrie [E]", LIB["PORTE_" + nom][1], "I", 2.2, "TIGE_" + nom)      # rivets, epingle et cable de 1 a 3 mm, vus a 30 cm : deux fois plus de pixels
    pose(P.ferrures_tirant(c), "FERRURE_TIRANT_" + nom, G, "Chape du tirant et agrafe de rangement, sur la porte " + cote, "[E]", LIB["PORTE_" + nom][1], "I", 1.4, "PORTE_" + nom)
    TIR[c] = dict(pivot=list(map(float, q)), axe=list(map(float, ax)), angle=ang, longueur=L, direction=list(map(float, T_["d0"])), course=float(T_["course"]), **T_["temps"])      # temps et quart de tour de la barre : articulations.py
    pal, TIR[c]["palettes"] = P.palettes(c)      # palettes des deux loquets, dressees porte ouverte
    for n_, p in pal: pose(p, n_ + "_" + nom, G, "Palette du loquet %s de la porte %s : plaques, profil en U et crochet" % ("arrière" if n_.endswith("AR") else "avant", cote), "[V] 934 à gauche, à l'avant ; les autres [E]", LIB["PORTE_" + nom][1], "K", 1.3, n_ + "_" + nom)
print("capot : %.1f s, %d objets" % (time.time() - T0, len(PIECES)), flush=True)

if not BRUT:
    # ============================================================== 4. plaques et etiquettes, collees sur leur piece
    for d in DE.DECORS:
        q = d["sur"]; o = bpy.data.objects[q]
        if d["o"] is None:                                         # position donnee par la peau du capot
            l = PC.abscisse(d["s"], y=d["y"]) if d.get("y") else PC.abscisse(d["s"], x=d["u"]); n = PC.normale(d["s"], l, 1); dedans_ = q.endswith("_INT")
            M_ = repere(PC.pt(d["s"], l, 1, PC.EP if dedans_ else 0), -n if dedans_ else n, (0, 0, -1))
        else:
            M_ = repere(d["o"], d["n"], d["x"])
        joint([o, AT.pose_decor(o, d, M_)], q); o.data.uv_layers.active = o.data.uv_layers["UVMap"]; o.data.uv_layers["UVMap"].active_render = True

    # ============================================================== 5. UV : un atlas par famille, normales ponderees
    import coques_moteur as CM, faces_moteur as FM, rangement_moteur as RM, articulations as AR
    SC["portes"] = json.dumps({c: dict(point=list(map(float, PC.charniere(c)[0])), axe=list(map(float, PC.charniere(c)[1])), angle=PC.OUVERTURE_PORTE, tirant=TIR[c]) for c in (1, -1)}); ART = AR.liste(SC["portes"]); os.makedirs(SORTIE, exist_ok=True)
    # finesse des textures : d'abord la distance de l'oeil (attribut pres, faces_moteur.py) ; ici, seulement ce qui s'en ecarte. Les pieces unies en demandent moins, les tresses, etiquettes et petits filets davantage.
    DENS = dict(CLOISON_PAREFEU=.75, CONDUIT_ADMISSION=.7, CONDUIT_BRIDES=.8, RADIATEUR_HUILE=.85, CONDENSEUR_CLIM=.8, TURBINE_PUISSANCE=.7, ENTREE_AIR=.8, TUYERE_ADMISSION=1.2, EQUIPEMENTS_PRISE=1.2, VOLETS_SEPARATEUR=.7, VIROLE_AR_INT=.4, TRESSES=1.15, CONNECTEURS=1.15, BATI_MOTEUR=1.1, VANNES_PRELEVEMENT=1.1)
    for n, x in DENS.items():
        if n in bpy.data.objects:
            bpy.data.objects[n]["densite"] = x
    CM.oriente(PIECES, SORTIE, lambda o: FM.pose(o, ART, 100))                 # aucune coque ouverte ne montre son mauvais cote
    for n in sorted(DEPLIES):
        if n in bpy.data.objects:
            print("  depliage", n, AT.deplie(bpy.data.objects[n]))
    RAPIDE = int(os.environ.get("ATLAS", "4096")) < 4096 and os.environ.get("FACES") != "1"      # essai d'un auteur (outils/essai_moteur.sh, 1024 ou 2048) : ni tri des faces vues ni rangement serre, une a huit minutes de moins ; la fabrication finale fait tout
    FM.ecrit(PIECES, FM.sans_calcul(PIECES) if RAPIDE else FM.calcule(PIECES, SC["portes"], SORTIE, PC)[0])          # faces que quelqu'un peut voir : attributs vue, puits, vu3, vup, pres
    for o in PIECES:
        if len(o.data.polygons):
            RM.copie_pouces(o); AT.normales_ponderees(o)
    print("petites aretes adoucies :", RM.adoucit(PIECES))
    g = bpy.data.objects["GRILLE_ENTREE"].data; C_ = AT.coins(g); u = 2 * math.pi * K.R_GRILLE; AT.ecrit_uv(g, C_["uv"] * [round(u / .22) * .22 / u / 3.52, 1 / 3.52])      # texture de 16 x 16 mailles
    g = bpy.data.objects["CAISSON_ISOLE"].data; AT.ecrit_uv(g, AT.coins(g)["uv"] * [1 / 2.0, 1 / 2.08])                                                                    # motif de 16 x 16 bossages, quinconce
    PEAU = [bpy.data.objects[n] for n in ("CAPOT_AV_SUP", "CAPOT_AV_INF", "PORTE_G", "PORTE_D", "BANDE_CENTRALE", "CAPOT_INF", "VIROLE_AR")]
    reste, pose_, ppi = AT.peau_capot(PEAU, PC, REF, 4096)
    print("peau du capot : %.2f px/in, demi-tour maximal %.1f in" % (ppi, REF.lmax), {o.name: round(100 * m.mean()) for o, m in reste.items()}, "% des faces rangees a part")
    de = lambda L: [(o, reste.get(o)) for o in PIECES if o["atlas"] == L and len(o.data.polygons)]
    PLANCHES = {L: RM.range_moteur(n, de(L), 0, 0, 4096, h_, 4096, dossier=SORTIE, essais=4 if RAPIDE else 9) for L, n, h_ in (("M", "MOTEUR", 4096), ("N", "ALENTOUR", 4096), ("I", "CAPOT_INT", 4096), ("K", "CAPOT", 2048))}      # CAPOT : la peau peinte garde la moitie haute
    for o in PEAU:
        AT.finit_peau(o, reste[o], pose_[o])
    print("faces cachees repliees sur leur voisine :", sum(RM.replie(o, reste.get(o)) for o in PIECES if o["atlas"] in "MNIK" and len(o.data.polygons)))
    SC["peau_ppi"] = ppi; SC["planches"] = json.dumps({L: dict(d, taille=4096) for L, d in PLANCHES.items()})

# ventre du capot arrondi, en dernier : les UV et les normales sont deja faites et suivent
import bombe_ventre
print("ventre arrondi :", {n: round(d, 2) for n, d in bombe_ventre.applique(PIECES, PC).items()})
bilan = {}
for o in PIECES:
    o.data.calc_loop_triangles(); bilan[o["groupe"]] = bilan.get(o["groupe"], 0) + len(o.data.loop_triangles)
print("triangles", bilan, sum(bilan.values()), "plus lourds", sorted(((len(o.data.loop_triangles), o.name) for o in PIECES), reverse=True)[:14])
SC.unit_settings.system = "METRIC"; SC.unit_settings.length_unit = "MILLIMETERS"; SC["source"] = "PT6E-66XT, entourage et capot du TBM 960"
SC["portes"] = json.dumps({c: dict(point=list(map(float, PC.charniere(c)[0])), axe=list(map(float, PC.charniere(c)[1])), angle=PC.OUVERTURE_PORTE, tirant=TIR[c]) for c in (1, -1)})
os.makedirs(SORTIE, exist_ok=True); bpy.context.preferences.filepaths.save_version = 0
if not BRUT:
    FM.garde(PIECES, os.path.join(SORTIE, "faces_vues.npz"))                    # ce qui a ete fabrique, pour le controle apres l'export
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SORTIE, "moteur0.blend" if BRUT else "moteur1.blend"), compress=True)
print("fini en %.1f s" % (time.time() - T0))
