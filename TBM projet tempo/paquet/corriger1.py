# Corrections connues avant la relecture : remplace ou s'arrete. usage : corriger1.py <dossier paquet>
import sys,os,re,shutil
R=os.path.join(sys.argv[1],"PackageSources","SimObjects","Airplanes","Rays_TBM960_Nez"); B=os.path.join(os.path.dirname(os.path.abspath(__file__)),"brouillon","cameras")
assert os.path.isdir(R),R
def lit(f): return open(os.path.join(R,f),"rb").read()
def ecrit(f,b): open(os.path.join(R,f),"wb").write(b)
def remplace(f,L):
    b=lit(f); crlf=b"\r\n" in b
    for a,c in L:
        a=a.encode(); c=c.encode()
        if crlf: a=a.replace(b"\n",b"\r\n"); c=c.replace(b"\n",b"\r\n")
        assert b.count(a)==1,(f,b.count(a),a[:80]); b=b.replace(a,c)
    ecrit(f,b); print("corrige",f,len(L))
# 1. cameras et tableau de bord du preset : dernieres versions
for s,d in (("common/config/cameras.cfg",)*2,("presets/Rays/TBM960_Nez/panel/panel.cfg",)*2):
    ecrit(d,open(os.path.join(B,s),"rb").read()); print("remplace",d,len(lit(d)))
# 2. roues sur les bras officiels
remplace("common/config/flight_model.cfg",[
 ("; empattement 9.56 ft et voie 12.71 ft [O PIM 1.2] ; essieu principal a 5.17 m de la reference, mesure a 5 cm pres [E]",
  "; roue avant a 2.275 m et roues principales a 5.190 m de la reference, voie 3.874 m [O PIM 1.2 et 6.4]"),
 ("point.0 = Name:RoueAvant #Properties: 1, -7.40,","point.0 = Name:RoueAvant #Properties: 1, -7.464,"),
 ("point.1 = Name:RoueGauche #Properties: 1, -16.96,","point.1 = Name:RoueGauche #Properties: 1, -17.028,"),
 ("point.2 = Name:RoueDroite #Properties: 1, -16.96,","point.2 = Name:RoueDroite #Properties: 1, -17.028,")])
# 3. commentaire faux sur CircuitTrain
remplace("common/config/systems.cfg",[("; Les noms servent de references : flight_model.cfg reprend CircuitPompeCarburant, CircuitVolets et CircuitTrain",
  "; Les noms servent de references : flight_model.cfg reprend CircuitPompeCarburant et CircuitVolets ; CircuitTrain n'est lu par aucun autre fichier")])
# 4. versions : la documentation demande des nombres superieurs a 0
n=0
for d,_,F in os.walk(R):
    for f in F:
        if not f.endswith(".cfg"): continue
        p=os.path.relpath(os.path.join(d,f),R); b=lit(p); m=re.search(rb"(?im)^\[version\][^\r\n]*\r?\n(?:(?!\[)[^\r\n]*\r?\n)*?minor[ \t]*=[ \t]*(0)(?=[\s;])",b)
        if m:
            b=b[:m.start(1)]+b"1"+b[m.end(1):]; b=b.replace(b"; comme dans les exemples de la documentation [D]",b"; la documentation demande un nombre superieur a 0 [D]"); ecrit(p,b); n+=1
print("minor passe a 1 :",n)
