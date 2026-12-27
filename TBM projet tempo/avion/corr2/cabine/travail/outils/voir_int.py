import sys,os
S=sys.argv[sys.argv.index("--")+1]; sys.argv.remove(S); f=S+"/voir_fus.py"; t=open(f,encoding="utf-8").read()
a='float(Q.get("large", 8)))'; assert t.count(a)>=1; t=t.replace(a,'float(Q.get("large", 8)), focale=float(Q.get("focale", 85)))'); g=dict(__name__="__main__",__file__=f); exec(compile(t,f,"exec"),g)
