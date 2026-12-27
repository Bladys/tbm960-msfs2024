import sys
s=open(sys.argv[1]).read()
s=s.replace("    for n_,(m,s) in prior.items():","""    ax=np.tan(RK)
    for nme,X,Zz,W,sw,i1,i2 in (('head',330*ax,330,74.,1.5,C(188,850),C(562,850)),('rim',197*ax,197,80.,2.,Z(1920,4860,2.4)(32,590),Z(1920,4860,2.4)(1080,600)),('ring',400*ax,400,117.,4.,C(78,600),C(682,600)),('arm',40,105,44.,1.5,E(772,500),E(1018,500))):
        q,z=proj(p,np.array([[X,0,Zz]],float)+(b if nme in('head','ring') else 0)); px=np.hypot(i1[0]-i2[0],i1[1]-i2[1]); r.append((px*z[0]/f-W)/sw); nm.append('W '+nme)
    for n_,(m,s) in prior.items():""")
s=s.replace("for f in (3500,5000,7000)","for f in (6000,10000,18000)").replace("for cx in (-600,-1100)","for cx in (-1100,-2200,-3500)")
s=s.replace("'wt':(64,1.2)","'wt':(63,1.5)").replace("'dS':(0,60)","'dS':(0,40)")
open(sys.argv[2],'w').write(s)
