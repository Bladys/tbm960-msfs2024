from zbl import *
from scipy.optimize import least_squares
yp=lambda x,a,d: float(M.y_plan(x,a,-1))-d
def P(v,s): x,a,d=v; return bouge([(s*x,yp(x,a,d),a)],"QUEUE_PROFONDEUR_G" if s>0 else "QUEUE_PROFONDEUR_D")[0]
D={"A av":((3086.1,1612.7),(4592.2,1596.2)),"A ar":((3093.5,1590.3),(4609,1581.8)),"B av":((3118.5,1616.3),(4564.2,1600.2)),"B ar":((3126.5,1593.0),(4586.6,1581.0))}
for n,(g,d) in D.items():
    r=lambda v: np.r_[px([P(v,1)])[0]-g,px([P(v,-1)])[0]-d]/18
    s=least_squares(r,(42.5,-390,.6)); print(n,"x %.2f a %.2f d %.2f"%tuple(s.x),"ecart in",np.round(r(s.x),2))
# bouche : coins sur les deux photos (haut ext, bas ext, bas int, haut int)
Q={"bas ext":((375,585),(960,1545-910)),"bas int":((1110,665),(450,1605-910)),"haut ext":((310,160),(1145,1230-910)),"haut int":((1280,265),(365,1345-910))}
for n,(g,d) in Q.items():
    g=(3052+g[0]/15,1578+g[1]/15); d=(4521.8+d[0]/12.5,1551.4+d[1]/12.5); r=lambda v: np.r_[px([P(v,1)])[0]-g,px([P(v,-1)])[0]-d]/18
    s=least_squares(r,(42.5,-390,.6)); print(n,"x %.2f a %.2f d %.2f"%tuple(s.x),"ecart in",np.round(r(s.x),2))
# flanc gauche du carenage de droite : profil du bas, vu sur la photo ; pointe avant
for n,uv in (("pointe haut av",(150,1375-910)),("profil",(250,1520-910)),("profil2",(330,1560-910)),("profil3",(200,1470-910))):
    uv=(4521.8+uv[0]/12.5,1551.4+uv[1]/12.5)
    for x in (40.9,41.2):
        r=lambda v: (px([P((x,v[0],v[1]),-1)])[0]-uv)/18; s=least_squares(r,(-388,.6)); print(n,"x",x,"a %.2f d %.2f"%tuple(s.x))
print("--- pattes")
from invbl import inv,gouv
for n,(X,Y) in {"patte ext bout":(75,115),"patte ext bout bas":(100,160),"vis ext":(160,185),"vis ext g":(100,175),"vis ext d":(222,190),"patte ext racine":(270,170),"vis int":(1300,315),"vis int g":(1262,340),"vis int d":(1340,310)}.items():
    r=inv(gouv(-1),[(3052+X/15,1578+Y/15)],42,-390.5); print("%-18s x %.2f a %.2f  ecart %.2f"%(n,*r[0][0],r[2][0]))
for n,(X,Y) in {"D patte int":(300,1330-910),"D disque sous bord":(765,1635-910)}.items():
    uv=(4521.8+X/12.5,1551.4+Y/12.5); r=inv(gouv(-1,"QUEUE_PROFONDEUR_D",-1),[uv],42,-390.5); print("%-18s x %.2f a %.2f ecart %.2f"%(n,*r[0][0],r[2][0]))
