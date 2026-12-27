W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_pilote/"
f=W+"src/pieces_fus_porte_pilote.py"; s=open(f,encoding="utf8",newline="").read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
r('S_RECEPT, DEMI_REC = (78.0, 90.80), 1.30','S_RECEPT, DEMI_REC = (78.14, 90.65), 1.30')
r('for s0, s1 in ((47.5, 57.2), (80.2, 89.5), (93.6, 118.6)):\n        z = np.arange(s0, s1, .97); q =','for s0, s1 in ((47.5, 57.2), (80.2, 89.5), (93.6, 118.6)):\n        z = np.arange(s0, s1, .97); z = z[np.abs(z - S_CORDON) > .95]; q =')          # pas de rivet sous l'equerre du cordon
r('[(-.46, .05, .02), (.46, .05, .02)], .065, "cadmium_jaune", 8)','[(-.46, .05, .02), (.46, .05, .02)], .065, "cadmium_jaune", 10)')
r('nom="PP_GACHES", os_=FU, atlas="D", densite=1.2, eclate=(4, 2, 0)','nom="PP_GACHES", os_=FU, atlas="D", densite=1.2, ouvert=1, eclate=(4, 2, 0)')          # tetes de vis sans dessous
r('T.vis_fraisee(.38, "visserie", n=12, h=.075, prof=.05)','T.vis_fraisee(.38, "visserie", n=10, h=.075, prof=.05)')
# phare
r('def optique(r, n=16):','def optique(r, n=14):')
a=s.index('    return coque(np.array([g(-.66, r * .30)'); z=s.index('\n',a)
s=s[:a]+'''    c = np.array([g(-.66, r * .92), g(-.19, r), g(-.155, r - .012), g(-.25, r * .80, 1), g(-.325, r * .58, 1), g(-.31, r * .50), g(-.25, r * .455), g(-.25, r * .375), g(-.45, r * .33)])
    p = coque(c, "phare_optique"); z = np.array([p.v[list(q)][:, 2].mean() for q in p.f]); d = np.array([np.hypot(*p.v[list(q)][:, :2].mean(0)) for q in p.f]); p.m = ["verre_feu" if .47 * r < b < .94 * r and -.33 < a < -.17 else k for a, b, k in zip(z, d, p.m)]; return p          # facettes en matiere claire, bords et puits brillants'''+s[z:]
r('gobelet(ct(-.03), -.68, -.08, "gris_boitier")          # bride sous la peau, parois, platine gris sombre','gobelet(ct(-.03), -.68, -.08, "phare_platine")          # bride sous la peau, parois, platine gris sombre')
r('p = p + revolution([(-.68, 0), (-.68, .085), (-.36, .078), (-.345, .066), (-.36, .046), (-.52, .042), (-.52, 0)], 10, "phare_optique", seuil=40)','p = p + revolution([(-.68, .085), (-.36, .078), (-.345, .066), (-.36, .046), (-.52, .042), (-.52, 0)], 8, "phare_optique", seuil=40)')
r('v = T.vis_fraisee(.25, "vis_peinte", n=12, h=.002)','v = T.vis_fraisee(.25, "vis_peinte", n=10, h=.002)')
# boitier du pene arriere
r('''    for n, (l, h, z) in (("PP_PENE_AR", (1.75, .92, .28)), ("PP_PENE_BAS", (1.35, .90, .24))):    # fentes des penes arriere et bas : boitier noir en saillie sur l'habillage, ou entre le bout du pene
        v = MV.PENES[n]; t = (rep_pene(n) @ [.06, v["y"], v["bout"][1], 1])[:3]; M = sur_cadre(abs_ex(t), float(REL(t[None])[2][0])); fe = fe + X.bloc(X.rect(l, h, .15, pas=30), -.05, z, .03, "plastique_noir", trous=[X.rect(l - .32, h - .30, .08, pas=45)]).T(M) + X.bloc(X.rect(l - .24, h - .22, .08, pas=45), -.05, .012, 0, "noir_mat").T(M)''',
'''    for n, (l, h, z, x, y) in (("PP_PENE_AR", (1.24, .66, .27, -.04, -.09)), ("PP_PENE_BAS", (1.35, .90, .24, 0, 0))):    # fentes des penes arriere et bas : boitier noir en saillie sur l'habillage, ou entre le bout du pene ; x, y : decalage pour rester sur le plat de l'habillage
        v = MV.PENES[n]; t = (rep_pene(n) @ [.06, v["y"], v["bout"][1], 1])[:3]; M = sur_cadre(abs_ex(t), float(REL(t[None])[2][0])) @ tra(x, y, 0); fe = fe + X.bloc(X.rect(l, h, .15, pas=30), -.10, z, .03, "plastique_noir", trous=[X.rect(l - .32, h - .28, .08, pas=45)]).T(M) + X.bloc(X.rect(l - .24, h - .20, .08, pas=45), -.05, .012, 0, "noir_mat").T(M)''')
# triangles
r('maille=(1.4, 3.1), biseau=.02,','maille=(1.5, 4.4), biseau=.02,')
r('max(2, math.ceil((ec[1] - ec[2]) / .12) + 1)','max(2, math.ceil((ec[1] - ec[2]) / .15) + 1)')
r('b], .11, 8, "gaine_verte", pas=.28)','b], .11, 8, "gaine_verte", pas=.36)')
r('tri=(4470, 4560, 1580)','tri=(4120, 4200, 1580)')
open(f,"w",encoding="utf8",newline="").write(s); compile(s,f,"exec"); print("ok")
