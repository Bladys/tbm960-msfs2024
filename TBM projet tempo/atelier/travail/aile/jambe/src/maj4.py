# troisieme passe : ecarts vus sur b, e, C-GOWX et la face ; triangles
F='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_jambe.py'
s=open(F,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
def coupe(debut,fin,neuf):
    global s
    assert s.count(debut)==1,(s.count(debut),debut); i=s.index(debut); j=s.index(fin,i); s=s[:i]+neuf+s[j:]
r("UX, UY, UZ = (1.0, 0, 0), (0, 1.0, 0), (0, 0, 1.0); O = (0.0, 0, 0)\n",'''UX, UY, UZ = (1.0, 0, 0), (0, 1.0, 0), (0, 0, 1.0); O = (0.0, 0, 0)
_rev = revolution


def revolution(profil, n=24, fin="acier", **k):
    """nombre de facettes limite selon le plus grand rayon : 12 a .12 in, 18 a .5 in, 29 a 2 in"""
    return _rev(profil, min(n, int(6.5 + 16 * math.sqrt(max(abs(q[1]) for q in profil)))), fin, **k)


''')
# fut : bossage avant un peu plus bas, patte du contacteur plus haute
r("cylindre(P(0, 3.74, 4.25), P(0, 3.74, 5.55), .28, .17, .55)","cylindre(P(0, 3.62, 4.25), P(0, 3.62, 5.55), .28, .17, .55)")
r("pave(PATTE @ tra(.25, -3.33, -.285), 1.80, 1.84, .35, .09)","pave(PATTE @ tra(.25, -3.50, -.285), 1.80, 1.78, .35, .09)")
r('"JAMBE_FUT", 9600','"JAMBE_FUT", 7900'); r('"JAMBE_FOURCHE", 5400, M=ME','"JAMBE_FOURCHE", 3300, M=ME'); r('(-3.4, -1.7, -.8), (2.3, 5.95, 1.8), "JAMBE_COMPAS_HAUT", 3900','(-3.5, -.95, -2.8), (2.3, 5.95, 1.5), "JAMBE_COMPAS_HAUT", 3300'); r('"JAMBE_COMPAS_BAS", 2700','"JAMBE_COMPAS_BAS", 2000')
# collier du bas : petit bossage
r("AZ_VALVE, AZ_BOUCHON, AZ_PLAQUE, AZ_BOSSE = 252, 252, 275, 208","AZ_VALVE, AZ_BOUCHON, AZ_PLAQUE, AZ_BOSSE = 262, 262, 287, 208")
r("r=.15)      # plage de la valve","r=.15)      # plage de la valve\n    n = P(math.cos(math.radians(AZ_BOSSE)), 0, math.sin(math.radians(AZ_BOSSE))); f = union(f, cylindre(P(0, 11.50, 0) + n * 1.6, P(0, 11.50, 0) + n * 2.34, .30, .08), r=.12)")
# levier
r("UC, ZC, H_DOIGT = 3.05, 1.00, 1.80","UC, ZC, H_DOIGT = 3.05, 1.00, 2.05")
r("LEVIER = [(-1.80, .50, -.10), (-1.98, .42, -.80), (-2.38, .10, -1.58), _sw(","LEVIER = [(-2.08, .26, -.40), (-2.10, .32, -.95), (-2.42, .10, -1.62), _sw(")
r("f = union(f, boudin(L_, .25 - .10 * k, ((0, 1, 0), 1.25)), r=.12)","f = union(f, cylindre(P(-2.19, 0, 0), P(-2.01, 0, 0), .73, .04), r=.05); f = moins(f, cylindre(P(-3, 0, 0), P(-2, 0, 0), .475, .01), r=.02); f = union(f, boudin(L_, .22 - .08 * k, ((0, 1, 0), 1.3)), r=.14)")
r("f = union(f, capsule(P(-1.42, 2.22, .08), P(-1.83, 2.42, .52), .20, .16), r=.10)","f = union(f, capsule(P(-1.20, 2.62, .06), P(-1.70, 2.80, .52), .21, .18), r=.12)")
# contacteur
r("rect(1.24, 1.92, .16, .60, -3.33)","rect(1.24, 1.84, .16, .60, -3.50, 30)"); r("VIS_PATTE = [(.476, 3.81), (.909, 3.64), (.348, 2.83)]","VIS_PATTE = [(.476, 3.97), (.909, 3.80), (.348, 3.00)]")
r("[(.10, 2.50), (1.22, 2.50), (1.22, 3.25), (1.08, 4.20), (.10, 4.20)]","[(.10, 2.74), (1.22, 2.74), (1.22, 3.45), (1.08, 4.36), (.10, 4.36)]"); r(", 24), 2.50, 2.64, .03, \"train_blanc\", bas=.02).T(CT)",", 30), 2.74, 2.88, .03, \"train_blanc\", bas=.02).T(CT)")
r("[(-.10, 2.62), (-.10, 3.95), (-.86, 2.62)][::-1]","[(-.10, 2.86), (-.10, 4.12), (-.86, 2.86)][::-1]")
coupe("    M = repere((UC, 0, ZC), UY, UX); q = six_pans(.80","C1 = [",'''    M = repere((UC, .24, ZC), UY, UX); q = six_pans(.80, .17, fin="inox", z0=2.64).T(M) + revolution([(2.78, 0), (2.78, .33), (3.30, .33), (3.34, .30), (3.38, .30), (3.41, .36), (3.78, .36), (3.84, .29), (4.02, .285), (4.14, .20), (4.14, 0)], 18, "inox").T(M)
    return q + six_pans(.74, .16, fin="inox", z0=2.33).T(M) + revolution([(H_DOIGT - .23, 0), (H_DOIGT - .23, .05), (1.90, .085), (1.99, .09), (2.05, .17), (2.11, .15), (2.16, .23), (2.22, .20), (2.27, .27), (2.35, .26), (2.35, 0)], 12, "caoutchouc_noir").T(M)


''')
r("(.46, 9.3, 3.15), (.56, 8.72, 3.22), (.92, 8.16, 3.38), (1.33, 7.55, 3.42), (1.50, 6.6, 3.28)","(.46, 9.4, 3.13), (.48, 8.75, 3.20), (.72, 8.22, 3.36), (1.20, 7.86, 3.50), (1.47, 7.1, 3.42), (1.55, 6.2, 3.24)")
r("C2 = [(1.40, 7.72, 3.40), (1.66, 7.40, 3.10)","C2 = [(1.40, 7.38, 3.46), (1.70, 7.32, 3.10)"); r("(3.06, 5.0, 1.0), (UC, 4.08, ZC)]","(3.06, 5.1, 1.0), (UC, 4.32, ZC)]")
# conduit annele : pas plus fin, deux rangs par anneau ; lisse dans le puits
r('    q = annelee(C1, .245, .34, .045, 8, "tuyau_annele", .45); A, t =','''    Q = souple(C1, .3); i = int(np.argmin(np.abs(Q[:, 1] - 13.4))); B = Q[i:]; L_ = longueur(B); k = int(L_[-1] / .13); d = np.linspace(0, L_[-1], k + 1); R = np.stack([np.interp(d, L_, B[:, j]) for j in range(3)], 1)
    q = balaye(allege(Q[:i + 1], 9), .235, 8, "tuyau_annele") + balaye(R, .262 - .042 * (np.arange(k + 1) % 2), 7, "tuyau_annele", lg=9.0); A, t =''')
# placard : un peu plus bas
r('BASE + P(0, .98, 0) + _np * 2.22, _np, np.cross(UY, _np), 2.05, .80','BASE + P(0, .80, 0) + _np * 2.24, _np, np.cross(UY, _np), 2.05, .80')
# bague noire du pied exterieur et vis du levier
r('def vis_toile(M):','''def vis_levier():
    """joint noir du disque du levier et sa vis de fixation [P] photo Daher e"""
    return revolution([(2.188, .59), (2.188, .735), (2.212, .735), (2.212, .59)], 24, "noir_satin", ferme=True).T(MCH @ repere(O, (-1, 0, 0), UY)) + revolution([(0, 0), (0, .16), (.42, .16), (.46, .12), (.46, 0)], 10, "anodise_noir").T(MCH @ repere((-2.10, .34, -.64), (0, -.35, .94), UX))


def vis_toile(M):''')
r("return bagues_pied(MCH) + vis_toile(MCH) +","return bagues_pied(MCH) + vis_toile(MCH) + vis_levier() +")
open(F,'w',encoding='utf-8',newline='\n').write(s)
F='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/mouv_aile_jambe.py'
s=open(F,encoding='utf-8').read()
r("ANNEAU, T_ANNEAU = np.array([2.25, 2.51, .89]), np.array([.12, .86, .50])  ","ANNEAU, T_ANNEAU = np.array([2.15, 2.85, .76]), np.array([.412, .911, -.023])")
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
