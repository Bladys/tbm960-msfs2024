exec(open("com.py").read())
from PIL import Image, ImageDraw
vit=K.C("vitre_porte"); c,ea,eb,n=np.load("axes.npy")
lc=vit.proche(K.vers_carte(c[None])[0])[0][0]
O=K.ebrasement("vitre_porte",12.0,bord_mm=9.0,rangs=40,pas_mm=6,tendre=False); OV,OT=O.V,O.triangles()
Gm=R["PP_GARNITURE_HAUT"]
def cadre(l):
    q=vit.a([l]); P=K.point(q)[0]; N=K.normale(q)[0]; tg=unit(vit.p([l+2])[0]-vit.p([l-2])[0]); w=np.cross(N,tg); w=unit(w)
    d=vit.normale([l])[0]; dv=K.point(q-d*.3)[0]-P
    if w@dv<0: w=-w
    z=-N; z=unit(z-(z@tg)*tg); return P,tg,w,z
def coupe(V,T,l,rayon=2.6):
    P,tg,w,z=cadre(l); tri=V[T]; keep=np.linalg.norm(tri.mean(1)-P,axis=1)<rayon; idx=np.flatnonzero(keep); tri=tri[idx]
    d=(tri-P)@tg; segs=[]
    for k,(t,dd) in enumerate(zip(tri,d)):
        pts=[]
        for i,j in ((0,1),(1,2),(2,0)):
            if (dd[i]>0)!=(dd[j]>0):
                f=dd[i]/(dd[i]-dd[j]); x=t[i]+(t[j]-t[i])*f; pts.append(((x-P)@w*MM,(x-P)@z*MM))
        if len(pts)==2: segs.append((pts[0],pts[1],idx[k]))
    return segs
def dessine(stations,nom):
    W,H=560,520; S=8.0
    im=Image.new("RGB",(W*len(stations)//1 if len(stations)<=3 else W*3,H*((len(stations)+2)//3)),"white"); d=ImageDraw.Draw(im)
    for k,x in enumerate(stations):
        l=lc+x; ox,oy=(k%3)*W+170,(k//3)*H+60
        pr=lambda p:(ox+p[0]*S,oy+p[1]*S)
        for a,b,_ in coupe(OV,OT,l): d.line([pr(a),pr(b)],fill=(180,180,180),width=1)
        col={1:(0,0,0),2:(200,0,0)}
        ss=coupe(Gm["v"],Gm["tv"],l)
        for a,b,i in ss: d.line([pr(a),pr(b)],fill=col[2] if i in set(ic.tolist()) else col[1],width=2)
        # glace, peau
        for off,cc in ((9.2,(0,120,220)),(0.0,(0,160,0))):
            pts=[]
            P,tg,w,z=cadre(l)
            for u in np.linspace(-20,50,36):
                q,_=K.vers_carte((P+w*u/MM)[None]); X=K.exterieur(q,off)[0]; pts.append(((X-P)@w*MM,(X-P)@z*MM))
            d.line([pr(p) for p in pts],fill=cc,width=1)
        for g in range(-20,51,10): d.line([pr((g,-6)),pr((g,-4))],fill="black"); d.text(pr((g-1,-8)),str(g),fill="black")
        for g in range(0,51,10): d.line([pr((-20,g)),pr((-18,g))],fill="black"); d.text(pr((-22.5,g)),str(g),fill="black")
        d.text(((k%3)*W+10,(k//3)*H+8),"x = %+d mm du milieu du creux  (w -> vers la vitre, z -> vers l'exterieur ; cabine en haut)"%x,fill="black")
    im.save(nom)
dessine([-90,-60,-40,-20,0,20,45,75,110],"coupes.png")
# saillie par station contre l'ebrasement ordinaire
tOV=OV[OT]; w_=np.array([(i,j,4-i-j) for i in range(5) for j in range(5-i)])/4; ech=(tOV.transpose(0,2,1)@w_.T).transpose(0,2,1).reshape(-1,3); tree=cKDTree(ech)
def pt_tri(p,tri):  # distance point-triangles (Ericson)
    a,b,c_=tri[:,0],tri[:,1],tri[:,2]; ab,ac,ap=b-a,c_-a,p-a; d1=(ab*ap).sum(1); d2=(ac*ap).sum(1); bp=p-b; d3=(ab*bp).sum(1); d4=(ac*bp).sum(1); cp=p-c_; d5=(ab*cp).sum(1); d6=(ac*cp).sum(1)
    va=d3*d6-d5*d4; vb=d5*d2-d1*d6; vc_=d1*d4-d3*d2; den=va+vb+vc_+1e-30; v=vb/den; w=vc_/den; X=a+ab*v[:,None]+ac*w[:,None]
    m=(vc_<=0)&(d1>=0)&(d3<=0); X[m]=a[m]+ab[m]*(d1[m]/(d1[m]-d3[m]+1e-30))[:,None]
    m=(vb<=0)&(d2>=0)&(d6<=0); X[m]=a[m]+ac[m]*(d2[m]/(d2[m]-d6[m]+1e-30))[:,None]
    m=(va<=0)&(d4-d3>=0)&(d5-d6>=0); X[m]=b[m]+(c_-b)[m]*((d4-d3)[m]/((d4-d3)[m]+(d5-d6)[m]+1e-30))[:,None]
    m=(d1<=0)&(d2<=0); X[m]=a[m]; m=(d3>=0)&(d4<=d3); X[m]=b[m]; m=(d6>=0)&(d5<=d6); X[m]=c_[m]
    return np.linalg.norm(X-p,axis=1)
cen=tOV.mean(1); ct=cKDTree(cen)
vb=np.unique(Gm["tv"][ie]); Vb=Gm["v"][vb]
D=np.zeros(len(Vb))
for i,p in enumerate(Vb):
    nb=ct.query(p,60)[1]; D[i]=pt_tri(p,tOV[nb]).min()*MM
np.save("saillie_v.npy",np.stack([vb,D]))
q,e=K.vers_carte(Vb); lv,dist=vit.proche(q)
print("saillie maxi contre l'ebrasement ordinaire : %.1f mm (abscisse %.0f)"%(D.max(),lv[D.argmax()]-lc))
bins=np.arange(-160,181,5); prof=np.array([D[(lv-lc>=b-4)&(lv-lc<b+4)].max() if ((lv-lc>=b-4)&(lv-lc<b+4)).any() else 0 for b in bins])
for f in (.05,.25,.5,.75,.9):
    ss=bins[prof>f*D.max()]; print("  au-dessus de %d %% : de %+d a %+d mm = %d mm"%(f*100,ss.min(),ss.max(),ss.max()-ss.min()))
print("profil (x:saillie)", " ".join("%+d:%.1f"%(b,p) for b,p in zip(bins,prof) if b%10==0))
