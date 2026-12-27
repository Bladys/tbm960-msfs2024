# les exporteurs du nez laissent les pieces que le fuselage remplace, quand le projet contient TBM960_FUSELAGE.blend ; jante du train plus ronde au troisieme niveau
import ast, os, sys
D = sys.argv[1]


class F:
    def __init__(s, n): s.n = n; s.p = os.path.join(D, n); b = open(s.p, "rb").read(); s.crlf = b"\r\n" in b; s.t = b.decode("utf-8").replace("\r\n", "\n"); s.k = 0
    def r(s, a, b, k=1):
        c = s.t.count(a); assert c == k, (s.n, "attendu %d, trouve %d" % (k, c), a[:140]); s.t = s.t.replace(a, b); s.k += k; return s
    def ecrit(s): ast.parse(s.t); open(s.p, "wb").write((s.t.replace("\n", "\r\n") if s.crlf else s.t).encode("utf-8")); print("%-28s %d corrections" % (s.n, s.k))


M = F("exporter_moteur.py")
M.r('FIXE = [n for n in CAPOT if SRC[n]["os"] == "FIXE" and n not in AMORCE]\n', 'FIXE = [n for n in CAPOT if SRC[n]["os"] == "FIXE" and n not in AMORCE]\nAVEC_FUS = os.path.exists(os.path.join(PROJET, "TBM960_FUSELAGE.blend"))      # avion complet : la peau du fuselage remplace l\'amorce, a tous les niveaux\n')
M.r('groupe(lots["AMORCE_FUSELAGE"], "AMORCE_FUSELAGE", coll, R, Matrix(), q, NIV_K, False)', 'AVEC_FUS or groupe(lots["AMORCE_FUSELAGE"], "AMORCE_FUSELAGE", coll, R, Matrix(), q, NIV_K, False)')
M.r("  TBM960_CAPOT  : CAPOT_FIXE, AMORCE_FUSELAGE, PORTE_G", "  TBM960_CAPOT  : CAPOT_FIXE, AMORCE_FUSELAGE (sans le fuselage seulement), PORTE_G")
M.ecrit()

T = F("exporter_train.py")
T.r('VENTRE = [n for n in G["FIXE"] if n.startswith("VENTRE_ARRIERE")]; ', 'if os.path.exists(os.path.join(PROJET, "TBM960_FUSELAGE.blend")): G["FIXE"] = [n for n in G["FIXE"] if n not in MV.REMPLACEES]      # avion complet : la peau du fuselage, son panneau de filtre et ses vis prennent la place\nVENTRE = [n for n in G["FIXE"] if n.startswith("VENTRE_ARRIERE")]; ')
T.r("FUSION = {3:", "NIV_JANTE = dict(NIV, petit=(0, .45, .8, 3.2, 8), surface=(0, .25, .9, 14, 60), arete=(0, .55, .80, 3.2, 7.0), mini=(1, .16, .035, .010, .003))      # une jante a six pans se voyait au troisieme niveau\nFUSION = {3:")
T.r('E.groupe(G["ROUE"], "ROUE_DETAIL", coll, V["ROUE"], q, NIV)', 'E.groupe(G["ROUE"], "ROUE_DETAIL", coll, V["ROUE"], q, NIV_JANTE)')
T.r("VENTRE_ARRIERE_MESH, le morceau de ventre qui porte l'arriere du puits, est un noeud a part : le fuselage le remplace.", "VENTRE_ARRIERE_MESH, le morceau de ventre qui porte l'arriere du puits, est un noeud a part : il n'est exporte que si le projet n'a pas de fuselage.")
T.ecrit()

V = F("mouvement_train.py")
V.r('ANIMATIONS = dict(G="TRAIN_AVANT", D="TRAIN_AVANT_DIRECTION", R="TRAIN_AVANT_ROUE")', 'ANIMATIONS = dict(G="TRAIN_AVANT", D="TRAIN_AVANT_DIRECTION", R="TRAIN_AVANT_ROUE")\nREMPLACEES = ("VENTRE_ARRIERE", "VENTRE_PANNEAU_PURGE", "VENTRE_VIS")      # pieces provisoires du ventre : l\'avion complet montre a leur place la peau du fuselage, son panneau de filtre et ses vis')
V.ecrit()
D_ = F("visionneur_donnees.py")
D_.r('not (AVEC_FUS and o.name == "VENTRE_ARRIERE")', 'not (AVEC_FUS and o.name in MV.REMPLACEES)')
D_.ecrit()
S = F("assembler.py")
S.r('for n in ("VIROLE_AR", "VIROLE_AR_INT", "VIS_VIROLE_AR", "VENTRE_ARRIERE"):', 'for n in ("VIROLE_AR", "VIROLE_AR_INT", "VIS_VIROLE_AR") + MVT.REMPLACEES:')
S.r('    import articulation_fus as AF\n    from exportation import vers_blender, IN, A_\n', '    import articulation_fus as AF, mouvement_train as MVT\n    from exportation import vers_blender, IN, A_\n')
S.ecrit()
