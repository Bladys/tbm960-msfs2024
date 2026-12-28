import sys; sys.argv=["x"]; sys.path[:0]=["refonte/retours_copie8/porte"]
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from croise import *
def pl(w,U,x):
    o,d_=rayon(w,np.array(U,float)); t=(x-o[0])/d_[:,0]; X=o+d_*t[:,None]; return [(round(float(p[2]),2),round(float(p[1]),2)) for p in X]
S1=[(600,1605),(622,1590),(638,1560),(643,1520),(645,1480),(655,1450),(675,1425),(710,1413),(745,1420),(765,1445)]; S2=[(1010,668),(1050,650),(1080,632),(1110,600),(1135,570),(1152,540),(1163,500),(1165,450),(1175,415),(1195,395),(1225,385),(1255,390)]
for x in (23.6,23.1,22.6): print("S p14 x",x,pl(w1,S1,x)); print("S 964 x",x,pl(w2,S2,x))
F1=[(140,1850),(200,1797),(260,1745),(350,1665),(400,1625),(430,1606),(470,1592)]; F2=[(470,1235),(550,1130),(640,1015),(720,920),(780,860),(835,800),(900,745),(960,695),(1010,665)]
print("pli p14",pl(w1,F1,23.5)); print("pli 964",pl(w2,F2,23.5))
c=PP.creneau(); q=c.a(np.linspace(0,c.longueur_mm,14)[:-1]); P=K.point(q); print("creneau",[(round(float(p[2]),2),round(float(p[1]),2)) for p in P])
R=K.C("porte_pilote"); P=K.point(R.a(np.linspace(0,R.longueur_mm,41)[:-1])); print("bord porte",[(round(float(p[2]),1),round(float(p[1]),1),round(float(p[0]),1)) for p in P if p[1]<9])
a=np.arange(-141,-115.9,2.5); print("S x a y=0,3,5",[[round(float(K.point(K.flanc(y,t,1)[0])[0][0]),2) for y in (-3,0,3,5)] for t in a]); print("ceinture y",[round(float(K._y_ceinture(np.array([t]))[0]),2) for t in a])
print("MOULE",PP.MOULE,"BAS",PP.BAS,"HAUT",PP.HAUT); print("prof ext",[ (n) for n in dir(K) if "ext" in n.lower() or "epais" in n.lower()])
import pieces_fus_porte_pilote as PO; print("TIR",PO.TIR_L,PO.TIR_H,"M_NEZ",PO.M_NEZ.round(3).tolist())
