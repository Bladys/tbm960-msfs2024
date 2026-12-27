from v28 import *
def moy(u,v,axe,val): P=[auplan(n,u,v,axe,val) for n in ("j7","j9")]; return np.round((P[0]+P[1])/2,2).tolist()
print("oeil sur la photo au plan x -4.3",moy(684,142,0,-4.3))
print("projection : axe de l'oeil a x -4.3 / -5.8 / -7.4 :",[np.round(np.mean([CAMS[n][0](p)[0] for n in ("j7","j9")],0)) for p in ((-4.3,-16.3,-77.8),(-5.8,-16.3,-77.8),(-7.4,-16.3,-77.8))])
A=[(758,0),(748,60),(738,110),(735,140),(733,200),(732,230),(726,250),(724,267),(720,285),(716,300)]
B=[(797,5),(795,25),(790,55),(781,85),(768,112),(752,140),(730,185),(696,225),(670,265),(654,293),(641,320),(643,345),(648,365),(650,390),(648,412),(644,428)]
for x in (-6.93,-6.6,-6.0): print("A x",x,[tuple(moy(u,v,0,x)[1:]) for u,v in A])
for x in (-6.6,-6.3,-6.0,-5.7,-5.4): print("B x",x,[tuple(moy(u,v,0,x)[1:]) for u,v in B])
print("flexibles noirs : x -5.6",[tuple(moy(u,v,0,-5.6)[1:]) for u,v in ((656,120),(675,108),(690,75),(714,38),(722,0))]," x -4.6",[tuple(moy(u,v,0,-4.6)[1:]) for u,v in ((656,120),(675,108),(690,75),(714,38),(722,0))])
print("ouverture de la cloison au plan a -75.2 : coin haut droit",moy(645,177,2,-75.2),"bas du bord",moy(632,240,2,-75.2),"bord haut",moy(560,172,2,-75.2),moy(510,172,2,-75.2))
print("bout droit de l'arbre, au plan a -69.8 :",moy(620,245,2,-69.8),"milieu",moy(560,245,2,-69.8),"bague gauche",moy(512,247,2,-69.8),"oeil levier D",moy(555,309,2,-69.75), "contact arriere vis",moy(655,216,0,-3.2),moy(649,236,0,-3.2))
pj,C,c=vue("28kembv"); J=K.etat(1.0,c["compression"],c["braquage"],0)
# raccord de la durite B : 28kemb (192,790) et fin du rouge (226,775), z1 (644,428)
def ray28(u,v):
    q=V_["28kembv"]; k=1172/q["w"]; R=np.array(c["R"]); d=R.T@np.array([(u/k+q["x0"]-c["c"][0])/c["f"],(v/k+q["y0"]-c["c"][1])/c["f"],1.0]); return C,d/np.linalg.norm(d)
def croise(o1,d1,o2,d2):
    M=np.array([d1,-d2]).T; s=np.linalg.lstsq(M,o2-o1,rcond=None)[0]; a,b=o1+d1*s[0],o2+d2*s[1]; return (a+b)/2,np.linalg.norm(a-b)
for nom,p28,pz in (("raccord",(192,790),(644,428)),("bout rouge",(226,775),(650,412)),("bout rouge2",(226,775),(650,390))):
    for n in ("j7","j9"): o2,d2=CAMS[n][1](*pz); X,e=croise(*ray28(*p28),o2,d2); print(nom,n,np.round(X,2),"ecart %.2f"%e)
for p in ((-5.5,-23.1,-63.7),(-5.5,-22.6,-64.6),(-6.44,-22.95,-58.88)): print("28kemb",p,np.round(pj(p)[0]),"z1",np.round(np.mean([CAMS[n][0](p)[0] for n in ("j7","j9")],0)))
