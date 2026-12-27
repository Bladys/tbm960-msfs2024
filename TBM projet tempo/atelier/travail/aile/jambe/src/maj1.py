# premiere passe de corrections sur pieces_aile_jambe.py : fut, contacteur, conduits, compas
import re, sys
F='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_jambe.py'
s=open(F,encoding='utf-8').read()
def coupe(debut,fin,neuf):
    global s
    i=s.index(debut); j=s.index(fin,i); s=s[:i]+neuf+s[j:]
coupe("FRONT = lambda d:","# ================================================================== 2. demi-fourche",'''FRONT = lambda d: 7.08 + .64 * (d - 6.0)          # chant avant du bras diagonal [M] moyenne des deux photos calees (pentes .61 C-GOWX et .67 Daher b)
FEN = adouci([(2.70, 7.05), (13.0, 13.53), (2.70, 13.53)], [.75, .74, 1.30], 15)       # fenetre triangulaire [M] memes photos
CONT = adouci([(.2, FRONT(.2)), (14.75, FRONT(14.75)), (15.36, 13.9), (15.36, 15.05), (.2, 15.05)], [0, .9, .6, .05, 0], 15)      # silhouette des deux bras, de cote : le chant avant se releve vers la tete
CRETE = [(.2, 4.50), (1.0, 4.56), (1.7, 4.78), (2.5, 5.14), (3.2, 5.55), (4.3, 6.32), (6.1, 7.51)]      # arete du flasque avant, cote fuselage : elle prolonge le ressaut du manchon [M] photo Daher b
D_TETE = (13.42, 15.40)                           # tete : faces planes, le long de l'axe des tourillons
OUV = 65.0                                        # l'ouverture du haut du fut regarde vers l'arriere et l'exterieur (degres depuis l'exterieur) [M] C-GOWX, N101NX
PATTE = repere((2.04, 0, -.65), (.5, 0, -.866), (.866, 0, .5))                          # patte du contacteur : x le long de la patte (vers l'exterieur et l'avant), y = -hauteur, z vers l'arriere [M] photo AVEX arriere


def champ_fut():
    manchon = tourne([(0, 0), (0, 2.12), (.12, 2.24), (1.50, 2.24), (1.74, 2.14), (4.20, 2.14), (4.50, 1.985), (8.2, 1.96), (8.2, 0)], AXH)
    haut = inter(cylindre(P(0, 5, 0), P(0, HF, 0), 2.30, .10), plan(P(0, 7.55, 0), (0, -1, .27)), r=.10)
    t = math.atan(.27); fut = union(union(manchon, haut, r=.16), fd.tore(repere((0, 7.70, 0), (0, math.cos(t), -math.sin(t)), UX) @ np.eye(4), 2.29, .155), r=.10); fut = union(fut, fd.tore(repere((0, 10.55, 0), UY, UX), 2.27, .13), r=.10)
    o = P(math.cos(math.radians(OUV)), 0, -math.sin(math.radians(OUV))); fut = moins(fut, inter(plan(o * 1.05, -o), plan(P(0, 10.95, 0), (0, -1, 0)), plan(P(0, 17.80, 0), UY), r=.20), r=.06)
    # les deux bras. Bras diagonal : flasque avant large de 1,7, ame epaisse decalee vers l'exterieur, a nu cote fuselage ; bras superieur : U ouvert vers l'exterieur
    bras = moins(prisme(CONT, PDH, -.85, .85, .08), prisme(FEN, PDH, -3, 3, .02), r=.11)
    nu = prisme(adouci(CRETE + [(11.3, FRONT(11.3) + .39), (12.75, 12.1), (12.6, 13.0), (12.0, 13.42), (.2, 13.42)], [0, .3, .5, .8, .8, .8, 0, .5, .6, .4, .5, 0], 20), PDH, -3, 3, .02); bras = moins(bras, inter(nu, plan(P(0, 0, 0), UX), r=.16), r=.05)
    creuse = prisme([(.2, FRONT(.2) + .64), (10.0, FRONT(10.0) + .64), (13.55, FRONT(13.55) + .52), (13.72, 12.9), (13.62, 13.70), (.2, 13.70)], PDH, -3, 3, .02); bras = moins(bras, inter(creuse, plan(P(.70, 0, 0), (-1, 0, 0)), r=.10), r=.04)
    gorge = prisme(adouci([(1.2, 13.80), (13.35, 13.80), (13.80, 12.88), (14.25, 12.62), (14.92, 13.0), (15.0, 13.6), (15.0, 14.62), (1.2, 14.62)], [.1, .25, .35, .45, .45, .3, .3, .1], 15), PDH, -3, 3, .02); bras = moins(bras, inter(gorge, plan(P(-.40, 0, 0), (-1, 0, 0)), r=.18), r=.06)
    f = union(fut, biais(bras), r=.22)
    # ame sous le bras, grand conge vers le manchon et le flasque ; levre basse, bossage avant en trompette
    ame = prisme([(1.0, 2.50), (3.4, 2.62), (4.5, 3.20), (5.02, 3.7), (5.02, 6.0), (5.8, 7.0), (1.0, 4.3)], PDH, -.21, .21, .15); f = union(f, biais(ame), r=.68)
    bosse = union(boudin([P(0, 2.40, 1.0), P(0, 2.40, 2.4), P(0, 2.48, 3.15)], [.38, .36, .27], ((1, 0, 0), 1.35)), cylindre(P(0, 3.74, 4.25), P(0, 3.74, 5.55), .28, .17, .55), r=.05); f = union(f, biais(bosse), r=.26)
    f = moins(f, cylindre(P(-1.2, 3.30, 2.78), P(-.10, 3.30, 2.78), .26, .02), r=.03)
    tete = cylindre(paxe(D_TETE[0]), paxe(D_TETE[1]), 1.20, .10); f = union(f, tete, r=.32)
    f = union(f, pave(repere((mil(1.9) * .5, 17.72, 1.95), UY, UX), 1.70, 3.56, 1.40, .14), r=.28)                                # tete du fut : plage avant de la valve
    # corne arriere et son tourillon conique
    corne = union(cylindre(paxe(-.9), paxe(-3.46), 1.12, .08, .80), prisme([(-1.0, 12.1), (-1.85, 12.5), (-2.45, 13.6), (-3.2, 14.6), (-3.2, 15.9), (-2.5, 16.3), (-1.9, 17.2), (-1.0, 17.5)], PDH, .55, 1.10, .12), r=.35); f = union(f, corne, r=.22)
    # bossage de l'oeil de tige du verin
    f = union(f, cylindre(P(VT[0], VT[1], .46), P(VT[0], VT[1], VT[2] + .535), 1.42, .15), r=.32)
    # patte du compas, patte du contacteur
    f = union(f, union(cylindre(P(-1.2, H0[1], H0[2]), P(1.2, H0[1], H0[2]), .60, .05), pave(repere((0, H0[1], 2.45), UX, UZ), 2.0, 1.12, 2.16, .16), r=.12), r=.24)
    f = union(f, pave(PATTE @ tra(.25, -3.33, -.285), 1.80, 1.84, .35, .09), r=.14)
    # alesages
    f = moins(f, cylindre(P(0, -1, 0), P(0, 9.6, 0), RC + .02, .01), cylindre(P(0, 8.9, 0), P(0, 18.14, 0), 1.95, .12), cylindre(P(0, -1, 0), P(0, .34, 0), 1.72, .01), r=.03)
    f = moins(f, cylindre(paxe(D_TETE[0] - 1), paxe(D_TETE[0] + .26), .80, .02), r=.03); f = moins(f, cylindre(P(-2, H0[1], H0[2]), P(2, H0[1], H0[2]), .40, .01), r=.03)
    f = moins(f, cylindre(P(VT[0], VT[1], 1), P(VT[0], VT[1], VT[2]), D["verin"] / 2 + .01, .01), r=.03)
    interieur = inter(cylindre(P(0, .30, 0), P(0, 18.3, 0), 1.985, .02), plan(P(0, 9.05, 0), (0, -1, 0)))
    return f, [(interieur, "acier_sombre")]


''')
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
