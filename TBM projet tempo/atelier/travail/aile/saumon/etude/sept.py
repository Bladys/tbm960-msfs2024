# plan de la cloison : decalage le long de l'axe du feu ou les deux arcs coincident ; places utiles au module
import sys, io, contextlib
src=open(sys.argv[2]+"/cinq.py",encoding="utf-8").read(); src=src[:src.rindex('if __name__')]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
x=np.load(sys.argv[2]+"/cinq.npy"); c,P,N,cH=x[:7],x[7:13],x[13:19],x[19:26]; Rn=Rn_(N[3:]); nz=Rn[:,2]
def arcz(cc,W,arc,z): N2=N.copy(); N2[:3]=N[:3]+z*nz; return arc3(cc,W,arc,N2)
for z in (-.4,-.2,0,.1,.2,.3,.4,.5,.6):
    XA,XB=arcz(c,(1920,1280),arcN,z),arcz(cH,WH,H["arc"],z); e_=np.interp(XB[:,1],XA[::-1,1],XA[::-1,2])-XB[:,2]; print("z %.2f"%z,"ecart N/H",np.round(e_,2).tolist(),"eff %.3f"%np.sqrt((e_**2).mean()),"prof N",np.round(prof(XA),2).tolist())
# socle : bords projetes dans N2PD pour les hauteurs 0, .15, .29, .43
an=np.linspace(-90,90,13)
for h in (0,.15,.29,.43):
    D=np.array([(.885-.885*math.cos(rad(a)),.885*math.sin(rad(a)),h) for a in an]); I=(proj(c,D@Rn.T+N[:3],(1920,1280))-[1130,560])*4.5; print("bord du socle h",h,np.round(I).astype(int).tolist())
# vis du dessous : q impose
def vq(cc,px,q0,W=(1920,1280)):
    v=np.linspace(.5,9,341); X=S3(np.full(341,q0),v); Nn=nm(np.full(341,q0),v); vis=((cc[3:6]-X)*Nn).sum(1)>-.02; d=np.linalg.norm(proj(cc,X,W)-px,axis=1); d[~vis]=1e6; k=d.argmin(); return round(float(v[k]),2),round(float(d[k]),1)
for px,q0 in (((335.7,835),231.2),((485.7,864.8),231.2),((537,836.7),234.95),((710.5,857.6),235.0),((710.5,857.6),235.6),((710.5,857.6),236.5),((1030,844),239.2),((1030,844),239.6),((1030,844),240.2),((1243,849),240.5),((1243,849),241.0),((1243,849),241.6)): print("vis",px,"q",q0,"v, ecart px",vq(c,np.array(px),q0))
# fenetre et joint actuels vus dans N : bas gauche
for nom,q,v in (("H",235.13,2.36),("",236.86,2.6),("",235.05,2.4),("",235.45,2.95),("",236.2,3.15),("",236.95,3.1),("",238.5,3.0),("",239.72,3.2),("",235.3,3.5),("",236.2,3.9),("",237.2,3.7)): print("bas gauche",(q,v),np.round(proj(c,S3([q],[v]),(1920,1280))[0],1).tolist(),"H",np.round(proj(cH,S3([q],[v]),WH)[0],1).tolist())
