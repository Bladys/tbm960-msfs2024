import pickle,sys,numpy as np
sys.dont_write_bytecode=True; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src"); import peau as K
D=T+"refonte/porte6/src/travail_prise/v4/c2/"; tp=pickle.load(open(D+"topo.pkl","rb")); R=pickle.load(open(D+"rep.pkl","rb")); A=pickle.load(open(D+"neuf.pkl","rb"))["PP_GARNITURE_HAUT"]; S=pickle.load(open(D+"ids.pkl","rb"))[2]
v=A["v"]; V=np.stack([v[:,0],v[:,2],-v[:,1]],1)/.0254; c0,ax=R["c0"],R["ax"]; C,fn,ar=tp["C"],tp["fn"],tp["area"]; L=[]
for (a,b),l in tp["E"].items():
    if len(l)!=2: continue
    f,g=l[0][0],l[1][0]
    if C[f]!=S or C[g]!=S or min(ar[f],ar[g])<1e-9: continue
    m=(V[a]+V[b])/2
    if np.linalg.norm(m-c0)*25.4<150: L.append((np.degrees(np.arccos(np.clip(fn[f]@fn[g],-1,1))),(m-c0)@ax*25.4,m,ar[f]*1e6,ar[g]*1e6))
L.sort(key=lambda x:-x[0])
for x in L[:12]: print("%.1f deg s=%.0f prof %.1f aires %.2f %.2f"%(x[0],x[1],-K.vers_carte(x[2][None])[1][0],x[3],x[4]))
print("aretes",len(L),"> 8 deg",sum(x[0]>8 for x in L))
G=[x for x in L if K.vers_carte(x[2][None])[1][0]<-10]; print("a plus de 10 mm sous la face :",len(G),"max %.1f"%G[0][0],"> 8 deg",sum(x[0]>8 for x in G),[("%.0f"%x[0],"s %.0f"%x[1],"p %.0f"%-K.vers_carte(x[2][None])[1][0]) for x in G[:8]])
