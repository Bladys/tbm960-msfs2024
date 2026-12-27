import cal_g as G, cotes_photos as Q, numpy as np, math, json
H=("capot av haut","joint av haut","joint ar haut")
v,c=G.cale("G",G.F,20,H); G.montre("G",v,c); json.dump(list(map(float,v)),open("cam_G.json","w"))
cam,p=G.cam_de(v,"G"); L2,L3,L4=Q.L2,Q.L3,Q.L4
def m(n,q,x): r=cam.plan(q,x); print("  %-34s x %5.2f : y %7.2f  a %7.2f"%(n,x,r[1],r[2])); return r
print("jambe"); 
ax=m("axe, bout du bras",L4(240,732),5.03); m("jante centre",L4(241,726),2.2); m("pneu haut",L4(243,587),0); m("pneu bas",L4(240,849),0); m("pneu avant",L4(102,720),0); m("pneu arriere",L4(384,720),0)
b1=m("bras milieu bas (y 900)",L3(438,900),4.6); b2=m("bras milieu haut (y 760)",L3(476,762),4.2)
f1=m("fut bas (milieu)",L3(499,715),0); f2=m("fut haut (milieu)",L3(513,650),0)
c1=m("collier bas (milieu)",L3(520,642),0); c2=m("corps bas (milieu)",L3(545,595),0); c3=m("corps haut (milieu, sous porte)",L3(551,492),0)
m("compas : pivot haut",L3(452,603),1.91); m("compas : genou",L3(284,614),1.13); m("compas : pivot bas",L3(404,738),1.94)
m("bras a galet : galet",L3(687,632),2.14); m("bras a galet : boulon haut",L3(650,497),.56); m("bras a galet : boulon bas",L3(634,544),.56); m("purge rouge",L3(633,572),.3)
import itertools
for (n,s,t) in (("bras",b1,b2),("fut",f1,f2),("axe->corps",ax,c3),("axe->fut haut",ax,f2),("fut->corps",f1,c3)): print("  inclinaison %-14s %.1f deg"%(n,math.degrees(math.atan2(-(t[2]-s[2]),t[1]-s[1]))))
print("porte gauche (repere brut)")
for x in (6,8,10,12): print("  x",x,{n:tuple(np.round(cam.plan(q,x)[1:],2)) for n,q in dict(avb=L4(219,381),avh=L4(222,257),arb=L4(1072,417),arh=L4(1078,283),joint_ar=L4(946,320)).items()})
print("ventre a x=8 :",[tuple(np.round(cam.plan(L4(X,Y),8)[1:],2)) for X,Y in((20,246),(120,252),(219,256))])
