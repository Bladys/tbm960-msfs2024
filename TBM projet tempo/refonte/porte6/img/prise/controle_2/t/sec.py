import pickle,sys,numpy as np
sys.dont_write_bytecode=True; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src")
import peau as K, pieces6_porte as M
from PIL import Image, ImageDraw
IN=25.4; D=T+"refonte/porte6/img/prise/controle_2/t/"
A=pickle.load(open(D+"neuf.pkl","rb")); tp=pickle.load(open(D+"topo.pkl","rb")); R=pickle.load(open(D+"rep.pkl","rb"))
c0,ax,Mc,Wg=(R[k] for k in ("c0","ax","Mc","Wg"))
H=lambda v: np.stack([v[:,0],v[:,2],-v[:,1]],1)/0.0254
g=A["PP_GARNITURE_HAUT"]; V=H(g["v"]); t=g["t"]; C=tp["C"]
M.vitre_poignee(); o=K.ebrasement("vitre_porte6",12.0,bord_mm=9.0,rangs=11,pas_mm=24,tendre=False)
F=o.F; To=[]
for f in F: 
    f=[i for i in f if i>=0]; To.append(f[:3]); 
    if len(f)==4: To.append([f[0],f[2],f[3]])
To=np.array(To); Vo=o.V
# triangles ordinaires proches
tc=Vo[To].mean(1); To=To[np.linalg.norm(tc-c0,axis=1)*IN<260]
a_,b_,c_=Vo[To[:,0]],Vo[To[:,1]],Vo[To[:,2]]
def pdist(P):
    out=np.empty(len(P))
    ab=b_-a_; ac=c_-a_; n=np.cross(ab,ac); nn=(n*n).sum(1); ok=nn>1e-14
    A0,B0,C0,ab,ac,n,nn=a_[ok],b_[ok],c_[ok],ab[ok],ac[ok],n[ok],nn[ok]
    for i,p in enumerate(P):
        ap=p-A0
        d_plane=(ap*n).sum(1)/nn
        q=ap-d_plane[:,None]*n
        d00=(ab*ab).sum(1); d01=(ab*ac).sum(1); d11=(ac*ac).sum(1); d20=(q*ab).sum(1); d21=(q*ac).sum(1); den=d00*d11-d01*d01
        v=(d11*d20-d01*d21)/den; w=(d00*d21-d01*d20)/den
        inside=(v>=0)&(w>=0)&(v+w<=1)
        d=np.where(inside,np.abs(d_plane)*np.sqrt(nn),1e9)
        for X,Y in ((A0,B0),(B0,C0),(C0,A0)):
            e=Y-X; s=np.clip(((p-X)*e).sum(1)/np.maximum((e*e).sum(1),1e-12),0,1)
            d=np.minimum(d,np.linalg.norm(p-X-s[:,None]*e,axis=1))
        out[i]=d.min()
    return out*IN
q0,e0=K.vers_carte(c0[None]); o0=c0-Mc*e0[0]/IN; print('creux a %.1f mm sous S'%-e0[0])
def coupe(tri,Vv,s):
    """segments du maillage dans le plan (p-c0).ax = s mm ; rend (n,2,3)"""
    d=(Vv[tri]-c0)@ax*IN-s; segs=[]
    m=(d.min(1)<0)&(d.max(1)>0)
    for tr,dd in zip(tri[m],d[m]):
        pts=[]
        for i,j in ((0,1),(1,2),(2,0)):
            if dd[i]*dd[j]<0: u=dd[i]/(dd[i]-dd[j]); pts.append(Vv[tr[i]]*(1-u)+Vv[tr[j]]*u)
        if len(pts)==2: segs.append(pts)
    return np.array(segs)
def proj(P): return np.stack([(P-o0)@Wg*IN,(P-o0)@Mc*IN],-1)
near=np.linalg.norm(V[t].mean(1)-c0,axis=1)*IN<230
peau_t=t[near & ~np.isin(C[:],[7607])]
creux_mask=np.isin(C,[6350,7607])
res=[]
for s in range(-150,181,6):
    sg=coupe(t[near],V,s)
    if not len(sg): continue
    P=sg.reshape(-1,3); 
    # exclut le creux pour la saillie
    sg2=coupe(t[near & ~creux_mask],V,s).reshape(-1,3)
    pr=proj(sg2); m=(np.abs(pr[:,0])<60)&(pr[:,1]<-6)&(pr[:,1]>-75)
    d=pdist(sg2[m]); k=int(np.argmax(d)); res.append((s,d[k],pr[m][k]))
