import sys,html,re,os,math
ICI=os.path.dirname(os.path.abspath(__file__)); neuf="neuf" in sys.argv
src=open(ICI+"/source.py",encoding="utf-8").read(); A="exp(-dt / (95 if L_VENTIL_T <= 0 else 12))"; B="exp(-dt / ((95 if L_VENTIL_T <= 0 else 12) if L_SYS_ITT_LENT > 60 else (1500 if L_VENTIL_T <= 0 else 120)))"; assert src.count(A)==1
if neuf: src=src.replace(A,B)
import types; m=types.ModuleType("source"); m.__file__=ICI+"/source.py"; exec(compile(src,"source","exec"),m.__dict__); sys.modules["source"]=m
sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/poste/outils"); sys.path.insert(0,ICI)
for f in ("scenarios",): 
    t=open(ICI+"/%s.py"%f,encoding="utf-8").read(); s=types.ModuleType(f); exec(compile(t.split('if __name__')[0].split("\ndef verifie")[0],f,"exec"),s.__dict__)
Av=s.Avion; print("NEUF" if neuf else "AVANT")
def depart(a):
    a.arret=0;a.hist=[];a.J=[];a.demar=1;t=a.t
    ok=a.jusqua(lambda x:x.m["L_FADEC_ETAT"]==4); return ok,max(h[4] for h in a.hist),a.t-t
a=Av(); a.va(2); print("depart froid",depart(a)); a.va(60); print("ralenti",round(a.m["L_ITT_C"],1)); a.vanne=0;a.arret=1; t=a.t; L=[]
for q in (10,30,60,120,300,600,1200,1800,3600): a.va(q-(a.t-t)); L.append((q,round(a.m["L_ITT_C"])))
print("apres arret (s, C)",L)
b=Av(); b.va(2); depart(b); b.va(60); b.vanne=0;b.arret=1;b.va(300); print("avant second depart, 5 min",round(b.m["L_ITT_C"])); print("second depart",depart(b))
