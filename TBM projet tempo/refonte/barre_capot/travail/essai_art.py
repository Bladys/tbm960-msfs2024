import sys,json,numpy as np,ast
Z='H:/TBM 980/TBM 960/TBM projet tempo/refonte/barre_capot/'; sys.path.insert(0,Z+'outils'); import sans_blender; sys.path.insert(0,Z+'travail/neuf'); sys.modules.pop('pieces_capot'); import pieces_capot as P, articulations as AR
D={}
for c in (1,-1):
    T=P._tirant(c); t=dict(pivot=list(map(float,T['q'])),axe=list(map(float,T['ax'])),angle=T['ang'],longueur=T['L'],direction=list(map(float,T['d0'])),course=float(T['course']),**T['temps']); pal,t['palettes']=P.palettes(c)
    D[str(c)]=dict(point=list(map(float,P.charniere(c)[0])),axe=list(map(float,P.charniere(c)[1])),angle=P.OUVERTURE_PORTE,tirant=t)
A=AR.liste(json.dumps(D)); print(AR.__file__,list(A)); VB=np.array(AR.VB)
def W(n,i,X):
    M=np.eye(4); 
    while n: d=A[n]; R=np.array(d['repos']); M=R@np.array(AR.mouvement(d,i))@np.linalg.inv(R)@M; n=d['parent']
    Y=(X@VB.T)*AR.IN; Y=np.c_[Y,np.ones(len(Y))]@M.T; return Y[:,:3]/AR.IN@VB
for c,k in ((1,'G'),(-1,'D')):
    for n,p in P.palettes(c)[0]:
        V=np.asarray(p.v); b=V[np.argmax(np.linalg.norm(V-D[str(c)]['tirant']['palettes'][n]['point'],axis=1))][None]
        print(n,k,'repos ecart',abs(W(n+'_'+k,0,V)-V).max().round(9),'bout :',[(i,W(n+'_'+k,i,b).round(1)[0].tolist()) for i in (0,4,8,40,100)])
