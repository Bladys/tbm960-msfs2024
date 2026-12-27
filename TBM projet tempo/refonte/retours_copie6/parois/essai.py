# essai.py : tour de pare-brise neuf (source actuelle) -> v/pb_neuf.npz pour voir.py ; mesure le jeu des faces AJOUTEES avec la casquette
import sys; ICI="H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/parois"; exec(open(ICI+"/jeu.py",encoding="utf-8").read().split("P=semis(C[g])")[0])
g=(C[:,:,1].max(1)>8); t=cKDTree(semis(C[g],.008)); old=np.load(ICI+"/v/pb.npz"); R=[[],[],[]]
for c,n in ((1,"G"),(-1,"D")):
    m=W.pare_brise(c); F=m.F; tri=m.triangles(); tg=np.r_[m.T,m.T[F[:,3]>=0]]; P=m.V[tri]; V=old["mod/PP6_PARE_BRISE_%s|v"%n]; cen=V[old["mod/PP6_PARE_BRISE_%s|t"%n]].mean(1); neuf=cKDTree(cen).query(P.mean(1))[0]>1e-3
    p=semis(P[neuf],.01); d=t.query(p)[0]*25.4; i=d.argmin(); print(n,"triangles",len(P),"dont neufs",neuf.sum(),"anciens",len(cen),"; jeu des neufs mini %.2f mm en %s"%(d.min(),p[i].round(2)),"; aire neuve cm2 %.1f"%(np.linalg.norm(np.cross(P[neuf][:,1]-P[neuf][:,0],P[neuf][:,2]-P[neuf][:,0]),axis=1).sum()/2*6.4516), "a max neuf %.2f"%P[neuf][:,:,2].max())
    for r in np.arange(1,3,.5): print("   part sous %.1f mm : %.2f %%"%(r,100*(d<r).mean()))
    R[0].append(P); R[1].append(m.N[tri]); R[2].append(tg==W.HAUT)
np.savez(ICI+"/v/pb_neuf.npz",P=np.concatenate(R[0]),N=np.concatenate(R[1]),E=np.concatenate(R[2]))
if len(sys.argv)>1:
    print("bords libres, normales contraires :",[(int(((np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])*N[:,0]).sum(1)<0).sum())) for P,N in zip(R[0],R[1])], "aire mini cm2 %.6f"%min((np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)*3.2258).min() for P in R[0]))
    from PIL import Image,ImageDraw
    im=Image.new("RGB",(1800,900),"white"); dr=ImageDraw.Draw(im)
    for k,(P,c,n) in enumerate(zip(R[0],(1,-1),"GD")):
        V=old["mod/PP6_PARE_BRISE_%s|v"%n]; cen=V[old["mod/PP6_PARE_BRISE_%s|t"%n]].mean(1); neuf=cKDTree(cen).query(P.mean(1))[0]>1e-3
        fx=lambda v:(k*900+(v[2]+119)*100,(20.5-v[1])*100)
        for q,b in zip(P,neuf):
            if abs(q[0,0])>19: dr.polygon([fx(v) for v in q],outline=(220,0,0) if b else (150,150,150))
        dr.line([fx((0,y,a)) for a,y in W.CONTACT_CASQUETTE],fill=(0,0,255),width=2)
    im.save(ICI+"/v/essai.png")
for P,n in zip(R[0],"GD"):
    p=semis(P[(P[:,:,2].min(1)>-115.45)&(np.abs(P[:,0,0])>20)],.01); d=t.query(p)[0]*25.4; k=p[:,2]>-115.2; print(n,"partie prolongee (a > -115,2) : jeu mini avec la casquette %.2f mm ; bout a %.2f"%(d[k].min(),p[:,2].max()))
