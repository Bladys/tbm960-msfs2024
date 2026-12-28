import re,sys
A="cockpit_d/integration/final/projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/common/config/flight_model.cfg"; Es="cockpit_d/integration/final/essai/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Cockpit/common/config/flight_model.cfg"; B="D:/addon msfs v2/aiplane/bksq-aircraft-tbm850/SimObjects/Airplanes/bksq-aircraft-tbm850/flight_model.cfg"
def lit(f):
    s="";R={}
    for l in open(f,encoding="utf-8-sig",errors="replace"):
        l=re.split(r"\s;|;",l,1)[0].strip()
        if l.startswith("["): s=l.strip("[]").upper(); continue
        if "=" in l: k,v=l.split("=",1); R[(s,k.strip().lower())]=v.strip()
    return R
a,b=lit(A),lit(B); print("N = Es :",open(A,"rb").read()==open(Es,"rb").read(),[k for k in a if a[k]!=lit(Es).get(k)][:5])
S=("AERODYNAMICS","FLIGHT_TUNING","WEIGHT_AND_BALANCE","CONTACT_POINTS_")
for k in sorted(set(a)|set(b)):
    if k[0] in ("AERODYNAMICS","FLIGHT_TUNING") or (k[0]=="WEIGHT_AND_BALANCE" and ("moi" in k[1] or k[1] in("empty_weight","max_gross_weight","reference_datum_position","empty_weight_cg_position"))) or (k[0]=="AIRPLANE_GEOMETRY" and re.search("ail|rudd|vtail|wing_|fin_|htail|elev|compute|cfd|spoiler|yaw|wash|dihed|sweep|limit|pos_apex|fuselage",k[1])) or re.search("cfd|INTERACTIVE",k[0]+k[1],re.I):
        print("%-14s %-44s %-46s | %s"%(k[0][:14],k[1][:44],a.get(k,"-")[:46],b.get(k,"-")[:60]))
