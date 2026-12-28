# bouts de la prise : triangulation directe (F-HAHF + p14), et coins vus sur F-HAHF seul, poses sur le plan de la plaque -> (t, s, h)
src=open("refonte/retours_copie8/porte/tri_prise.py",encoding="utf-8").read(); exec(src[:src.index("def ecart(")])
PL=lambda x,y:np.array([230+(x-906)/2,160+y/2]); P1=lambda x,y:np.array([300+x/1.5,300+y/1.5])
def tsh(p):
    r=least_squares(lambda v:(P_(v[0],v[1])+nrm(v[0],v[1])*v[2]/25.4-p)*25.4,[50.,40.,10.]); return r.x
def tri(a,b):
    r=least_squares(lambda p:np.r_[pj(w1,p)-a,pj(w2,p)-b],P_(50,40)); return tsh(r.x),(r.cost*2)**.5
for nom,a,b in (("haut de la fente",PL(1298,997),P1(127,641)),("haut de la levre",PL(1330,1012),P1(143,648)),("bas de la fente",PL(1345,1203),P1(213,830)),("sommet de rampe",PL(1300,925),P1(133,600))):
    v,e=tri(a,b); print(nom,"t %.0f s %.0f h %.0f  ecart px %.1f"%(*v,e))
hp=lambda s:31*np.clip(s/51,0,1.2)
def sur(a,plan): r=least_squares(lambda v:pj(w1,P_(v[0],v[1])+nrm(v[0],v[1])*(hp(v[1]) if plan else 0)/25.4)-a,[50.,30.]); return r.x,r.cost**.5
for nom,x,y,plan in (("rampe sommet (nu)",1300,925,0),("rampe pointe droite (plaque)",1435,975,1),("rampe pointe droite (nu)",1435,975,0),("rampe coin interieur (plaque)",1345,1035,1),("rampe milieu bas (plaque)",1390,1012,1),("marche bas pres levre (plaque)",1362,1238,1),("marche bas pres levre (nu)",1362,1238,0),("marche milieu",1420,1232,1),("marche bord",1475,1215,1),("fold vitre pane haut",1437,1040,1),("fold pane bas",1455,1215,1)):
    v,e=sur(PL(x,y),plan); print(nom,"t %.0f s %.0f  %.2f"%(*v,e))
# angle de la plaque avec la face cabine et avec l'ebrasement
for t in (45,75):
    a,b,c_=P_(t,0),P_(t,51)+nrm(t,51)*31/25.4,P_(t,60); q=K.vers_carte(a[None])[0]; n=K.normale(q)[0]; u=lambda v:v/np.linalg.norm(v); print("t",t,"plaque / face cabine %.0f deg"%(90-np.degrees(np.arccos(abs(u(b-a)@n)))),"ebrasement / face cabine %.0f deg"%(90-np.degrees(np.arccos(abs(u(c_-a)@n)))),"levre a e=%.0f mm de S"%K.vers_carte(b[None])[1][0])
