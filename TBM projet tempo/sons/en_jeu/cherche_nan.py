# -*- coding: utf-8 -*-
"""Lit dans le jeu toutes les grandeurs que le moteur sonore recoit et signale celles qui ne sont pas des nombres."""
import re,subprocess,math,os
L=[l for l in open("sons/doc/rtpc-and-simulation-variables.txt",encoding="utf-8") if l.startswith("SIMVAR_") and l.count("|")>=2]
U={"boolean":"Bool","bool":"Bool","percent":"Percent","percent over 100":"Percent Over 100","rpm":"RPM","degrees":"Degrees","knots":"Knots","knot":"Knots","rankine":"Rankine","radians":"Radians","volts":"Volts","pounds":"Pounds","ratio":"Ratio","gforce":"GForce"}
N=[]
for l in L:
    c=[x.strip() for x in l.split("|")]
    nom=c[1].replace("_"," "); u=c[2].lower()
    un="number"
    for k,v in U.items():
        if u.startswith(k): un=v
    if "feet (ft) per second squared" in u: un="feet per second squared"
    elif "feet (ft) per second" in u: un="feet per second"
    elif u.startswith("feet"): un="feet"
    elif "inhg" in u: un="inHg"
    elif "psi" in u: un="psi"
    elif "pounds per hour" in u: un="pounds per hour"
    elif "position" in u: un="position"
    ind=[""]
    if re.match(r"(GENERAL|TURB|RECIP|ENG|PROP) ",nom): ind=[":1"]
    if nom in("WHEEL RPM","GEAR ANIMATION POSITION"): ind=[":0",":1",":2"]
    if nom=="SIM ON GROUND": un="Bool"
    if nom=="SURFACE TYPE": un="Enum"
    for i in ind: N.append(nom+i+";"+un)
plus=["INTERACTIVE POINT OPEN:%d;Percent Over 100"%i for i in range(5)]+["EXIT OPEN:%d;Percent Over 100"%i for i in range(5)]+["INTERACTIVE POINT TYPE:%d;Enum"%i for i in range(5)]+["CG PERCENT;Percent","CG FEET;Feet","EMPTY WEIGHT;Pounds","TOTAL WEIGHT;Pounds","WING SPAN;Feet","STATIC CG TO GROUND;Feet","STATIC PITCH;Degrees","AMBIENT PRESSURE;inHg","AMBIENT TEMPERATURE;celsius","AMBIENT DENSITY;slugs per cubic feet","AMBIENT VISIBILITY;meters","AMBIENT IN CLOUD;Bool","AIRCRAFT WIND X;Knots","AIRCRAFT WIND Y;Knots","AIRCRAFT WIND Z;Knots","MACH;Mach","DYNAMIC PRESSURE;psf","STALL ALPHA;Degrees","G FORCE;GForce","PRESSURIZATION CABIN ALTITUDE;Feet","PRESSURIZATION CABIN ALTITUDE RATE;Feet per second","PRESSURIZATION PRESSURE DIFFERENTIAL;psf","CAMERA STATE;Enum","CAMERA SUBSTATE;Enum","CAMERA VIEW TYPE AND INDEX:0;Enum","CAMERA VIEW TYPE AND INDEX:1;Enum","SOUND;Bool","STRUCTURAL ICE PCT;Percent","PITOT ICE PCT;Percent","AMBIENT WIND X;Knots","AMBIENT WIND Y;Knots","AMBIENT WIND Z;Knots","TOTAL VELOCITY;Knots","STRUCT AMBIENT WIND;number","SEMIBODY LOADFACTOR Y;number","SEMIBODY LOADFACTOR YDOT;per second","RELATIVE WIND VELOCITY BODY X;Knots","RELATIVE WIND VELOCITY BODY Y;Knots","RELATIVE WIND VELOCITY BODY Z;Knots","ENG VIBRATION:1;number","PROP THRUST:1;Pounds","PROP ROTATION ANGLE:1;Radians","PROP BLADE ANGLE:1;Radians","ENG TORQUE:1;Foot pounds","SURFACE CONDITION;Enum","SURFACE RELATIVE GROUND SPEED;Knots","WATER RUDDER HANDLE POSITION;Percent"]
N=list(dict.fromkeys(N+plus))
mauvais=[]; tout={}
for i in range(0,len(N),24):
    r=subprocess.run([os.path.abspath("enregistreur/Var.exe"),"lire"]+N[i:i+24],cwd="enregistreur",capture_output=True,text=True,encoding="utf-8",errors="replace")
    for l in r.stdout.splitlines():
        if " = " in l:
            k,v=l.rsplit(" = ",1); tout[k]=v
            try: f=float(v.replace(",","."))
            except ValueError: f=None
            if f is None or math.isnan(f) or math.isinf(f) or abs(f)>1e7: mauvais.append((k,v))
print(len(tout),"grandeurs lues sur",len(N)); print("SUSPECTES :"); [print("  ",k,"=",v) for k,v in mauvais]
open("sons/en_jeu/grandeurs_960.txt","w",encoding="utf-8").write("\n".join("%s = %s"%x for x in tout.items()))