E=np.array([r[1] for r in res]); S=np.array([r[0] for r in res])
for r in res: print("s %4d  saillie %5.1f mm  (w %.0f, m %.0f)"%(r[0],r[1],*r[2]))
fine=np.arange(S[0],S[-1],1.0); ei=np.interp(fine,S,E)
emax=E.max(); 
for f in (.05,.5):
    idx=fine[ei>f*emax]; print("longueur a %.0f%% : %.0f mm (de %.0f a %.0f)"%(f*100,idx.max()-idx.min(),idx.min(),idx.max()))
full=fine[ei>.95*emax]; print("saillie max %.1f ; plateau a 95%% de %.0f a %.0f ; bout bas (5->95%%) %.0f mm, bout haut %.0f mm"%(emax,full.min(),full.max(),full.min()-fine[ei>.05*emax].min(),fine[ei>.05*emax].max()-full.max()))
pickle.dump((S,E),open(D+"saillie.pkl","wb"))
# planche de coupes
W_,H_=420,420; im=Image.new("RGB",(W_*4,H_*2),"white"); dr=ImageDraw.Draw(im); sc=5.0
for k,s in enumerate([-100,-70,-45,-20,20,55,95,135]):
    ox,oy=(k%4)*W_,(k//4)*H_
    def px(p): return (ox+210+p[0]*sc, oy+40-p[1]*sc)
    for tri,Vv,col,wd in ((To,Vo,(150,150,150),1),(t[near],V,(0,0,0),2),(t[near&creux_mask],V,(220,0,0),2)):
        sg=coupe(tri,Vv,s)
        for seg in sg:
            q=proj(seg)
            if (np.abs(q[:,0])<42).all() and (q[:,1]>-70).all() and (q[:,1]<7).all(): dr.line([px(q[0]),px(q[1])],fill=col,width=wd)
    dr.text((ox+6,oy+6),"s=%d mm  (gris: ebrasement ordinaire ; rouge: creux)"%s,fill=(0,0,200))
    dr.text((ox+6,oy+H_-16),"cabine en haut, glace a droite ; 10 mm = 50 px",fill=(0,0,200))
    dr.line([(ox+W_-1,oy),(ox+W_-1,oy+H_)],fill=(180,180,180)); dr.line([(ox,oy+H_-1),(ox+W_,oy+H_-1)],fill=(180,180,180))
    dr.line([px((-36,-64)),px((-26,-64))],fill=(0,0,0),width=3)
im.save(D+"../coupes.png")
# face cabine : sommets a moins de 10 mm sous la face, pres de la prise
q,e=K.vers_carte(V[np.linalg.norm(V-c0,axis=1)*IN<220])
Vn=V[np.linalg.norm(V-c0,axis=1)*IN<220]
print("sommets proches : %d ; hauteur max sur S %.3f mm"%(len(Vn),e.max()))
m=(e>-9.5)
d=pdist(Vn[m]); 
m2=np.abs(e[m])>0.05
print("bande a moins de 9,5 mm sous la face cabine : %d sommets ; hors face (|e|>0,05) %d, ecart max a l'ebrasement ordinaire %.3f mm"%(m.sum(),m2.sum(),d[m2].max() if m2.any() else 0))
face=(np.abs(e)<=0.05); print("sommets sur la face cabine exacte:",face.sum(), "e max %.4f min %.4f"%(e[face].max(),e[face].min()))
print("--- face cabine pres du bord de glace")
cv=K.C("vitre_porte"); l0=float(cv.proche(q0)[0][0]); qa,ea=K.vers_carte(Vn); l,d_=cv.proche(qa)
m3=(ea>-9.5)&(ea<-0.05)&(np.abs(d_)<14)&(np.abs(l-l0)<170)
d=pdist(Vn[m3]); print("centre prise l=%.0f mm ; %d sommets entre 0,05 et 9,5 mm sous la face pres du bord : ecart a l'ebrasement ordinaire max %.3f mm, moy %.3f"%(l0,m3.sum(),d.max(),d.mean()))
print("--- creux de surface (recul sous l'ebrasement ordinaire), hors creux de main")
def poly(tri,Vv,s):
    sg=coupe(tri,Vv,s)
    return proj(sg.reshape(-1,3))
for s in (-84,-72,-60,-48,0,48,66,84,102):
    a=poly(To,Vo,s); b=poly(t[near & ~creux_mask],V,s)
    a=a[(np.abs(a[:,0])<30)&(a[:,1]>-70)&(a[:,1]<-6)]; a=a[np.argsort(a[:,1])]
    b=b[(np.abs(b[:,0])<30)&(b[:,1]>-70)&(b[:,1]<-6)]
    low=b[b[:,1]<-40]
    if len(low) and len(a):
        d=low[:,0]-np.interp(low[:,1],a[:,1],a[:,0]); print("s %4d : pres de la glace, recul max %.1f mm (a %.0f mm sous la face)"%(s,-d.min(),-low[np.argmin(d),1]))
