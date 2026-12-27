F='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_jambe.py'
s=open(F,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
# cale bleue plus etroite, conduit droit plus bas, colliers
r('bloc(rect(.72, .74, .07), -.27, .24, .03, "bord_lavande").T(repere(P(.84, 2.36, 3.62), UZ, UX))','bloc(rect(.50, .74, .07), -.27, .24, .03, "bord_lavande").T(repere(P(.96, 2.36, 3.62), UZ, UX))')
r("(.57, 8.75, 3.17), (.70, 8.12, 3.30), (1.16, 7.72, 3.48), (1.48, 7.1, 3.44), (1.56, 6.2, 3.26)","(.56, 8.85, 3.16), (.62, 8.24, 3.21), (.82, 7.93, 3.38), (1.18, 7.69, 3.50), (1.47, 7.2, 3.46), (1.55, 6.4, 3.29)")
r('((8.02, "plastique_blanc", .315, .22)','((8.16, "plastique_blanc", .315, .20)')
r("e(3.60, 10.95, 3.26), e(3.80, 9.9, 3.11), e(3.98, 8.4, 3.10)","e(3.68, 10.95, 3.30), e(3.88, 9.9, 3.13), e(4.02, 8.4, 3.12)")
# bloc du bas
r("q = bloc_dore(B0, 1.86, 3.06, .37, .30)","q = bloc_dore(B0 + P(0, .02, 0), 1.86, 3.06, .34, .30)"); r("repere(B0 + P(2.36, .37, 0), UY, UX))","repere(B0 + P(2.36, .36, 0), UY, UX))")
r("M = repere(P(-.30, 10.44, 2.66), norme(P(0, -.34, .94)), UX); C","M = repere(P(-.24, 10.44, 2.66), norme(P(0, -.34, .94)), UX); C")
# poches des compas : bords plus fondus
r("f = moins(f, inter(poche, plan(P(0, 0, .09), (0, 0, -1)), r=.18), inter(poche, plan(P(0, 0, -.12), UZ), r=.18), r=.07)","f = moins(f, inter(poche, plan(P(0, 0, .08), (0, 0, -1)), r=.26), inter(poche, plan(P(0, 0, -.12), UZ), r=.26), r=.16)")
# collier du sommet : deux joints noirs et un milieu d'acier
r('''q = q + revolution([(-.155, .37), (-.155, .61), (-.12, .645), (-.05, .645), (-.035, .61), (.035, .61), (.05, .645), (.12, .645), (.155, .61), (.155, .37)], 32, "acier_sombre", ferme=True, seuil=25).T(M)''','''q = q + revolution([(-.155, .37), (-.155, .61), (-.13, .645), (-.06, .645), (-.045, .60), (.045, .60), (.06, .645), (.13, .645), (.155, .61), (.155, .37)], 32, None, fins=["noir_satin"] * 4 + ["acier_usine"] + ["noir_satin"] * 5, ferme=True, seuil=25).T(M)''')
r("f = [(1.80, .95, -.34), (1.36, 1.95, -.44), (1.06, 2.85, -.52), (.84, 3.7, -.52), (.78, 4.4, -.46), (.86, 4.86, -.44)]","f = FIL_MASSE"); r("def bagues_pied(M, cx,","FIL_MASSE = [(1.80, .95, -.34), (1.42, 2.02, -.40), (1.08, 2.72, -.46), (.66, 3.26, -.48), (.38, 3.72, -.48), (.42, 4.35, -.46), (.80, 4.88, -.45)]      # [P] photo Daher b\n\n\ndef bagues_pied(M, cx,")
# triangles
r('return rh([(-.035, RC + .012), (-.035, 1.64), (-.015, 1.69), (.10, 1.69), (.10, RC + .012)], 44, "joint_noir", ferme=True) + rh([(.09, RC + .05), (.09, 1.70), (.36, 1.70), (.36, RC + .05)], 44, "acier_usine", ferme=True)','return rh([(-.035, RC + .012), (-.035, 1.64), (-.015, 1.69), (.10, 1.69), (.10, RC + .012)], 44, "joint_noir", ferme=True)')
r('(.105, .125), (.125, .10), (.125, 0)], 8, "bronze").T(xv(1.35','(.105, .125), (.125, .10), (.125, 0)], 7, "bronze").T(xv(1.35')
r('.27, .27, .30]) - .04 * (np.arange(k + 1) % 2), 8, "tuyau_annele", lg=9.0)','.27, .27, .30]) - .04 * (np.arange(k + 1) % 2), 7, "tuyau_annele", lg=9.0)')
r('for y, z in ((-.18, 2.42), (-.86, 2.42), (-.18, 1.54), (-.86, 1.54)): q = q + chc(.15, "visserie", 10).T(xv(2.14, y, z, UX))','for y, z in ((-.18, 2.42), (-.86, 2.42), (-.18, 1.54), (-.86, 1.54)): q = q + six_pans(.27, .13, fin="visserie").T(xv(2.14, y, z, UX))')
r("for k in range(3) for x, y in ((-1.86 - .10 * k, r - .01), (-1.91 - .10 * k, r - .055))]","for k in range(2) for x, y in ((-1.88 - .14 * k, r - .01), (-1.95 - .14 * k, r - .055))]")
r("(.45, 0), (.45, .27), (.86, .25), (.88, .23), (.89, .235), (.905, .255), (1.02, .255), (1.05, .225), (1.05, 0)], 20, b, seuil=25)","(.45, 0), (.45, .27), (.86, .25), (.88, .225), (.905, .255), (1.02, .255), (1.05, .225), (1.05, 0)], 20, b, seuil=25)")
r('"JAMBE_FUT", 7400','"JAMBE_FUT", 6800'); r('"JAMBE_FOURCHE", 3000, M=ME','"JAMBE_FOURCHE", 2750, M=ME'); r('"JAMBE_COMPAS_HAUT", 3300','"JAMBE_COMPAS_HAUT", 3150'); r('"JAMBE_COMPAS_BAS", 2100','"JAMBE_COMPAS_BAS", 2000')
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
