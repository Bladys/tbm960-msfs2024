# -*- coding: utf-8 -*-
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr2/portes/src/fuselage/"
def rem(f, L):
    s = open(f, "rb").read().decode("utf-8"); crlf = "\r\n" in s
    for a, b in L:
        if crlf: a, b = a.replace("\n", "\r\n"), b.replace("\n", "\r\n")
        assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    open(f, "wb").write(s.encode("utf-8")); print("ok", f.split("/")[-1], len(L), "crlf" if crlf else "lf")
rem(D + "pieces_fus_porte_pilote.py", [
 # dedans#1 : dos de la joue
 ("(1.15, xi - .15), (1.15, xi - .01), (.10, xi - .01), (.10, None)):", "(1.15, xi - .15), (1.15, xi + .45), (.10, xi + .45), (.10, None)):          # dos a .6 in de la face vue : les facettes de ces deux nappes gauches ne se croisent plus"),
 ("+ (.02 if x < xi - .1 else .16) ", "+ (.02 if x < xi - .1 else .62) "),
 # sens des coques ouvertes
 ("    L.append(dict(p=p + T.seme(riv, M), nom=\"PP_CADRE\",", "    L.append(dict(p=garde_sens(p + T.seme(riv, M)), nom=\"PP_CADRE\","),
 ("    L.append(dict(p=(b + s.T(tra(CX_POI + STADE[0] / 2 - .94, 0, -.004) @ rot(\"Z\", 90))).T(M), nom=\"PP_POIGNEE_BOITE\",", "    L.append(dict(p=garde_sens((b + s.T(tra(CX_POI + STADE[0] / 2 - .94, 0, -.004) @ rot(\"Z\", 90))).T(M)), nom=\"PP_POIGNEE_BOITE\","),
 ("    L.append(dict(p=p.T(M_PH), nom=\"PP_PHARE\",", "    L.append(dict(p=garde_sens(p.T(M_PH)), nom=\"PP_PHARE\","),
 ("    L.append(dict(p=fe, nom=\"PP_FERRURES_PORTE\",", "    L.append(dict(p=garde_sens(fe), nom=\"PP_FERRURES_PORTE\","),
 ("    return dict(p=m, nom=\"PP_COUTURES\",", "    return dict(p=garde_sens(m), nom=\"PP_COUTURES\","),
 # ouvrants#4 : fond du phare devant la garniture
 ("gobelet(ct(-.03), -.68, -.08, \"anodise_gris\")", "gobelet(ct(-.03), -.56, -.08, \"anodise_gris\")"),
 ("c = np.array([g(-.66, r * .92),", "c = np.array([g(-.55, r * .92),"),
 ("p = p + revolution([(-.68, .085), (-.36, .078)", "p = p + revolution([(-.55, .085), (-.36, .078)"),
])
rem(D + "pieces_fus_porte_cabine.py", [("\"PC_BOSSE\", 2380, fin=\"garniture_noire\", pas=.13, vif=.010)", "\"PC_BOSSE\", 3900, fin=\"garniture_noire\", pas=.085, vif=.010)")])
rem(D + "pieces_fus_coffre.py", [("[tuple(t) for t in tr], [[tuple(P[i]) for i in t] for t in tr], \"plenum_beige\"); L.append(d_(p.T(INCL), \"SOUTE_TABLETTE\",", "[tuple(t[::-1]) for t in tr], [[tuple(P[i]) for i in t[::-1]] for t in tr], \"plenum_beige\"); L.append(d_(garde_sens(p.T(INCL)), \"SOUTE_TABLETTE\",")])
rem(D + "finitions.py", [("\"cuir_noir\": ((.0200, .0192, .0188), .44, 0, .10, .08,", "\"cuir_noir\": ((.0200, .0192, .0188), .52, 0, .10, .03,")])
rem(D + "patine_fus.py", [
 ("voile(F, F.est(\"cuir_noir\"), .015, 1.6, 147)", "voile(F, F.est(\"cuir_noir\"), .005, 3.0, 147)"),
 ("    m = F.est(\"alu_brut\", \"alu_brosse\", \"alu_poli_ext\", \"inox\"); voile(F, m, .06, 1.4, 92); creux(F, m, .42 * k, (.070, .062, .052), .60, 93, .5); rayures(F, m, 90,", "    m = F.est(\"alu_brut\", \"alu_brosse\", \"inox\"); voile(F, m, .06, 1.4, 92); creux(F, m, .42 * k, (.070, .062, .052), .60, 93, .5); po = F.est(\"alu_poli_ext\"); voile(F, po, .02, 3.0, 92); creux(F, po, .20 * k, (.070, .068, .066), .40, 93, .5); rayures(F, m | po, 90,")])
