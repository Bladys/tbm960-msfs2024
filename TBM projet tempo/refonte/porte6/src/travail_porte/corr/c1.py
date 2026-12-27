from com import *
print([n for n in getattr(K,"COURBES",{})] if hasattr(K,"COURBES") else [n for n in dir(K) if n.isupper()])
D=pickle.load(open(C+"mailles.pkl","rb"))
for n in ("PP_JOINT_GLACE","PP6_JOINT_GLACE_D"):
    V=D[n][0]
    for a in (-130,-135,-139): 
        k=abs(V[:,2]-a)<1.2; print(n,a,"y",V[k,1].min().round(2),V[k,1].max().round(2),"x en haut",V[k][V[k,1].argmax()].round(2))
