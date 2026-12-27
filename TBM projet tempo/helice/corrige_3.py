import os,re
def ecrit(p,s,nl):
    with open(p+'.neuf','wb') as f: f.write(s.replace('\n',nl).encode('utf-8'))
    os.replace(p+'.neuf',p)
def lit(p):
    s=open(p,'rb').read().decode('utf-8'); nl='\r\n' if '\r\n' in s else '\n'; return s.replace('\r\n','\n'),nl
p='avion/src/verifier_integration.py'; s,nl=lit(p); a='"or": bool(a) or bool(b)}[t]))'; assert s.count(a)==1; s=s.replace(a,'"or": bool(a) or bool(b), "max": max(a, b), "min": min(a, b)}[t]))'); ecrit(p,s,nl)
p='helice/essai_regime.py'; s,nl=lit(p)
# les variables indexees s'appellent NOM:1 dans le code RPN
a='''    def cle(s, v): return {("A:" + k.replace("_", " ") if not k.startswith("L_") else "L:" + k[2:]): float(x) for k, x in v.items()}'''
b='''    def cle(s, v): return {("L:" + k[2:] if k.startswith("L_") else "A:SIM ON GROUND" if k == "SIM_ON_GROUND" else "A:" + k.replace("_", " ") + ":1"): float(x) for k, x in v.items()}'''
assert s.count(a)==1; s=s.replace(a,b)
for n in ("GENERAL ENG COMBUSTION","TURB ENG N1","GENERAL ENG STARTER ACTIVE","FUELSYSTEM VALVE SWITCH","PROP BETA","GENERAL ENG THROTTLE LEVER POSITION","PROP FEATHER SWITCH","PROP BETA FORCED ACTIVE","PROP BETA FORCED POSITION"):
    s=s.replace('"A:%s"'%n,'"A:%s:1"'%n)
ecrit(p,s,nl)
