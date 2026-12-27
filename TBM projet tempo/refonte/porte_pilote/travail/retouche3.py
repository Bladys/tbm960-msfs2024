S="H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/"
def edite(n,L):
    t=open(S+n,encoding="utf-8").read()
    for a,b in L: assert t.count(a)==1,(n,t.count(a),a[:80]); t=t.replace(a,b)
    open(S+n,"w",encoding="utf-8",newline="\n").write(t)
edite("mouv_fus_porte_pilote.py",[
("\n\ndef axe_pene(v):",'''
# penes du pan oblique, 25/12 : gaches raccourcies pour ne plus croiser la levre moulee de la garniture ; les doigts sortent plus pres de la peau (9 mm en haut, 17 mm en bas) et entrent dans leurs gaches comme avant
PENES["PP_PENE_HAUT"].update(p=(19.8875, 24.3186, -129.8073), bout=(0.0, .435), angle=30.0)
PENES["PP_PENE_AV"].update(p=(22.2087, 17.6390, -119.8522), bout=(.10, .630), angle=38.0)


def axe_pene(v):'''),
("\nGROUPES.update({n: dict(",'''
# reperes de verrouillage : les quatre disques glissent ensemble derriere leurs fenetres, du vert au rouge raye de blanc, des que le levier interieur commence a tourner [E]
REPERES_GLISSE = (.019, -.019, -.600); GROUPES["PP_REPERES"] = dict(anim="pilote", parent="PORTE_PILOTE", origine=(20.0, 20.0, -134.0))
GROUPES.update({n: dict('''),
('''    R["PP_CORDON"] = pose_cordon''','''    R["PP_REPERES"] = P @ glisse(np.array(REPERES_GLISSE) * F.doux(part(k, .40, .50)))
    R["PP_CORDON"] = pose_cordon''')])
import re
n="dessins_fus_porte_pilote.py"; t=open(S+n,encoding="utf-8").read()
def r(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:80]); t=t.replace(a,b)
r('c=(-127.82, 6.99)','c=(-128.32, 6.49)'); r('ARC_PULL = dict','# PULL & TURN est descendu et recule de 13 mm (25/12) : a sa place relevee, le bord de la garniture claire en cachait la moitie depuis le siege\nARC_PULL = dict')
r('t=(-7.5, 172.5), haut=82.5','t=(-7.5, 162.0), haut=82.5'); r('a_blanc=(165.3, 113.0), a_rouge=(103.2, 1.4), lettre=.30','a_blanc=(156.5, 114.0), a_rouge=(103.2, 1.4), lettre=.285')
r('pt(1.03, 106.65 - 30.55 * k / 30) for k in range(31)], rouge)          # base du triangle rouge, dont le reste est sur la cuvette du bouton ; ses bouts prolongent les flancs du triangle','pt(1.09, 108.9 - 35.4 * k / 30) for k in range(31)], rouge); t.poly([pt(1.10, 103.0), pt(.925, 91.2), pt(1.10, 79.4)], rouge)          # pointe rouge a plat sur la garniture, entre l\'arc et la cuvette du bouton')
r('boite=(-1.675, 1.675, -.015, 1.675)','boite=(-1.675, 1.675, -.235, 1.675)')
i=t.index("    # ---- placard 1 :"); j=t.index("    for n, y0 in ((\"pp_limites_h\", 0.0)")
t=t[:i]+'''    # ---- placard 1 : limites d'emploi (valeurs du manuel, section 2 ; textes abreges), lettres claires et grasses sur plaque gris tres fonce : moins de lignes, plus grandes, pour rester lisibles depuis le siege
    l, h = TAILLES["pp_limites_h"][0], PLI[0] + PLI[1] - 2 * PLI[2] - .01; t = Toile(l, h); encre = (226, 226, 220, 255); g, gb = police("arialbd.ttf", .098), police("arialbd.ttf", .118); L_ = lambda P, e: t.d.line([t.p(*v) for v in P], fill=encre, width=round(e * q), joint="curve")

    def cadre(x0, y0, x1, y1, r, e): X0, Y0 = t.p(x0, y1); X1, Y1 = t.p(x1, y0); t.d.rounded_rectangle([X0, Y0, X1, Y1], radius=r * q, outline=encre, width=round(e * q))
    def ecrit(x, y, s, f=g, cale="l"): t.d.text(t.p(x, y), s, font=f, fill=encre, anchor=cale + "m")

    X_, Y_ = l / 2 - .05, h / 2 - .05; cadre(-X_, -Y_, X_, Y_, .16, .018); ecrit(0, Y_ - .135, "NORMAL CATEGORY  -  DAY AND NIGHT  -  VFR AND IFR  -  ICING CONDITIONS ALLOWED", gb, "m"); L_([(-X_ + .12, Y_ - .245), (X_ - .12, Y_ - .245)], .015)
    y, d, xm = Y_ - .355, .1655, PLI[0] - PLI[2]; ym = h / 2 - xm          # ym : le pli de la plaque ; aucune ligne ne tombe dessus
    for x0, x1, T_ in ((-X_ + .16, -1.62, (("ACROBATICS AND SPINS", "PROHIBITED"), ("MAX TAKEOFF WEIGHT", "7615 lb"), ("MAX LANDING WEIGHT", "7110 lb"), ("LOAD FACTOR, FLAPS UP", "-1.5 / +3.8 g"), ("LOAD FACTOR, FLAPS DN", "0 / +2.0 g"))), (-1.42, 1.36, (("VMO", "266 KIAS"), ("VA", "158 KIAS"), ("VFE TAKEOFF", "178 KIAS"), ("VFE LANDING", "122 KIAS"), ("VLE", "178 KIAS"))), (1.56, X_ - .16, (("VLO UP", "150 KIAS"), ("VLO DOWN", "178 KIAS"), ("CG AT 7615 lb", "34.4 %"), ("CG FORWARD", "23.8 %"), ("CG AFT", "35.3 %")))):
        k = 0
        for s, v in T_:
            z = y - k * d
            if abs(z - ym) < .075: k += (z - ym + .080) / d; z = y - k * d
            ecrit(x0, z, s); ecrit(x1, z, v, cale="r"); k += 1
    for x in (-1.52, 1.46): L_([(x, Y_ - .29), (x, -Y_ + .06)], .015)
'''+t[j:]
open(S+n,"w",encoding="utf-8",newline="\n").write(t)
