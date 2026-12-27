from v28 import *
pj,C,c=vue("28kembv")
def ray28(u,v):
    q=V_["28kembv"]; k=1172/q["w"]; R=np.array(c["R"]); d=R.T@np.array([(u/k+q["x0"]-c["c"][0])/c["f"],(v/k+q["y0"]-c["c"][1])/c["f"],1.0]); return C,d/np.linalg.norm(d)
def plan28(u,v,a): o,d=ray28(u,v); return np.round(o+d*(a-o[2])/d[2],2).tolist()
print("camera",np.round(C,1))
A1=[(143,512),(150,494),(165,474),(185,459),(210,452),(237,448)]; A2=[(193,502),(212,491),(232,486),(257,486),(278,497),(298,514)]; B3=[(270,452),(300,482),(332,515)]
for a in (-60,-63,-66,-70,-75):
    print("a",a,"arc1",[tuple(plan28(u,v,a)[:2]) for u,v in A1],"arc2",[tuple(plan28(u,v,a)[:2]) for u,v in A2],"bord",[tuple(plan28(u,v,a)[:2]) for u,v in B3])
o=np.array(K.VERIN_AR); A=np.array(K.AXE_VERIN); u=(A-o)/np.linalg.norm(A-o); E=2*K.R_VERIN/2.95
for z in (0,3,6,9,12,14,15,16,17,18,19): p=o+u*z*E; print("axe du corps z",z,np.round(p,2),"px",np.round(pj(p)[0]),"dessus px",np.round(pj(p+np.array([0,1.45,0]))[0]))
print("graisseur 28 (121,511) au plan x de l'oeil de tige a",A[0],"; oeil px",np.round(pj(A)[0]),"dessus de la couronne",np.round(pj(A+np.array([0,1.28,0]))[0]))
