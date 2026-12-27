# feu de position : rotation libre
import sys, io, contextlib
src=open(sys.argv[2]+"/pose4.py",encoding="utf-8").read(); src=src[:src.index("for nom,sg,m in")]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
# points de l'image deja releves (nav), noms : vh vb onglet t1h t4h t1 t4 t1b t4b p1h p1b s1h s1b s3h s3b
def aff(nom,p):
    R,o=poseN(p); e_=proj(c2,Ln@R.T+o,WN)-In; print("%-12s"%nom,o,"rot xya %.1f %.1f %.1f"%tuple(np.degrees(p[3:])),"eff %.1f px"%np.sqrt((e_**2).mean()),"marge %.2f"%prof(pts@R.T+o).max()); print("     ",{k:tuple(np.round(v,1)) for k,v in zip(cles,e_)})
for sig in (4,12,40):
    f=lambda p: np.r_[((proj(c2,Ln@poseN(p)[0].T+p[:3],WN)-In)/1.5).ravel(),p[3:]/rad(sig),(p[0]-241.09)/.1]
    s=least_squares(f,np.array([241.09,4.37,-138.65,0,0,0]),x_scale=[1,1,1,.05,.05,.05]); aff("prior %d"%sig,s.x)
# hauteur du bloc : et si le socle etait moins en avant du plan
for sig in (12,):
    for x in (240.6,241.6):
        f=lambda p: np.r_[((proj(c2,Ln@poseN(p)[0].T+p[:3],WN)-In)/1.5).ravel(),p[3:]/rad(sig),(p[0]-x)/.05]
        s=least_squares(f,np.array([x,4.37,-138.65,0,0,0]),x_scale=[1,1,1,.05,.05,.05]); aff("x %.1f"%x,s.x)
