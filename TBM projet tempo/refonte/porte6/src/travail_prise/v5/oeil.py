# $PY run.py oeil.py <sortie.jpg> [reglages dict] [lod] : vues rapides depuis l'oeil du pilote, sans construire la porte (ebrasement du module + joint de glace), normales du maillage livre
import sys,os,time; import numpy as np, pieces6_prise as PR, pieces6_porte as PO, peau as K
V5="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v5/"; C3="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_3/"
out=sys.argv[1]; reg=eval(sys.argv[2]) if len(sys.argv)>2 else {}
for a,b in reg.items(): assert hasattr(PR,a),a; setattr(PR,a,b)
for k in (0,1):
    n=PR.NAPPE[k]
    if n: F=list(PR.FONDU); F[3*k]=PR.XC+n[0]+(8 if k else -8); PR.FONDU=tuple(F)
os.chdir(C3); s=open("ras.py",encoding="utf-8").read(); s=s.replace('R=pickle.load(open("porte.pkl","rb")); M=pickle.load(open("meca.pkl","rb"))','R={}; M={}'); exec(s); os.chdir(V5)
def obj(m,nom,col): t=m.triangles(); return dict(nom=nom,v=m.V,t=t,n=m.N[t],col=np.tile(col,(len(t),1)),uv=None,tex=False)
m=PR.ebrasement(); j=PO.joint_glace("vitre_porte",12.0,9.2,h=2.3); L=[obj(m,"e",(.80,.755,.67)),obj(j,"j",(.02,.02,.02))]
if hasattr(PO,"appui_pattes") and 0: pass
def pt(x0,z):
    x=PR.XC+x0; v=np.linspace(0,4,800); S=PR._hermite(PR._lit(np.full(800,x)),np.linspace(0,1,800)); r=PR._repere(PR._lit(np.array([x]))); zz=-(S-r[0])@r[2][0]*25.4; return S[np.argmin(abs(zz-z))]
c=np.load(C3+"axes.npy")[0]; so=(-.3,.75,.55); I=[]
for cib,f,ta in ((c,2.4,(700,620)),(pt(-88,38),8,(620,620)),(pt(-88,38),8,(620,620)),(pt(75,34),8,(620,620)),(pt(75,34),8,(620,620))): I.append(rend(L,OEIL,cib,f=f,taille=ta,soleil=so,mode="zebre" if len(I) in (2,4) else "ombre",ss=2))
im=Image.new("RGB",(sum(i.size[0]+6 for i in I),620)); x=0
for i in I: im.paste(i,(x,0)); x+=i.size[0]+6
im.save(out,quality=92); print(out,"tri",len(m.triangles()))
