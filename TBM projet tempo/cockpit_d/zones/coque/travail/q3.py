import lit_photo as LP, cam, numpy as np
from noyau import *
k=5000/1500
# crop 1 : (270,140)-(720,265) sur 1600 px -> 3.556
c1=lambda x,y:((270+x/3.5556)*k,(140+y/3.5556)*k)
P0,P1=np.array([1.45,29.44,-127.70]),np.array([11.5,29.10,-128.55]); e1=unit(P0-P1); n=np.array([0,-.927,-.375]); n=unit(n-e1*(n@e1)); 
print("e1",e1.round(4),"n",n.round(4))
pl=lambda pts,w=0.: LP.plan_("D",[c1(*p) for p in pts],P1+n*w/25.4,n)
print("pivot K1",pl([(287,160)]).round(2).tolist(),"K2",pl([(380,148)]).round(2).tolist(),"fin rail",pl([(1560,205),(600,167)]).round(2).tolist(),"bouton",pl([(740,240),(740,190)],22).round(2).tolist())
for t in (15,20,25,30):
    d=np.array([0,-np.sin(np.radians(t)),np.cos(np.radians(t))]); nn=np.array([0,-np.cos(np.radians(t)),-np.sin(np.radians(t))]); q=LP.plan_("D",[c1(*p) for p in [(10,190),(15,290),(40,335),(120,385),(250,405),(800,418),(1300,405),(1500,378),(1590,340),(1600,300),(1600,170)]],P1-nn*.24,nn); print(t,"feuille",[ (round(float(a[0]),2),round(float((a-P1)@d),2)) for a in q])
print("platine",LP.surf("D",[c1(255,75),c1(150,75),c1(365,75)],-2.6).round(2).tolist())
c5=lambda x,y:((1220+(x-660)/3.857)*k,(870+(y-985)/3.857)*k)
for nm,p in (("mano",(865,1210)),("epaule g",(760,1200)),("epaule d",(1060,1290)),("etiquette haut g",(750,1270)),("tete",(960,1110))): print(nm, LP.plan_("D",[c5(*p)],(0,0,-126.86),(0,0,1)).round(2).tolist(), LP.plan_("D",[c5(*p)],(-21.5,0,0),(1,0,0)).round(2).tolist())
print("proj centre bouteille", [ (cam.proj("D",[[-22.3,y,-126.86]])[0]/k).round(0).tolist() for y in (0,-2,-4)])
c4=lambda x,y:((0+x/2.5)*k,(710+(y-985)/2.5)*k)
print("levier : pivot, bout", LP.plan_("D",[c4(70,1340),c4(462,1110),c4(100,1440),c4(180,1290),c4(420,1100),c4(470,1140)],(23.0,0,0),(1,0,0)).round(2).tolist())
print("bouton :", LP.plan_("D",[c4(535,1110),c4(485,1120),c4(580,1100)],(23.5,0,0),(1,0,0)).round(2).tolist())
c6=lambda x,y:((240+(x-1205)/4.875)*k,(750+(y-985)/4.875)*k)
print("poignee encastree", LP.plan_("D",[c6(1420,1046),c6(1555,1060),c6(1368,1244),c6(1270,1220)],(0,3.85,0),(0,1,0)).round(2).tolist())
