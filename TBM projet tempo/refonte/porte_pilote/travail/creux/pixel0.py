# pixel d'une vue de l'etabli -> point de la garniture haute (s, e, d)
import sys; ARG=sys.argv[:]
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
o,c,ch=[np.array(eval("["+x+"]"),float) for x in ARG[1].split(";")]; W,H=1500,1000
nn=lambda v:v/np.linalg.norm(v); B=lambda p:np.array([p[0],-p[2],p[1]]); BI=lambda p:np.array([p[0],p[2],-p[1]])
Pm=None
import mouvement_fus as MV2; Pm=np.array(MV2.etat(pilote=0.0)["PORTE_PILOTE"]); Mi=np.linalg.inv(Pm)
z=nn(B(Pm[:3,:3]@(o-c))); x=nn(np.cross([0,0,1.0],z)); y=np.cross(z,x); f=W/2/math.tan(ch[0]*RAD/2); O_=B((Pm@np.r_[o,1])[:3]); ss=np.arange(60,108,.1); cc=au(ss)[0]
for px in ARG[2].split(" "):
    u,v=[float(t) for t in px.split(",")]; d=nn((u-W/2)/f*x+(H/2-v)/f*y-z); t=np.arange(2,40,.01); P_=O_+t[:,None]*d; H3=np.stack([P_[:,0],P_[:,2],-P_[:,1]],1); H3=H3@Mi[:3,:3].T+Mi[:3,3]; k=(H3>[15,3,-148]).all(1)&(H3<[27,29,-112]).all(1); H3=H3[k]; g=f_haut(H3,1); j=np.nonzero(g<0)[0]
    if not len(j): print(px,"rien ; au plus pres %.3f"%g.min(),H3[g.argmin()].round(2)); j=[g.argmin()]
    p=H3[j[0]]; r=REL(p[None])[:,0]; print(px,"H",p.round(2),"s %.1f e %.2f d %.2f tl %.2f D %.2f le %.2f"%(ss[((r[:2]-cc)**2).sum(1).argmin()],r[3],r[2],r[17],r[10],r[14]))
