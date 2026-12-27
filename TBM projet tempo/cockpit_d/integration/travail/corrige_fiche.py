import os,re
f="integre.py"; t=open(f,encoding="utf-8").read()
i=t.index("def fiche(nom, qualite=False):"); j=t.index("def textures():"); 
neuf='''def fiche(nom, qualite=False):
    """Reglage d'une texture pour le compilateur : celui du socle (grains.py), qui distingue les images de grain TBM960_DETAIL_* des cartes ordinaires."""
    import sys
    s = os.path.join(os.path.dirname(ICI), "socle")
    if s not in sys.path: sys.path.append(s)
    import grains; return grains.fiche(nom)


'''
ancien=t[i:j]; t=t[:i]+neuf+t[j:]
a='v = TAILLE_MAX.get(f[:-4], TAILLE_MAX.get(s, 8192))'; assert t.count(a)==1
t=t.replace(a,'v = 8192 if f.startswith("TBM960_DETAIL_") else TAILLE_MAX.get(f[:-4], TAILLE_MAX.get(s, 8192))')
open(f+".neuf","w",encoding="utf-8",newline="\n").write(t); os.replace(f+".neuf",f)
import sys; sys.path.insert(0,"../socle"); import grains
ns={}; exec(ancien,ns)
for s in ("ALBD","NORM","COMP","EMIS"): n="CKP_X_%s.png"%s; print(s, ns["fiche"](n)==grains.fiche(n), grains.fiche("TBM960_DETAIL_CUIR_%s.png"%s) if s!="EMIS" else "")
print(grains.images("CUIR"))
