# bossages et cylindre a section en D, lus avec la camera calee (unite D = 1). al : rotation des bossages autour de l'axe, de X (dans le plan de l'oeil arriere) vers Y (vers l'observateur)
import sys, json, math
sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/verin/outils")
from cale_hl import *
J=json.load(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/verin/cale_hl.json")); cam=np.array(J["cam"]); p=J["p"]
def pa(al,*X): X=np.atleast_2d(np.array(X,float)); c,s=math.cos(al),math.sin(al); return proj(cam,np.stack([X[:,0]*c-X[:,1]*s,X[:,0]*s+X[:,1]*c,X[:,2]],1))
def fit(f,x0,lo,hi,nom):
    s=least_squares(f,x0,bounds=(lo,hi),x_scale=1.0); print(nom,np.round(s.x,3),"eqm %.2f px"%math.sqrt((s.fun**2).mean()),np.round(s.fun,1).tolist()); return s.x
sf=lambda y: math.sqrt(max(.25-y*y,1e-6))
def f1(v):
    h,b,z1,z2,al=v; T=[(h,b,z1),(sf(b),b,z1),(h,b,z2),(sf(b),b,z2)]; O=[(578,292),(578,312),(628,312),(628,333)]; return (pa(al,*T)-np.array(O,float)).ravel()
B=fit(f1,[.56,.22,1.0,1.4,.4],[.4,-.1,.5,.9,-.2],[.8,.48,1.6,2.0,1.3],"bossage arriere  h, y proche, z1, z2, al")
def f2(v):
    h,b,c,z1,z2,al=v; T=[(h,b,z1),(sf(b),b,z1),(h,b,z2),(sf(b),b,z2),(h,c,z1),(h,c,z2)]; O=[(1104.5,493),(1104.5,513),(1163,516.5),(1163,536.5),(1162.5,469),(1222.5,490.5)]; return (pa(al,*T)-np.array(O,float)).ravel()
C=fit(f2,[.56,.25,-.25,5.2,5.6,.4],[.4,-.1,-.6,4.8,5.2,-.2],[.8,.48,.1,6.0,6.6,1.3],"plateau avant  h, y proche, y loin, z1, z2, al")
def f3(v):
    xc,yc,r,zf,zr,m,m2,al=v; w=math.sqrt(max(r*r-m*m,1e-6)); w2=math.sqrt(max(r*r-m2*m2,1e-6)); F=rond(zf,r,(xc,yc,0)); F=F[F[:,0]<xc+m2]; G=rond(zr,r,(xc,yc,0)); G=G[G[:,0]<xc+m]; a,b=pa(al,*F),pa(al,*G)
    q=pa(al,(xc+m2,yc+w2,zf),(xc+m2,yc-w2,zf),(xc+m,yc+w,zr),(xc+m,yc-w,zr)); return np.r_[a[:,0].min()-708.5,a[:,0].max()-774,b[:,0].min()-580,(q-np.array([(720,263),(761,248),(593,212),(622,202)],float)).ravel(),yc*20]
fit(f3,[.8,0,.21,1.6,.7,.16,.14,.4],[.5,-.4,.1,.8,.1,.02,.02,-.2],[1.4,.4,.4,2.4,1.5,.35,.35,1.3],"cylindre xc, yc, r, zf, zr, meplat, meplat avant, al")
for al in (B[4],C[5]):
    s=least_squares(lambda v:(pa(al,(sf(v[0]),v[0],v[1]))-np.array([[709,317.]])).ravel(),[.05,1.6],bounds=([-.45,.8],[.45,2.4])); s2=least_squares(lambda v:(pa(al,(sf(v[0]),v[0],v[1]))-np.array([[744,329.5]])).ravel(),[-.1,1.6],bounds=([-.45,.8],[.45,2.4])); print("ame au pied al %.2f : proche y %.3f z %.3f (%.1f) | loin y %.3f z %.3f (%.1f)"%(al,*s.x,abs(s.fun).max(),*s2.x,abs(s2.fun).max()))
print("bouchon : base (1222.5,491), bout (1238,506)"); al=C[5]
for y in (C[2],C[2]+.06,C[2]+.12):
    s=least_squares(lambda v:(pa(al,(v[0],y,v[1]))-np.array([[1236.,506.]])).ravel(),[.5,6.0]); print("   bout avec y=%.3f : x %.3f z %.3f"%(y,*s.x))
