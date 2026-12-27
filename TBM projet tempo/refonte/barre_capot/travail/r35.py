# ecrit r35.txt : retire _dense (les UV sont remises a l'echelle par rangement_moteur.range_moteur, la densite se donne par piece dans construire_moteur.py)
import re
S="H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/pieces_capot.py"; t=open(S,"rb").read().decode("utf-8").replace("\r\n","\n"); L=t.split("\n"); out=[]
i=next(k for k,l in enumerate(L) if l.startswith("def _dense(")); j=i+1
while L[j].strip()=="" or L[j].startswith("    "): j+=1
bloc="\n".join(L[i:j]); out.append((bloc.rstrip("\n")+"\n\n\n"+L[j], L[j]))
def ote(l):
    while "_dense(" in l:
        a=l.index("_dense("); k=a+7; n=1
        while n: n+= {"(":1,")":-1}.get(l[k],0); k+=1
        dedans=l[a+7:k-1]; m=0; coupe=None
        for q,ch in enumerate(dedans):
            m+= {"(":1,"[":1,")":-1,"]":-1}.get(ch,0)
            if ch=="," and m==0: coupe=q
        if coupe is not None: dedans=dedans[:coupe]
        # une somme passee a _dense garde ses parentheses seulement si besoin : p + (a + b) vaut p + a + b
        l=l[:a]+dedans+l[k:]
    return l
for l in L[j:]:
    if "_dense(" in l: out.append((l, ote(l)))
open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/barre_capot/travail/r35.txt","w",encoding="utf-8",newline="\n").write("\n".join("<<<<\n%s\n====\n%s\n>>>>"%x for x in out)+"\n")
for a,b in out: print("-",a[:230].replace("\n","|")); print("+",b[:230].replace("\n","|"))
