exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_1/commun.py").read())
D=pickle.load(open(C+"creux.pkl","rb")); cen,Mc,Ng=D["c"],D["M"],D["Ng"]; mm=1/IN
P0,t_,Wd,M=repere(414.0); Wd=Wd*np.sign(Wd@(cen-P0))
EYE=np.array([.32,.566,-3.62])/.0254
exec(open(W_+"src/travail_prise/cameras.py").read()); VUESc=dict(VUES); exec(open(W_+"img/prise/ma_verif/cam.py").read()); VUESc["f"]=VUES["f"]; VUESc["g"]=VUES["g"]
def ferme(E,t):  # oeil fixe -> repere porte fermee : inverse de ouvre
    R=np.array([K.ouvre(np.array([p],float),t)[0] for p in ((0,0,0),(1,0,0),(0,1,0),(0,0,1))]); A=(R[1:]-R[0]).T; return np.linalg.solve(A,np.asarray(E,float)-R[0])
CAM=dict(pilote=EYE,cabine=cen+u(Mc)*700*mm,ouverte=cen+u(Mc+np.array([0,.25,-.55]))*850*mm,ouverte_bas=cen+u(Mc+np.array([0,-.55,-.4]))*800*mm)
CAM["c"]=np.array(VUESc["c"][1]); 
for k in "dfg": CAM[k]=ferme(VUESc[k][1],.55)
for t in (.25,.55,1.0): CAM["pilote%.0f"%(t*100)]=ferme(EYE,t)
DEH=dict(face=cen+u(Ng)*600*mm,a=np.array(VUESc["a"][1]),b=np.array(VUESc["b"][1]))
if __name__=="__main__":
    print("P0",P0,"t",t_,"Wd",Wd,"M",M,"Ng",Ng, "Ng.Wd %.3f Ng.M %.3f"%(Ng@Wd,Ng@M))
    for n,E in {**CAM,**DEH}.items():
        for x in (364,414,464):
            P,t,W,Mm=repere(x); d=P-E; d=d/np.linalg.norm(d); dz=-(d@Mm); print("%-12s x %d  dw/dz %.2f  dt/dz %.2f (dz %.2f)"%(n,x,(d@W)/dz,(d@t)/dz,dz))
