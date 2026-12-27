# cale la camera de la photo de silhouette dans le repere de la porte fermee
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read())
src=open("coupe_pm.py",encoding="utf8").read(); i=src.index("def pt_paroi"); j=src.index("if __name__"); exec(src[i:j])
from PIL import Image, ImageDraw
import mouvement_fus as MF; _n, _n2 = P._n, P._n2
G=lambda a,b,n: K.point(S5[a]*(1-np.linspace(.12,.88,n)[:,None])+S5[b]*np.linspace(.12,.88,n)[:,None],-.35)
CR=np.array([pt_paroi(q,-2.6)[0] for q in (-5,-3,6,9,12)]); LAR,BAS=G(1,2,5),G(1,0,5)[:4]; PEN=np.array([21.69,16.2,-121.2]); HAUT=pt_paroi(-7.2,-2.6)[0]
def droite(P_,a,b): a,b=np.array(a,float),np.array(b,float); t=(b-a)/np.linalg.norm(b-a); return (P_-a)@np.array([-t[1],t[0]])
def rod(w): t=np.linalg.norm(w)+1e-12; k=w/t; Kx=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+math.sin(t)*Kx+(1-math.cos(t))*Kx@Kx
o0,c0=np.array([22.61,31.64,-148.09]),np.array([32.7,16.03,-124.54]); E=MF.etat(pilote=1)["PORTE_PILOTE"]
z=_n(c0-o0); x_=_n(np.cross(z,[0,1.,0])); R0=np.stack([x_,-np.cross(x_,z),z])@E[:3,:3]; o0=E[:3,:3].T@(o0-E[:3,3]); print("depart porte fermee",o0.round(2))
def cam(x): return rod(x[3:6])@R0, x[:3], math.exp(x[6])*2400
def pj(P_,x): R_,o_,f=cam(x); v=(P_-o_)@R_.T; w=np.maximum(v[:,2],1.0); return np.stack([f*v[:,0]/w+585,f*v[:,1]/w+1540],1)
def res(x):
    p=pj(np.array([K.point(S5[[1]],-.35)[0],PEN,HAUT]),x)
    return np.concatenate([droite(pj(CR,x),(170,990),(1171,1735)),droite(pj(LAR,x),(160,1200),(262,1580))*.8,droite(pj(BAS,x),(330,1782),(1171,2225))*.6,(p[0]-(300,1775))*.5,(p[1]-(968,1572))*.4,(p[2]-(172,990))*.4,(x[:3]-o0)*.6,x[3:6]*4])
def cale(x):
    lam=1.0; r=res(x); best=r@r
    for it in range(400):
        J=np.stack([(res(x+e)-r)/1e-4 for e in np.eye(7)*1e-4],1); A=J.T@J; d=np.linalg.solve(A+lam*np.diag(np.diag(A)+1e-9),-J.T@r); r2=res(x+d)
        if r2@r2<best: x,r,best=x+d,r2,r2@r2; lam*=.4
        else: lam*=3
        if lam>1e12: break
    return best,x
if __name__=="__main__":
    best,x=min((cale(np.r_[o0,0,0,0,g]) for g in (-1,-.6,0,.5)),key=lambda t:t[0]); r=res(x)
    R_,o_,f=cam(x); print("rms",math.sqrt(best/len(r)).__round__(1),"oeil porte fermee",o_.round(2),"f",round(f)); np.savez("cam_sil.npz",R=R_,pos=o_,f=f,cx=585.,cy=1540.,w=1171.,h=2576.); print(r.round(0))
    im=Image.open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/references_930/photos_utilisateur_2512/930_prise_de_main_silhouette.jpg").convert("RGB"); d=ImageDraw.Draw(im)
    for P_,c in ((CR,"red"),(LAR,"yellow"),(BAS,"yellow"),(PEN[None],"cyan")):
        for u,v in pj(P_,x): d.ellipse([u-8,v-8,u+8,v+8],fill=c)
    for q0 in np.arange(-1,6.1,1):
        p=pt_paroi(q0,-2.6)[0]; nn=_n2(C.gradient(lambda P_:paroi(REL(P_)),p[None],.03))[0]
        for h in (0,.4,.8,1.2): u,v=pj((p+h*nn)[None],x)[0]; d.ellipse([u-4,v-4,u+4,v+4],fill="lime")
        d.text((u+8,v),"%g"%q0,fill="white")
    im.crop((0,500,1171,2300)).resize((780,1200)).save("cale_sil.png")
