from com import *
import pieces6_porte as M, pieces6_prise as PR, time
V=lambda t,m: print("%-26s %6d  rangs/st"%(t,m.nb))
c=M.vitre_poignee(); ext,_=K.decoupe("porte_haut"); fa=M.fente_air(); VO=M.places_voyants(); vo=[M.cercle_S(q,r) for q,r in VO[:3]]
print("stations ext",len(M.stations_(ext,30)),"vitre",len(M.stations_(c,24)),"fente",len(M.stations_(fa,6)),"voy",len(M.stations_(vo[0],5)))
V("haut panneau",M.panneau_(ext,[c,fa]+vo,pas_mm=30,pas_trous=[24,6,5,5,5])); V("ebrasement prise",PR.ebrasement()); V("ebr simple",K.ebrasement("vitre_porte6",12.,bord_mm=9.,rangs=11,pas_mm=24)); V("fente",M.poche(fa,6.,1.2,"a","b",depouille=.4,r_fond=.8,pas_mm=6)); V("voyants3",M.voyants(VO[:3],None)[0])
B=M.relief_bas(1); cr=M.creneau(); R=K.C("porte_pilote").decale(-(K.JEU_PORTE-1.5)/2); ext=K.contour([(R,M._vers_q(-3,-139.9)),"ceinture_g",(R,M._vers_q(5,-115.75)),cr],M._vers_q(6,-130),1.5,5.0)
po=M.arrondi([(y,a) for a,y in M.POCHE]); g=M.trou_buse(1); v=[M.cercle_S(q,r) for q,r in VO[3:]]; print("stations ext",len(M.stations_(ext,30)),"poche",len(M.stations_(po,18)),"buse",len(M.stations_(g[0],8)))
for mm in ((11.,34.),(16.,45.)):
  for tol in ((.35,8.),(.5,11.),(.7,14.)):
    t=time.time(); V("bas panneau %s %s"%(mm,tol),M.panneau_(ext,[po,g[0]]+v,pas_mm=30,pas_trous=[18,8,5],maille_mm=mm,relief=B,cache=M.sous_accoudoir(1),grille=M.grille_bas(1),tol_mm=tol[0],tol_deg=tol[1]))
V("poche",M.poche(po,58.,4.,"a","b",B,depouille=4,r_fond=7,pas_mm=18)); V("niche",M.niche(cr)); V("fond buse",M.fond_buse(g,B)); V("voy",M.voyants(VO[3:],B)[0])
