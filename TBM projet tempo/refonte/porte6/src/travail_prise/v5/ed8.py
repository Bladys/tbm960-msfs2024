import re
f="src/pieces6_prise.py"; s=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
def c(nom,val):
    global s; s,k=re.subn(r"(?m)^%s = .*?(?=\s+#|$)"%re.escape(nom),lambda m:nom+" = "+val,s); assert k==1,(nom,k)
c("T_BORD, Z_BORD","-8.7, 21.0"); r("L1, L5, FACE, FACETTE, RAMPE = 10.0, 17.0, math.radians(1),","L1, L5, FACE, FACETTE, RAMPE = 12.0, 17.0, math.radians(8),")
c("NAPPE","((-165.0, -46.0), None)"); c("RAIDE",".3"); c("TENSION","40.0"); c("PIED","(1.4, 1.0)"); c("CHARGE","((3.0, -95.0, 28.0, .8, .16), None)"); c("FONDU","(XC - 165.0 - 8, 0, 0, XB + HAUT_[1] + 2)")
open(f,"w",encoding="utf-8",newline="\n").write(s)
