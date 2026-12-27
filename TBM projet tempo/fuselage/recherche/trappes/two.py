import numpy as np, runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    g=runpy.run_path(__import__("sys").argv[1])
fit=g["fit"]; CL,CR,E,KT,HF,PG=[g[k] for k in ("CL","CR","E","KT","HF","PG")]
def cam(P,C,joint,cx,h_px,h_m,a_ref,f=None):
    p,i,r=fit(P,C,joint); A=abs(p[0]-cx*p[2]); D=1+p[2]*a_ref
    fz=(h_px/h_m)*D; 
    if f is None:
        psi=np.arccos(min(1,A/fz)); Z0=np.sin(psi)/abs(p[2]); f=fz*Z0
    else:
        psi=np.arctan2(abs(p[2])*f,A); Z0=np.sin(psi)/abs(p[2])
    return dict(p=p,inv=i,f=f,psi=psi,Z0=Z0,cx=cx)
def ang(c,x,side):
    th=np.arctan((x-c["cx"])/c["f"])*side
    return c["psi"]+th
cE=cam(E,CL,1042.8,1920,104.9,0.318,5.14); cK=cam(KT,CL,2611.0,3000,216,0.327,5.14)
cH=cam(HF,CR,4198.0,3000,138,0.318,5.14,f=4761.); cP=cam(PG,CR,4222.0,3000,160,0.318,5.14)
for n,c in (("EB237554",cE),("N330KT",cK),("F-HAHF right",cH),("N961PG",cP)): print(n,"f=%.0f psi=%.1f Z0=%.1f p2=%.4f"%(c["f"],np.degrees(c["psi"]),c["Z0"],c["p"][2]))
# static port, left
xE,xK=2894.,5108.
a1,a2=ang(cE,xE,1),ang(cK,xK,1); X1,X2=cE["inv"](xE),cK["inv"](xK)
dY=(X1-X2)/(np.tan(a2)-np.tan(a1)); print("angles",np.degrees(a1),np.degrees(a2),"X on plane",X1,X2,"dY=%.3f X=%.3f"%(dY,X1+dY*np.tan(a1)))
# check with the joint / baggage door
for n,xE,xK in (("bag front",1060.2,2654.5),("bag rear",1189.5,2928.7),("cabin door front",2041,4304)):
    a1,a2=ang(cE,xE,1),ang(cK,xK,1); X1,X2=cE["inv"](xE),cK["inv"](xK); dY=(X1-X2)/(np.tan(a2)-np.tan(a1)); print(n,"plane %.3f %.3f dY=%.3f X=%.3f"%(X1,X2,dY,X1+dY*np.tan(a1)))
print("---- right side")
# half breadth of the fuselage from the official top render (rows y -> arm)
rows=[(1357,162),(1437,148),(1517,142),(1597,135),(1677,126),(1757,116.5),(1837,105),(1917,92.5),(1997,79),(2077,66),(2157,53.5)]
arms=np.array([3.0+(y-612)/227.9 for y,_ in rows]); hb=np.array([w/227.9 for _,w in rows])
print("half breadth table",[(round(a,2),round(h,3)) for a,h in zip(arms,hb)])
Yp=0.63
def solve(c,x,frac=1.0):
    # intersect the ray with the surface at frac*half breadth
    a=ang(c,x,-1); X=c["inv"](x); Xs=X
    for _ in range(60): Xs=X+(Yp-frac*np.interp(Xs,arms,hb))*np.tan(a)
    Zd=c["Z0"]*(1+c["p"][2]*Xs)  # depth on the window plane, then further by lateral offset
    d=Zd+(Yp-frac*np.interp(Xs,arms,hb))*np.cos(c["psi"])
    return Xs,np.interp(Xs,arms,hb)*frac,c["f"]/d,np.degrees(a)
def solveL(c,x,frac=1.0):
    a=ang(c,x,1); X=c["inv"](x); Xs=X
    for _ in range(60): Xs=X+(Yp-frac*np.interp(Xs,arms,hb))*np.tan(a)
    d=c["Z0"]*(1+c["p"][2]*Xs)+(Yp-frac*np.interp(Xs,arms,hb))*np.cos(c["psi"])
    return Xs,np.interp(Xs,arms,hb)*frac,c["f"]/d,np.degrees(a)
f3=lambda t:"X=%.3f Y=%.3f scale=%.0f ang=%.1f"%t
print("left static  EB",f3(solveL(cE,2894)),"| KT",f3(solveL(cK,5108)))
print("left button  EB",f3(solveL(cE,2469.3)))
print("left low spot EB",f3(solveL(cE,2865,0.6)))
print("KT cabin door rear",f3(solveL(cK,4681)),"rect light",f3(solveL(cK,4702)),"dot",f3(solveL(cK,4656.6)))
print("right static HF",f3(solve(cH,2204.8)),"| PG",f3(solve(cP,1729)))
for n,h,q in (("ELT door rear edge",2227,None),("ELT door front edge",2260,None),("ELT triangle centre",2246,1784),("ELT latch centre",2236,1764.5),("grille front",2392,1971),("grille rear",2327,1886)):
    fr=1.0 if "grille" not in n else 0.85
    print(n,"HF",f3(solve(cH,h,fr)),"| PG",f3(solve(cP,q,fr)) if q else "")
print("---- low items")
def atY(c,x,side,Yt):
    a=ang(c,x,side); return c["inv"](x)+(Yp-Yt)*np.tan(a), np.degrees(a)
for n,c,s,x1,x2,Yt in (("strake L KT",cK,1,3098,3232,0.42),("strake L EB",cE,1,1332,1391,0.42),("gpu latch KT",cK,1,2483,2483,0.50),("gpu latch EB",cE,1,1006,1006,0.50),("placard KT",cK,1,2457,2546,0.57),("placard EB",cE,1,990,1023.6,0.57),
   ("pictogram KT",cK,1,2558,2558,0.50),("pictogram EB",cE,1,1053.6,1053.6,0.50),("plate R PG",cP,-1,4021,4232,0.45),("plate R HF",cH,-1,4040,4218,0.45),("nose gear door rear end EB",cE,1,1155,1155,0.25),("swept blade EB",cE,1,1355,1370,0.05),("button KT",cK,1,4783,4783,0.572),
   ("handle PG",cP,-1,2893,2925,0.50),("handle HF",cH,-1,3131,3159.5,0.50)):
    a,b=atY(c,x1,s,Yt),atY(c,x2,s,Yt); print("  %-26s %.3f .. %.3f  (%.3f)"%(n,a[0],b[0],abs(a[0]-b[0])))
