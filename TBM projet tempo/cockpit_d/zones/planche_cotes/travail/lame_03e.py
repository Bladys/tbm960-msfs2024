import sys; sys.dont_write_bytecode=True
import numpy as np, math
import sur
from scipy.optimize import least_squares
pr,c0,ph=sur.camera("03e"); P=lambda X,Y,Z: pr(sur.monde("frein",np.array([[X,Y,Z]])))[0]
import socle_neuf
# cadre de l'image es_03e : meme calcul que essai_socle (376,333) ; 9 px par px photo ; affichage x1.55
F=lambda X,Y:np.array([376+X*3985/2576/9,333+Y*3985/2576/9])
q=np.array([P(0,0,0),P(1,0,0),P(0,1,0),P(0,0,1)]); print("px photo par mm : X",(q[1]-q[0]).round(2),"Y",(q[2]-q[0]).round(2),"Z",(q[3]-q[0]).round(2)); print("camera (mm, repere incline)")
def xy(p,z): return least_squares(lambda w:P(w[0],w[1],z)-p,[0,0]).x
def xz(p,y): return least_squares(lambda w:P(w[0],y,w[1])-p,[0,25]).x
pts={"bout gauche, avant (72,430)":F(68,430),"bout gauche, haut (100,392)":F(98,392),"debut blanc haut (308,398)":F(307,398),"debut blanc bas (315,472)":F(315,472),"coude blanc bas (432,470)":F(432,470),"coude blanc haut (425,392)":F(425,392),"fin blanc haut (525,362)":F(527,363),"fin blanc bas (540,432)":F(540,434)}
for n,p in pts.items(): print("%-34s"%n," a Z 29.6 :",xy(p,29.6).round(1)," 28 :",xy(p,28.0).round(1)," 25 :",xy(p,25.0).round(1)," 22 :",xy(p,22.0).round(1)," 20.5 :",xy(p,20.5).round(1))
print("  avec Y impose (dessus +2.4 / dessous -2.4) : (X, Z)")
for n,y in (("debut blanc haut (308,398)",1.4),("debut blanc bas (315,472)",-1.4),("coude blanc haut (425,392)",1.2),("coude blanc bas (432,470)",-1.2),("fin blanc haut (525,362)",1.0),("fin blanc bas (540,432)",-1.0)): print("   ",n,xz(pts[n],y).round(1))
