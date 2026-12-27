# oe.py <sortie> "dict(...)" : vues de l'oeil du pilote de la source numpy, sans Blender
import sys,os,time,numpy as np; Q="H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/porte/"; sys.dont_write_bytecode=True; sys.path[:0]=[Q+"src6"]
import pieces6_prise as PR, pieces6_porte as PO, peau as K; from PIL import Image; IN=25.4
for a,b in (eval(sys.argv[2]) if len(sys.argv)>2 else {}).items(): assert hasattr(PR,a),a; setattr(PR,a,b)
PR.R0=PR.LARG/2+PR.R_BORD/2; PR.B0=-PR.LARG/2
C3="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_3/"; s=open(C3+"ras.py",encoding="utf-8").read().replace('R=pickle.load(open("porte.pkl","rb")); M=pickle.load(open("meca.pkl","rb"))','R={}; M={}').replace('open("uv_etiq.pkl"','open(C3+"uv_etiq.pkl"'); os.chdir(C3); exec(s)
def obj(m,nom,col): t=m.triangles(); return dict(nom=nom,v=m.V,t=t,n=m.N[t],col=np.tile(col,(len(t),1)),uv=None,tex=False)
t0=time.time(); c=PO.vitre_poignee(); eb=PR.ebrasement(); ext,_=K.decoupe("porte_haut",1.5,PO.COINS); p=PO.panneau_(ext,[c],pas_mm=30,pas_trous=[24]); jo=PO.joint_glace("vitre_porte",12.0,9.2,h=2.3)
print("tri ebrasement",len(eb.triangles()),"panneau",len(p.triangles()),round(time.time()-t0,1),"s")
np.savez(Q+"w/src6.npz",ev=eb.V,et=eb.triangles(),en=eb.N,pv=p.V,pt=p.triangles(),pn=p.N,jv=jo.V,jt=jo.triangles(),jn=jo.N)
sab=(.80,.755,.67); L=[obj(eb,"e",sab),obj(p,"p",sab),obj(jo,"j",(.02,.02,.02))]; O=np.array([.32,.566,-3.62])/.0254
 # ETI
D=PR.etiquette_prise(); PR.dessine(Q+"w/decors"); ETIQ=np.asarray(Image.open(Q+"w/decors/pp_etiquette_prise.png").convert("RGBA")).astype(float)
o,n,x=(np.array(D[k]) for k in ("o","n","x")); y=np.cross(n,x); nx,ny=14,12; g=[(i/nx-.5,j/ny-.5) for j in range(ny+1) for i in range(nx+1)]; Vb=np.array([o+x*a*D["l"]+y*b*D["h"] for a,b in g]); qb,hb=K.vers_carte(Vb); print("ecart etiquette/S mm",round(float(hb.min()),2),round(float(hb.max()),2)); Vb=K.point(qb)+n*(.4/IN); tb=np.array([t for j in range(ny) for i in range(nx) for k in [j*(nx+1)+i] for t in ((k,k+1,k+nx+2),(k,k+nx+2,k+nx+1))])
ub=np.array(g)+.5; L.append(dict(nom="et",v=Vb,t=tb,n=np.tile(n,(len(tb),3,1)),col=np.tile(sab,(len(tb),1)),uv=ub[tb],tex=True)); print("mesures",{k:(np.round(v,1).tolist()) for k,v in PR.mesures().items()})
cc=K.point(PR.contour().a(K.C("vitre_porte").proche(K.C("vitre_porte").a(PR.XC+60))[0]))[0]
I=[rend(L,O,cc,f=1.15,taille=(700,800),soleil=q,ss=2,etiq=ETIQ) for q in ((-.3,.75,.55),(-.6,.3,-.7))]+[rend(L,O,cc,f=1.15,taille=(500,800),mode="zebre",ss=2,etiq=ETIQ)]
o2=cc+np.array([-6,-13,-3.]); I.append(rend(L,o2,cc,f=1.0,taille=(500,800),soleil=(-.5,.1,-.4),ss=2,etiq=ETIQ))
W=Image.new("RGB",(sum(i.size[0]+6 for i in I),800)); x=0
for i in I: W.paste(i,(x,0)); x+=i.size[0]+6
W.save(Q+"w/"+sys.argv[1],quality=92); print(round(time.time()-t0,1),"s")
