import sys, io, contextlib
src=open(sys.argv[2]+"/cinq.py",encoding="utf-8").read(); src=src[:src.rindex('if __name__')]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
x=np.load(sys.argv[2]+"/cinq.npy"); c,P,N,cH=x[:7],x[7:13],x[13:19],x[19:26]; Rn=Rn_(N[3:]); 
def v_a(q,a,face):
    s=np.linspace(0,1,321)*(-17 if face=="h" else 17); q=np.atleast_1d(np.asarray(q,float)); a=np.broadcast_to(np.asarray(a,float),q.shape); A=pt(q[:,None],s[None])[...,2]; return np.array([np.interp(-x_,-r[r.argmax():],s[r.argmax():]) for r,x_ in zip(A,a)])
a_bas=lambda q: np.interp(q,[230.7,235.5,238.0,239.2,240.2,240.9],[-139.0,-139.05,-139.9,-140.8,-142.3,-142.6])
q=np.array([234.5,235.5,237,238,239,239.6,240.0,240.4,240.8,241.2,241.6]); print("bas arriere",np.c_[q,v_a(q,a_bas(q),"b")].round(2).tolist()); print("dessus a -138.35",np.c_[q,v_a(q,-138.35,"h")].round(2).tolist())
print("dessus a -142.1",v_a(np.array([240.2,240.65,241.0]),-142.1,"h").round(2),"a -138.6",v_a(np.array([235.0,239.6,240.0,240.4]),-138.7,"h").round(2))
# arcs dans le plan z=.03, coordonnees (hauteur, avant)
o=N[:3]+.03*Rn[:,2]
for cc,W,arc in ((c,(1920,1280),arcN),(cH,WH,H["arc"])):
    N2=N.copy(); N2[:3]=o; X=arc3(cc,W,arc,N2); print("arc",np.c_[(X-o)@Rn[:,1],-(X-o)@Rn[:,0]].round(2).tolist())
# section de la peau par ce plan
v=np.r_[np.linspace(-8.5,-2,9),np.linspace(-1.6,1.6,13),np.linspace(2,8.5,9)]; q=np.full(len(v),241.5)
for _ in range(15): q=q-(pt(q,v,-.115)-o)@Rn[:,2]
X=pt(q,v,-.115)-o; print("peau -.115",np.c_[X@Rn[:,1],-X@Rn[:,0]].round(2).tolist())
print("Rn",np.round(Rn,5).tolist(),"o",np.round(N[:3],4).tolist(),"P",np.round(P,5).tolist()); print("LE x 242.15 :",pt(np.array([242.,242.3]),np.array([0.,0.])).round(2).tolist())
