# la regle de refonte/outils/faces_vues.py (fichier maitre definitif), appliquee a l'ancien modele complet : laisse-t-elle partir des faces qu'un oeil peut voir ? python essai_faces_vues.py y_tout.npz
import sys, subprocess, ast, numpy as np
sys.path[:0]=["H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe","H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe/controle"]
from yeux import *
O="H:/TBM 980/TBM 960/TBM projet tempo/refonte/outils"; src=open(O+"/faces_vues.py",encoding="utf-8").read(); f=next(x for x in ast.parse(src).body if isinstance(x,ast.FunctionDef) and x.name=="points"); exec(compile(ast.Module([f],[]),"points","exec")); X=points()*.0254      # ses points de vue, lus dans son source
z=np.load(sys.argv[1]); vu=z["vu"]>0; R_=modele(REF); r=Scene(R_); a=np.linalg.norm(r.N,axis=1)/2*1e4; trouve=np.zeros(len(vu),bool); t=os.path.join(TMP,"fv_%d"%os.getpid()); print(len(X),"points,",vu.sum(),"faces a retrouver",flush=True)
open(t+".pts","wb").write(np.int32(len(X)).tobytes()+X.astype("<f4").tobytes())
for n1,n2 in ((64,0),(0,1000)):
    for e in ("ferme","ouvert","a50","a25"):
        s=Scene(R_,ETATS[e]); d=(np.where(s.blend,2,0)|np.where(vu&~trouve,4,0)).astype(np.uint8); open(t+".tri","wb").write(np.int32(len(s.X)).tobytes()+s.X.astype("<f4").tobytes()); d.tofile(t+".drap")
        p=subprocess.run([O+"/vus.exe","vus",t+".tri",t+".drap",t+".oct",str(n1),str(n2),"6",t+".pts"],capture_output=True,text=True,encoding="cp850"); assert p.returncode==0,p.stdout+p.stderr
        trouve|=np.fromfile(t+".oct",np.uint8)>0; print(e,n1,n2,p.stdout.strip().split("\n")[-1],flush=True)
for x in (".pts",".tri",".drap",".oct"): os.remove(t+x)
m=vu&~trouve; g=m&(a>=3.87); print("FACES_VUES : %d faces perdues sur %d (%.0f cm2), dont %d trop grandes pour etre rattrapees par la regle des voisines (%.0f cm2)"%(m.sum(),vu.sum(),a[m].sum(),g.sum(),a[g].sum()))
for p in [(.615,.144,-3.737),(.614,.203,-3.752),(.618,.203,-3.722),(.622,.229,-3.722),(.656,.212,-3.726),(.657,.195,-3.733)]: i=np.abs(r.X.mean(1)-p).sum(1).argmin(); print("   trou du pilote",p,"garde" if trouve[i] else "PERDU")
i=np.nonzero(m)[0]; i=i[np.argsort(-a[i]*z["vu"][i])][:15]
for x in i: print("   ",r.node[x],r.X[x].mean(0).round(3).tolist(),"%.1f cm2"%a[x],z["vu"][x])
