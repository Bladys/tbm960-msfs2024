import numpy as np
from scipy.optimize import least_squares
K=np.sqrt(1/3); A8=np.sqrt(2/3); t=np.deg2rad(30); u=np.array([np.cos(t),-np.sin(t)]); n=np.array([np.sin(t),np.cos(t)])
def cercle(pts,c0,R0=100):
    P=np.array(pts,float)
    f=lambda p: np.hypot((P-p[:2])@n,((P-p[:2])@u)/K)-p[2]
    r=least_squares(f,[*c0,R0],loss='soft_l1'); return r.x, f(r.x)
def ang(p,c): d=np.array(p,float)-c; return np.rad2deg(np.arctan2((d@u)/K,d@n))
def regulier(pts,rel,c0,R0,th0):
    P=np.array(pts,float); rel=np.deg2rad(rel)
    f=lambda p: (p[:2]+p[2]*(np.cos(p[3]+rel)[:,None]*n+np.sin(p[3]+rel)[:,None]*K*u)-P).ravel()
    r=least_squares(f,[*c0,R0,np.deg2rad(th0)]); return r.x, np.abs(r.fun).max()
# moyeu arriere, capture p7vf1v (969x768) : 8 trous
arr=[(820,28),(850,12),(820,78),(850,132),(894,157),(926,137)]
x,r=cercle(arr,(877,83),86); print("moyeu arriere 8 trous: centre",x[:2].round(1),"R",x[2].round(1),"res",r.round(1),"angles",[round(ang(p,x[:2])) for p in arr])
# meme piece, capture vj8sjf (moyeu entier)
arr2=[(451,319),(482,300),(451,369),(482,422),(526,447),(557,430)]
x2,r2=cercle(arr2,(505,372),86); print("moyeu arriere vue 2 : centre",x2[:2].round(1),"R",x2[2].round(1),"res",r2.round(1),"angles",[round(ang(p,x2[:2])) for p in arr2])
# rondelle 415 (8 trous) dans la meme capture
ron=[(152,493),(182,478),(225,500),(256,554),(256,603),(225,622),(182,597),(151,544)]
x3,r3=cercle(ron,(204,550),86); print("rondelle 415: centre",x3[:2].round(1),"R",x3[2].round(1),"res",r3.round(1),"angles",[round(ang(p,x3[:2])) for p in ron])
ron2=[(520,204),(550,187),(593,210),(622,264),(622,313),(593,331),(551,306),(519,253)]
x4,r4=cercle(ron2,(572,260),86); print("rondelle 415 vue 1: centre",x4[:2].round(1),"R",x4[2].round(1),"res",r4.round(1))
ech=np.mean([x3[2],x4[2]])/2.125; print("ECHELLE px/in",ech.round(2))
fa=[(164,392),(209,394),(259,433),(293,496),(300,558),(275,594),(230,592),(180,552),(145,490),(140,428)]
y,r=cercle(fa,(220,493),115); print("face avant 10 trous R",(y[2]/ech).round(3),"in  res",r.round(1),"angles",[round(ang(p,y[:2])) for p in fa])
gr=[(183,384),(203,579),(293,583)]
print("3 trous beta: R",[round(float(np.hypot((np.array(p)-y[:2])@n,((np.array(p)-y[:2])@u)/K)/ech),3) for p in gr],"angles",[round(ang(p,y[:2])) for p in gr])
print("ouverture: R",[(round((y[0]-148)/0.70711/ech,2)),round((291-y[0])/0.70711/ech,2)])
R10=y[2]/ech
s=137.6/R10; print("\ncylindre avec nouvelle echelle",round(s,2),"-> fut",round(5.68*47.96/s,2),"tube",round(4.6*47.96/s,2),"bandeau",round(5.95*47.96/s,2),"bride",round(6.16*47.96/s,2),"longueurs",[round(v*47.96/s,2) for v in (9.56,7.52,4.6,2.83)],"alesage avant",round(5.36*47.96/s,2))
Rb=np.mean([float(np.hypot((np.array(p)-y[:2])@n,((np.array(p)-y[:2])@u)/K)/ech) for p in gr])
s6=73.6/Rb; print("bague 630 : ext",round(3.82*24.86/s6,2),"int",round(3.11*24.86/s6,2),"(rayons)  douille longueur",round(2.71*24.86/s6,2),"diam",round(0.61*24.86/s6,2))
# bague 620 vue zoom nd97m8, 3 trous, angles imposes 0,144,216
for nom,pts,c0 in (("zoom",[(787,87),(893,278),(806,275)],(830,190)),("page",[(688,362),(743,461),(699,459)],(712,415))):
    for sens in (1,-1):
        x,e=regulier(pts,[0,sens*144,sens*216],c0,90,160); print("bague 620",nom,sens,"centre",x[:2].round(1),"R px",x[2].round(1),"th0",np.rad2deg(x[3]).round(),"ecart",e.round(1))
x,e=regulier([(70,356),(157,460),(113,484)],[0,-144,-216],(107,419),74,160); print("bague 630 centre",x[:2].round(1),"R",x[2].round(1),"ecart",e.round(1))
