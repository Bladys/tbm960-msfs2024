# -*- coding: utf-8 -*-
import sys
S_="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/src/"
A=S_+"pieces_fus_cabine.py"
t=open(A,encoding="utf-8",newline="").read(); n0=len(t)
def r(a,b,k=1):
    global t
    c=t.count(a)
    if c!=k: print("ECHEC",c,repr(a[:110])); sys.exit(1)
    t=t.replace(a,b)
# --- cabine 10 : tablettes et plafond
r("YT = 9.35                                          # dessus des tablettes au droit de l'issue de secours, lu par `vitrage` ; trois photos : 9,3 a a = -196, 8,8 a -214, 8,35 a -236 (contrat : 11,6)",
  "YT = 10.2                                          # dessus des tablettes au droit de l'issue de secours, lu par `vitrage` ; releve de ,85 : arete mesuree ,95 plus haut sur F-HAHF et ,67 sur N960DH, memes cameras [M] (contrat : 11,6)")
r("[(-262, 7.8), (-236, 8.35), (-225, 8.6), (-214, 8.8), (-196, 9.28), (-193.1, YT), (-150, YT)]","[(-262, 8.65), (-236, 9.2), (-225, 9.45), (-214, 9.65), (-196, 10.1), (-193.1, YT), (-150, YT)]")
r("[(-262.5, 28.76), (-240, 29.57), (-215, 30.29), (-190, 30.80), (-170, 31.35), (-158, 31.78), (-146, 32.12)])          # axe du panneau de cabine [M] : bords et couronnes de p17 jusqu'a a = -187, puis parallele au toit",
  "[(-262.5, 29.21), (-240, 30.02), (-222, 30.95), (-215, 31.19), (-190, 31.70), (-170, 32.25), (-158, 32.45), (-146, 32.30)])          # axe du panneau de cabine [M] : releve de ,9 (couronnes des plafonniers et des bouches sur F-HAHF et N960DH), soit 1,22 m au-dessus du plancher (manuel) ; ,45 seulement sous l'arche, qui le borde")
# --- hauteurs du plancher
r("np.arange(-15.0, 33.0, 1.5)","np.arange(-18.0, 33.0, 1.5)")
r("g = lambda a: min(float(mur_g(-10, a)) + .5, _peau_x(-14.1, a, 1, -1.7)); d = lambda a: -min(float(mur_d(-10, a)) + .5, _peau_x(-14.1, a, -1, -1.7)); r = lambda a: -_peau_x(-14.1, a, -1, -2.0); l = lambda a: _peau_x(-14.1, a, 1, -2.0);",
  "yb = YP - .3; g = lambda a: min(float(mur_g(-10, a)) + .5, _peau_x(yb, a, 1, -1.7)); d = lambda a: -min(float(mur_d(-10, a)) + .5, _peau_x(yb, a, -1, -1.7)); r = lambda a: -_peau_x(yb, a, -1, -2.0); l = lambda a: _peau_x(yb, a, 1, -2.0);")
r("w = lambda a: _peau_x(-7.0, a, 1, -2.0); A = [244.0,","w = lambda a: _peau_x(YP + 6.8, a, 1, -2.0); A = [244.0,")
r("w = min(w(-244), _peau_x(-13.8, -244, 1, -1.7)) - .3;","w = min(w(-244), _peau_x(YP, -244, 1, -1.7)) - .3;")
# --- soute : parois claires, descendues sous le plancher sureleve
r("Y_SOUTE = -6.95; ac_soute = lambda y: ipl(y, [(-7.2, -273.2),","Y_SOUTE = YP + 6.65; ac_soute = lambda y: ipl(y, [(-9.2, -273.2),")
r('return feuille(Gi, Ge, "garniture_grise"), feuille(np.array(L)','return feuille(Gi, Ge, "garniture_claire"), feuille(np.array(L)')
r('16, "garniture_grise", fins=["garniture_grise", "garniture_claire", "garniture_claire", "garniture_claire", "garniture_claire", "garniture_grise"]).T(M)','16, "garniture_claire").T(M)')
# retours a l'entree de la soute : du plancher au plafond de la marche, contre la contremarche
r('''        for a, s, bas_, x0 in (((-195.27, -1, YP + .02, 0), (-150.07, 1, YP + .02, 0), (AR - .02, -1, YP + 6.9, -2.36)) if c > 0 else ((-150.07, 1, YP + .02, 0), (AR - .02, -1, YP + 6.9, -2.36))):''',
  '''        xm = min(_peau_x(YP + 6.8, -244, 1, -2.0), _peau_x(YP, -244, 1, -1.7)) - .45; bs = np.array([[(c * x, y, AR - .02) for x in (min(xm, _peau_x(y, AR, c, -1.2) - .3), _peau_x(y, AR, c, -1.2))] for y in (YP + .02, -13.4, -11.2, YP + 6.9)]); p += feuille(bs, bs - [0, 0, .12], "garniture_noire")          # joue entre la contremarche de la soute et la paroi : rien de la structure ne se voit
        for a, s, bas_, x0 in (((-195.27, -1, YP + .02, 0), (-150.07, 1, YP + .02, 0), (AR - .02, -1, YP + 6.9, -2.36)) if c > 0 else ((-150.07, 1, YP + .02, 0), (AR - .02, -1, YP + 6.9, -2.36))):''')
# --- poste : pieces posees sur l'ancien plancher
r("p += X.bloc([(-103.2, -13.7), (-107.35, -13.7),","p += X.bloc([(-103.2, YP + .1), (-107.35, YP + .1),")
r("ipl(v, [(-13.8, 18.7), (-5, 19.5),","ipl(v, [(-15.6, 18.5), (-5, 19.5),")
# --- etiquette de la tablette
r('m_paroi(9.98, -198.35, -1), "Tablette rangée','m_paroi(10.83, -198.35, -1), "Tablette rangée')
# --- arche : suit le panneau releve
r('''(12.7, J(-239.72, -3.61, -3.38, -242.25)), (11.2, P), (9.5, P))]), "garniture_claire"), 40)''','''(12.7, J(-239.72, -3.61, -3.38, -242.25)), (11.2, P), (9.5, P))]), "garniture_claire")
    t = np.clip((13.5 - np.abs(p.v[:, 0])) / 4.0, 0, 1); p.v[:, 1] += np.where(p.v[:, 1] > 20, .45 * t * t * (3 - 2 * t), 0); return lisse(p, 40)          # le haut de l'arche monte de ,45 avec le panneau qu'elle borde''')
r('''    return lisse(_anneau(P, D_, 7.2, 9.5) + nappe(''','''    p = _anneau(P, D_, 7.2, 9.5) + nappe(''')
open(A,"w",encoding="utf-8",newline="").write(t); print("ok",n0,len(t))
# --- vitres
B=S_+"msfs.py"; u=open(B,encoding="utf-8",newline="").read(); a='("vitre_cabine", "TBM960_HUBLOTS", (.70, .74, .74), .10)'; assert u.count(a)==1; open(B,"w",encoding="utf-8",newline="").write(u.replace(a,'("vitre_cabine", "TBM960_HUBLOTS", (.35, .47, .80), .45)'))
B=S_+"finitions.py"; u=open(B,encoding="utf-8",newline="").read(); a='"vitre_cabine": ((.022, .025, .028),'; assert u.count(a)==1; open(B,"w",encoding="utf-8",newline="").write(u.replace(a,'"vitre_cabine": ((.004, .012, .060),'))
print("vitres ok")
