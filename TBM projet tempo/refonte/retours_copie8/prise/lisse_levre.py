import re
f="refonte/porte6/src/pieces6_prise.py"; s=open(f,encoding="utf8").read()
def pose(nm,v):
    global s; s,n=re.subn("("+nm+r", \w+ = \([^)]*\), \()[^)]*\)",lambda m:m[1]+", ".join("%.1f"%x for x in v)+")",s,count=1); assert n==1
pose("L_T",[63.5,61.4,60.0,58.3,56.0,54.5,53.0,51.7,50.6,49.9,49.1,48.6,48.0,47.0,45.6,44.5])
pose("G_T",[73,71,67.4,66.3,66.2,65.9,65.4,64.8,64.1,63.2,62.2,61.2,60.2,58.2,56.8,57.8,60])
a="r = _coude((t - T_MIN) / 5.0)"; assert s.count(a)==1; s=s.replace(a,"r = _s(t, T_MIN, T_MIN + 16.0)"); s=re.sub(r"^T_MIN = -23\.5 ","T_MIN = -27.0 ",s,flags=re.M)
open(f,"w",encoding="utf8",newline="\n").write(s)
