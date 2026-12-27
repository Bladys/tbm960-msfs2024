D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/peau_livree/src/"
def lot(f, R):
    s=open(D+f,encoding="utf-8",newline="").read()
    for a,b in R:
        assert s.count(a)==1,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(D+f,"w",encoding="utf-8",newline="").write(s); print(f,"ok",len(R))
lot("cotes_fuselage.py",[
 ("JOINTS_TRANSVERSAUX = (-94.9, -106.4, -146.1, -170.5, -274.1, -344.9)                # joints transversaux visibles (bras 3,51 3,80 4,81 5,43 8,06 9,86) [R]",
  "JOINTS_TRANSVERSAUX = ((-146.1, -146.8), (-170.5, -170.5))                            # joints transversaux visibles, (a gauche, a droite) (bras 4,81 5,43) [R] ; a droite le premier est .7 po plus en arriere [M] N961PG. Rien a -94,9 ni -106,4 (N330KT, F-HAHF, N961PG, tole nue d'usine) ; -274,1 et -344,9 sont mastiques et peints : invisibles sur F-HAHF, N330KT, N960DH et N961PG [M]"),
])
lot("pieces_fus_peau.py",[
 ("jeu de .028 po [M].\"\"\"","jeu de .063 po : la fente vue fait .12 po (N330KT, .11 a .12) [M].\"\"\""),
 ("np.maximum(69.40, 69.65 + .039 * y) - .028","np.maximum(69.40, 69.65 + .039 * y) - .063"),
 ("    o = T.tole(nom, k, C, H, d0=-F.EP_PEAU,","    o = T.tole(nom, k, T.decale(C, .003), H, d0=-F.EP_PEAU,"),
 ("def vis_panneau_droit(d=.36):","def fond_purge():\n    \"\"\"cuvette noire derriere le trou de la purge : le ventre reste ferme quand le fuselage est vu sans le train. Elle entoure la cuvette de la piece du train (rayon .92, fond a -.48) sans la toucher [D].\"\"\"\n    k = T.Carte(T0[\"V\"]); M = T.reperes(k, k.dessous([PURGE[:2]]))[0]; r = PURGE[2] + .02; return revolution([(-.62, 0), (-.62, r + .06), (-.058, r + .06), (-.058, r), (-.58, r), (-.58, 0)], 24, \"interieur_noir\").T(M)\n\n\ndef vis_panneau_droit(d=.36):"),
 ("LISSES = (4.3, -4.9, -9.2, 14.2, 24.0)","MASTIQUES = (-274.1, -344.9)                                                     # raccords des troncons arriere, mastiques et peints : ni trait ni rivets visibles (F-HAHF, N330KT, N960DH, N961PG, N14NX) [M]\nLISSES = (4.3, -4.9, -9.2, 14.2, 24.0)"),
 ("def _anneau(a, da=0.0):\n    r = float(T.demi(a)); n = int(2 * r / .7); return np.linspace(-PI, PI, n), np.full(n, a + da)",
  "def _anneau(a, da=0.0, ad=None):\n    \"\"\"tour complet de la section a ; ad : abscisse sur le flanc droit si elle differe, rejointe doucement par le toit et par le ventre.\"\"\"\n    r = float(T.demi(a)); n = int(2 * r / .7); t = np.linspace(-PI, PI, n); return t, a + da + ((a if ad is None else ad) - a) * np.interp(np.sin(t), [-.5, .5], [1, 0])"),
 ("    for a in F.JOINTS_TRANSVERSAUX:\n        J(*_anneau(a))\n        for d in (.47, -.47): R(*_anneau(a, d), pas=19 * mm)",
  "    for a, ad in F.JOINTS_TRANSVERSAUX:\n        J(*_anneau(a, 0.0, ad))\n        for d in (.47, -.47): R(*_anneau(a, d, ad), pas=19 * mm)"),
 ("        if min(abs(a - q) for q in F.JOINTS_TRANSVERSAUX) > 1.2 and a < -95: R(*_anneau(a))",
  "        if min(abs(a - q) for q in (*[j[0] for j in F.JOINTS_TRANSVERSAUX], *MASTIQUES)) > 1.2 and a < -95: R(*_anneau(a))"),
 ("d(feuillure(), \"PEAU_FEUILLURE\", \"Feuillure noire sous le joint entre le capot et le fuselage\", \"[E]\"","d(feuillure() + fond_purge(), \"PEAU_FEUILLURE\", \"Feuillure noire sous le joint entre le capot et le fuselage, et fond noir de la purge du ventre\", \"[E]\""),
])
lot("pieces_fus_equipements.py",[
 ("def iridium(nom, M, h=.72, R=1.77):\n    \"\"\"dessus plat et tres grand arrondi (.60 po) entame par les quatre chambrages : profil lu sur N90KJ, soit .655 po de corps au-dessus d'un joint de .07, hauteur confirmee par F-HAHF et N961PG.\"\"\"\n    return galette(nom, M, cercle(0, 0, R, 48), h, .60, VIS_IRI, .222, .20, rond=R, pas=7)",
  "def iridium(nom, M, h=.87, R=1.77):\n    \"\"\"dessus plat et tres grand arrondi (.60 po) entame par les quatre chambrages : profil lu sur N90KJ ; hauteur hors tout .91 po avec le dessus du toit bombe, soit 23 mm (fiche du fabricant : 20 a 23) [O].\"\"\"\n    return galette(nom, M, cercle(0, 0, R, 48), h, .60, VIS_IRI, .222, .35, rond=R, pas=7)"),
 ("    \"\"\"tube horizontal : nez en demi-boule, cylindre, cone long, bouchon arrondi au bout.\"\"\"\n    r, b = .260, .130; x0 = COM[\"x_tube\"]; q = np.radians(np.linspace(0, 90, 7)); P = [(x0 + r - r * math.cos(a), r * math.sin(a)) for a in q] + [(8.892, r),",
  "    \"\"\"tube horizontal : bout avant coupe droit, arete cassee (N961PG), cylindre de 14,22 mm [O], cone long, bouchon arrondi au bout.\"\"\"\n    r, b = .280, .130; x0 = COM[\"x_tube\"]; P = [(x0, 0), (x0, r - .042), (x0, r - .030), (x0 + .009, r - .009), (x0 + .030, r), (x0 + .045, r)] + [(8.892, r),"),
 ("fin=\"fuselage_ext\", fin_dos=\"fuselage_ext\", bord=(.8, 1.8))\n    P = np.array([H[0]","fin=BL, fin_dos=BL, bord=(.8, 1.8))\n    P = np.array([H[0]"),
 ("-.04, .04, .018, \"fuselage_ext\", bas=.018)","-.04, .04, .018, BL, bas=.018)"),
 (".03, lg - .03, fin=\"fuselage_ext\").T(M @ repere","  .03, lg - .03, fin=BL).T(M @ repere".strip()),
 ("    \"\"\"semelle collee sur la peau (lobe arriere) et lame de 2 mm perpendiculaire. Rend la semelle (objet) et la lame (Piece).\"\"\"",
  "    \"\"\"semelle collee sur la peau (lobe arriere) et lame de 2 mm perpendiculaire, blanches comme les antennes du ventre quelle que soit la livree (N330KT, F-HAHF, OE-EMH, N960DH) [M]. Rend la semelle (objet) et la lame (Piece).\"\"\""),
 ("maille=(1.4, 1.8), biseau=.010, bord=(.8, .8)); C = TR.contour_elt()","maille=(1.4, 1.8), biseau=.010, fin_chant=\"joint_noir\", bord=(.8, .8)); C = TR.contour_elt()      # chants noirs : la fente est un trait fin et sombre sur F-HAHF"),
 ("@ tra(a, b, .255) @ rot(\"Z\", 57 * i)","@ tra(a, b, .405) @ rot(\"Z\", 57 * i)"),
 ("\"Antenne VHF n° 1, sous le ventre : même lame, renversée\"","\"Antenne VHF n° 1, sous le ventre : lame inclinée vers l'arrière et pied à six vis\""),
 ("(1, -74.92, 3.57, \"PEAU_AV_G\"), (-1, -74.34, 3.68, \"PEAU_AV_D\")","(1, -74.15, 3.6, \"PEAU_AV_G\"), (-1, -74.15, 3.6, \"PEAU_AV_D\")"),
 ("(1, -361.0, 12.2, \"PEAU_AR_V\"), (-1, -361.0, 12.2, \"PEAU_AR_V\")","(1, -362.6, 12.2, \"PEAU_AR_V\"), (-1, -362.6, 12.2, \"PEAU_AR_V\")"),
 ("libelle=\"Repère jaune en forme d'étoile trapue, sur la peau\", ref=\"[M] N14NX, N90KJ, N330KT\"))\n",
  "libelle=\"Repère jaune en forme de flèche trapue, pointe en haut\", ref=\"[M] N330KT, N961PG, N14NX, N90KJ\"))\n    for co, a, y, l, h, s in ((1, -351.35, 12.70, 2.70, .66, \"PEAU_AR_G\"), (-1, -351.10, 14.45, 2.05, .50, \"PEAU_AR_D\")):      # numero de serie peint sous chaque plaque : N14NX (hauteur .66, largeur 2,7, .33 po sous la plaque) et F-HAHF a gauche, F-HAHF et N961PG a droite, plus petit [M]\n        P, N = sur_flanc([y], [a], co); L.append(dict(nom=\"numero_\" + (\"g\" if co > 0 else \"d\"), sur=s, o=f(P[0]), n=f(N[0]), x=(0, 0, -co), l=l + .10, h=h + .10, libelle=\"Numéro de série peint sous la plaque (chiffres d'essai)\", ref=\"[M] N14NX, F-HAHF et N961PG\"))\n"),
 ("plaque(\"EQ_PLAQUE_IMMAT\", -80, -352.3, 16.35, 4.1, 1.95, -1, fin=\"inox_poli\")","plaque(\"EQ_PLAQUE_IMMAT\", -80, -351.6, 16.1, 4.1, 1.95, -1, fin=\"inox_poli\")"),
])
