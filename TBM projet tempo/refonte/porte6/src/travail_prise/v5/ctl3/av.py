# $PY run.py ctl3/av.py : memes cadrages que controle_3 (oeil, pincement, zebre, bout haut, ergots), version 4 en haut, version 5 en bas -> ctl3/{oeil,pince,haut,ergot,dehors,dessous}.jpg ; normales de la garniture construite
import os,sys; import pieces6_prise as PR; O="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v5/ctl3/"; C3="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_3/"
os.chdir(O); src=open("ras.py",encoding="utf-8").read(); I={}
for ver,dossier in (("v4",C3),("v5",O)):
    exec(src.replace('open("porte.pkl"','open("%sporte.pkl"'%dossier).replace('open("meca.pkl"','open("%smeca.pkl"'%dossier),globals()); _D.clear(); S=scene(); c,ea,eb,n=np.load("axes.npy"); ea=ea*np.sign(ea[1]); u=(.45,.75,.55); so=(-.3,.75,.55); kw=dict(etiq=globals().get("ETIQ"))
    def pt(x0,z):
        x=PR.XC+x0; q=PR._hermite(PR._lit(np.full(800,x)),np.linspace(0,1,800)); r=PR._repere(PR._lit(np.array([x]))); return q[np.argmin(abs(-(q-r[0])@r[2][0]*25.4-z))]
    r={}; r["oeil"]=[rend(S,OEIL,c,f=2.4,taille=(900,760),soleil=so,**kw),rend(S,OEIL,c,f=2.4,taille=(900,760),soleil=(.5,.35,.8),**kw)]
    P0=pt(-88,38); r["pince"]=[rend(S,OEIL,P0,f=9,taille=(620,560),soleil=so,**kw),rend(S,OEIL,P0,f=9,taille=(620,560),soleil=(.5,.35,.8),**kw),rend(S,OEIL,P0,f=9,taille=(620,560),mode="zebre",**kw)]
    P1=pt(75,34); r["haut"]=[rend(S,OEIL,P1,f=7,taille=(620,560),soleil=so,**kw),rend(S,OEIL,P1,f=7,taille=(620,560),mode="zebre",**kw)]
    e2=c+unit(n*.95-ea*.35)*12; r["ergot"]=[rend(S,e2,c+ea*g*43/25.4,haut=ea,f=9.,taille=(560,620),soleil=unit(n*.5+ea*.7),**kw) for g in (1,-1)]+[rend(S,e2,c,haut=ea,f=2.9,taille=(400,620),soleil=unit(n*.5+ea*.7),**kw)]
    r["dehors"]=[rend(S,c+unit(np.array((.85,-.35,.0)))*20,c,f=1.25,taille=(900,760),soleil=(.8,.35,-.45),**kw)]
    for k,L in r.items():
        w=sum(i.size[0]+6 for i in L); A=I.setdefault(k,Image.new("RGB",(w,2*(L[0].size[1]+6)),"red")); x=0
        for i in L: A.paste(i,(x,0 if ver=="v4" else L[0].size[1]+6)); x+=i.size[0]+6
for k,A in I.items(): A.save(O+k+".jpg",quality=92)
sys.argv=["x"]; exec(open(O+"../nrmc.py",encoding="utf-8").read().split('if __name__')[0],globals())
G=R["PP_GARNITURE_HAUT"]; V,T,TN=G["v"],G["tv"],G["tn"]; m=PR.creux(); m=m[2]+m[3]; g_=cKDTree(m.V); s_=np.array([g_.query(V[T[:,k]])[0] for k in range(3)]).max(0)*25.4<.02
l=lab(V); P=V[T]*25.4; g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); a=np.zeros((l.max()+1,3)); [np.add.at(a,l[T[:,k]],g) for k in range(3)]; a=U(a); d=np.degrees(np.arccos(np.clip((U(TN)*a[l[T]]).sum(2),-1,1))); print("garniture construite : %d triangles ; creux %d (attendu %d), normales livrees / maillage max %.1f deg, >5 : %d ; aire mini %.4f mm2"%(len(T),s_.sum(),len(m.triangles()),d[s_].max(),(d[s_]>5).sum(),np.linalg.norm(g[s_],axis=1).min()/2))
