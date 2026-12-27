import sys,re; sys.path.insert(0,"."); import integre as I
f=I.SRC+"/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/common/config/systems.cfg"
t=open(f,encoding="utf-8").read(); n=I.gardees(t); print(n[n.index("LocalVar.38"):][:420]); print("rejouable", I.gardees(n)==n, "reste identique", len(n)-len(t), n.count("[")==t.count("["))
x=open("../comportements/TBM960_COCKPIT.xml",encoding="utf-8").read(); print(re.subn(r"(?m)^[ \t]*50 \(&gt;L:1:TBM960_TEMP, number\)\n","",x)[1])
