exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
PO_L, PO_W = P.PO_L, P.PO_W
import mouvement_fus as MF
o,R,sg=P.rep_poche(); print("origine",o.round(3),"\n",R.T.round(3),sg); E=MF.etat(pilote=1)["PORTE_PILOTE"][:3,:3]; W=E@R; print("porte ouverte\n",W.T.round(3)); best=[]
for az in range(0,360,4):
    for el in range(-40,61,4):
        z=np.array([math.sin(az*RAD)*math.cos(el*RAD),math.sin(el*RAD),math.cos(az*RAD)*math.cos(el*RAD)]); 
        if z@W[:,2]>-.05: continue
        x=np.cross(z,[0,1,0]); x/=np.linalg.norm(x); y=np.cross(x,z); s=np.array([W[:,0]@x,W[:,0]@y]); t=np.array([W[:,1]@x,W[:,1]@y]); an=math.degrees(math.atan2(-s[1],-s[0])); ar=abs(s[0]*t[1]-s[1]*t[0]); rap=PO_L/PO_W*(s@s)/ar if 0 else PO_L*np.linalg.norm(s)/(PO_W*ar/np.linalg.norm(s))
        ta=math.degrees(math.atan2(t[1],t[0])); best.append((abs(an-38)+20*abs(rap-2.9)+.4*abs((ta if (ta:=math.degrees(math.atan2(t[1],t[0]))) else 0)-125),az,el,round(an),round(rap,2),round(ta),z.round(2)))
best.sort(key=lambda b:b[0])
for b in best[:12]: print(b, "oeil porte", (o-11*(E.T@b[6])).round(2))
# bandes : distance de chaque bord au bout de la paroi (cote glace) et a la crete (cote siege)
X_,N_=P.tour_poche()
for s in (-2.2,-1.1,0,1.1,2.2):
    q=np.stack([np.full(400,s),np.linspace(-2.2,1.8,400)],1); z=P.z_paroi(q); H=o+np.c_[q,z]@R.T; r=REL(H); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(H,axis=0),axis=1))]; i=lambda v:int(np.abs(q[:,1]-v).argmin()); f=f_haut(H,1); ok=np.abs(f)<.02; k=np.nonzero(ok)[0]; g=np.nonzero(r[2]>r[12])[0]; n=C.gradient(lambda p:f_haut(p,1),H,.02); n/=np.linalg.norm(n,axis=1)[:,None]; an=np.degrees(np.arccos(np.clip(n@R[:,2],-1,1)))
    print("s %.1f : bande glace %.2f ; bord cote siege : paroi encore exacte sur %.2f, normale tourne de 25 deg a %.2f"%(s, L[(g[0] if len(g) else k[-1])]-L[i(PO_W/2)], L[i(-PO_W/2)]-L[k[0]], L[i(-PO_W/2)]-L[np.nonzero((an>25)&(q[:,1]<-PO_W/2))[0].max()] if ((an>25)&(q[:,1]<-PO_W/2)).any() else 9), "d",r[2][i(-PO_W/2)].round(2),r[2][i(PO_W/2)].round(2))
