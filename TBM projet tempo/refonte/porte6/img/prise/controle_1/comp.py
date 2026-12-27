exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_1/commun.py").read())
G=pickle.load(open(C+"geo.pkl","rb")); o=G["gele_pieces6_porte/PP_GARNITURE_HAUT"]; V,Tt=o["V"],o["T"]
par=list(range(len(V)))
def f(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
for a,b,c in Tt.tolist():
    for x,y in ((a,b),(b,c)):
        rx,ry=f(x),f(y)
        if rx!=ry: par[rx]=ry
root=np.array([f(i) for i in range(len(V))])
cr=np.array([22.4,20.2,-129.4])
for r in np.unique(root):
    g=np.flatnonzero(root==r); Q=V[g]
    d=np.linalg.norm(Q-cr,axis=1).min()
    if d<3: print(r,len(g),"tris",int((root[Tt[:,0]]==r).sum()),"min",Q.min(0).round(2),"max",Q.max(0).round(2),"dist",d.round(2))
np.save(C+"root.npy",root)
