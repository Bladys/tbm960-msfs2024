import os,hashlib,time
V="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue2/"
S=V+"paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/"
h=lambda p:hashlib.md5(open(p,'rb').read()).hexdigest()
n=0;d=[]
for m in("Helice","Capot","Moteur","Train","Fuselage"):
    r=S+"attachments/Rays/TBM960_%s/model/"%m
    for f in os.listdir(r):
        if os.path.exists(V+"model/"+f):
            if h(r+f)==h(V+"model/"+f): n+=1
            else: d.append(f)
        else: d.append("absent de model : "+f)
print(n,"identiques",d)
lim=os.path.getmtime(V+"paquet/Packages/rays-aircraft-tbm960-nez/layout.json")
L=[]
for b in(S,V+"paquet/PackageDefinitions/"):
    for x,_,F in os.walk(b):
        for f in F:
            t=os.path.getmtime(os.path.join(x,f))
            if t>lim: L.append((time.strftime('%d %H:%M:%S',time.localtime(t)),f))
print("compile",time.strftime('%d %H:%M:%S',time.localtime(lim)),"sources plus recentes que la compilation:",sorted(L)[:20])
