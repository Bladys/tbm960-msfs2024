import sys,numpy as np; from PIL import Image,ImageDraw; z=np.load("bout.npz"); X=z["X"]; W=620; im=Image.new("RGB",(3*W,W+40),"white"); d=ImageDraw.Draw(im)
for k,(i,j,r,s) in enumerate(((2,1,(-120.2,-110,11,20.5),1),(0,1,(16,24,11.5,20),1),(0,2,(16,24,-120.2,-112),-1))):
    S=min((W-10)/(r[1]-r[0]),(W)/(r[3]-r[2])); f=lambda P:[tuple(q) for q in np.stack([k*W+(P[:,i]-r[0])*S,(W-(P[:,j]-r[2])*S) if s>0 else (P[:,j]-r[2])*S],1)]
    for a in range(0,97,3): d.line(f(X[a]),fill=(0,0,200) if a%12 else (200,0,0))
    for b in range(0,57,4): d.line(f(X[:,b]),fill=(0,140,0) if b!=int(np.abs(z["v"]-8).argmin()) else (0,0,0),width=1 if b!=int(np.abs(z["v"]-8).argmin()) else 3)
    jl=int(np.abs(z["v"]-8).argmin()); d.line(f(X[:,jl]),fill=(0,0,0),width=3)
im.save(sys.argv[1])
