# Rapproche les cercles de la figure 7.9.3 et les gravures ; ecrit les positions relatives
import sys, json, re
D=sys.argv[1]
L=[l.split(None,5) for l in open(D+"/_formes803.txt",encoding="utf-8")]
petits=[(float(a[0]),float(a[1])) for a in L if a[4]=="rond" and abs(float(a[2])-10.4)<.2]
grands=[(float(a[0]),float(a[1])) for a in L if a[4]=="rond" and abs(float(a[2])-14.6)<.2]
rangs=[
 ("Bandeau",140,["ESS. BUS TIE (interrupteur)"][:0]+["AP SERVOS","FLAPS","AIL TRIM","RUD TRIM","LDG GEAR",""]),
 ("R1",200.7,["ESS BUS 1","PFD 1","COM 1","GPS/NAV 1","ADC 1","ENGINE AIRFRAME 1","ENGINE AIRFRAME 2","FUEL GAGE 1","FUEL GAGE 2","FADEC CH.A"]),
 ("R2",240,["ESS BUS 2","PASS MASKS","STBY INSTR","AUDIO","TOUCH CTRL 1","XPDR 1","AHRS 1","LDG SIG","CPCS PWR1","CAB BLEED"]),
 ("R3",287.5,["AP CTRL","PFD 2","COM 2","GPS/NAV 2","ADC 2","XPDR 2","VDL","","","IGNITION"]),
 ("R4",323.7,["AIRFRAME DE ICE","INERT DE ICE","R WS DE ICE","PITOT L","TOUCH CTRL 2","STORM","AHRS 2","STROBE LIGHT","SHAKER","HOME SAFE"]),
 ("R5",369,["ICE DETEC","PROP DE ICE","ICE LIGHT","FLAPS SIG","AIR COND","CPCS PWR2","A/C COMP","NAV/RECOG LIGHT","CABIN DOORS","FADEC CH.B"]),
 ("R6",406,["MFD","CABIN","PANEL LIGHT","TAS","WXR","DATA LINK","LDG CONT","SATCOM","SATCOM HEATER"]),
 ("R7",452,["OXYGEN PRESS","L WS DE ICE","PITOT R & STALL","AOA","RADIO ALTI","DME","FUEL SEL","AUX BP","ADF"]),
 ("R8",493,["EMER LIGHT","GND CLR","ACCESS","EPS","","TAXI LIGHT","LH LDG LIGHT","RH LDG LIGHT","PULSE SYST"]),
]
ys=sorted(petits,key=lambda p:p[1])
# regroupe par rangee
groupes=[]
for x,y in ys:
    if groupes and abs(groupes[-1][-1][1]-y)<8: groupes[-1].append((x,y))
    else: groupes.append([(x,y)])
print([ (round(sum(p[1] for p in g)/len(g),1),len(g)) for g in groupes])
X0,Y0,W,H=59.65,170.7,282.7,339.0
out=[]
for (nom,yy,noms),g in zip(rangs,groupes):
    g=sorted(g); assert len(g)==len(noms),(nom,len(g),len(noms))
    for i,((x,y),n) in enumerate(zip(g,noms),1):
        m=any(abs(x-a)<1.5 and abs(y-b)<1.5 for a,b in grands)
        out.append(dict(rangee=nom,colonne=i,gravure=n,monte_sur_figure=m,x_pt=round(x,1),y_pt=round(y,1),x_rel=round((x-X0)/W,3),y_rel=round((y-Y0)/H,3)))
        print(nom,i,n or "(sans gravure)","monte" if m else "TROU",round(x,1),round(y,1))
json.dump(out,open(D+"/disjoncteurs_positions.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(len(out),sum(o["monte_sur_figure"] for o in out),sum(1 for o in out if o["gravure"]))
