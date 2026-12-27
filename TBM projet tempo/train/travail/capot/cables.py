# cables.py : colliers des trois cables du moteur devies vers les nouveaux passages ; fractions qui les laissent a leur place d'origine
import re, numpy as np
exec(open("essai.py",encoding="utf-8").read().split('if __name__')[0])
P=lambda th,R,e: pol(R,th,e)
def pe(x,y,e): return np.array([x,y,-3.66-e])
def fils(f):
    S=open(f,encoding="utf-8").read(); out=[]
    for m in re.finditer(r"^    fil\((\[.*71\.5\)\]), (\.\d+), (\([^)]*\))\)$",S,re.M): out.append((eval(m.group(1)),float(m.group(2)),eval(m.group(3)),m.group(3)))
    return out
A=fils("src0/pieces_moteur.py"); B=fils("src/pieces_moteur.py"); print(len(A),len(B))
for (a,ra,fa,ta),(b,rb,fb,tb) in zip(A,B):
    Sa=allege(souple(a,.40),5.5); Sb=allege(souple(b,.40),5.5); la,lb=longueur(Sa)[-1],longueur(Sb)[-1]; print("L avant %.3f apres %.3f"%(la,lb))
    for f in fa:
        p,t=au_long(Sa,f*la); best=min(np.linspace(0,1,20001),key=lambda g: np.linalg.norm(au_long(Sb,g*lb)[0]-p)); q,_=au_long(Sb,best*lb); q0,_=au_long(Sb,f*lb); print("   f %.2f e %.1f  -> %.4f ecart %.3f (sans correction %.3f)"%(f,-3.66-p[2],best,np.linalg.norm(q-p),np.linalg.norm(q0-p)))
