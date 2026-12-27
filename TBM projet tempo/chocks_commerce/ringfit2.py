# disc + ring handle with the camera fixed by the joint fit ; true scale = block length 300 mm
import numpy as np, sys, re
src=open(sys.argv[1]).read(); pre=src.split("def res(v,ppfree):")[0].replace("import numpy as np, sys","import numpy as np")
exec(compile(pre,'pre','exec'))
from PIL import Image, ImageDraw
for camf in sys.argv[2:4]:
    p=np.load(camf)[:9]
    def res(q):
        o,i,d0,d1,u=model(p,q); r=[]
        for obs,m in ((outer,o),(inner,i),(disc,d0),(disco,d1)): r.append(cKDTree(m).query(obs)[0]/1.5)
        r.append([(q[3]-4)/2.,(q[0])/6.,(q[9])/10.]); return np.concatenate(r)
    best=None
    for q0 in ([0,38,30,4,0.05,120,60,30,6.2,0],[0,38,37,4,-0.05,145,60,40,6.2,0],[0,38,30,4,0.2,120,60,25,6.2,0],[0,38,30,4,-0.2,120,60,25,6.2,0]):
        s=least_squares(res,q0,bounds=([-20,20,15,1,-1.5,60,30,5,3,-30],[20,60,60,12,1.5,220,120,59,12,30]),x_scale=[5,5,5,2,.2,20,10,10,1,5],max_nfev=1500)
        if best is None or s.cost<best.cost: best=s
    q=best.x; o,i,d0,d1,u=model(p,q); er=[float(np.sqrt((cKDTree(m).query(ob)[0]**2).mean()).round(2)) for ob,m in ((outer,o),(inner,i),(disc,d0),(disco,d1))]
    print('cost',best.cost.round(2),'errors px',er); print('   rod axis x,z',q[:2].round(1),'disc dia',(2*q[2]).round(1),'thick+gap',q[3].round(1),'ring angle deg',np.degrees(q[4]).round(1),'ring outside length',(q[5]+2*q[8]).round(1),'outside depth',(q[6]+2*q[8]).round(1),'centre-line corner radius',q[7].round(1),'bar dia',(2*q[8]).round(1),'offset along limb',q[9].round(1))
K=3; im=Image.open(sys.argv[4]).convert('RGB').crop((560,300,893,570)).resize((999,810),Image.LANCZOS); dr=ImageDraw.Draw(im); T=lambda a:[((x-560)*K,(y-300)*K) for x,y in a]
for m,c in ((o,(255,0,0)),(i,(255,255,0)),(d0,(0,255,0)),(d1,(0,255,255))):
    for x,y in T(m): dr.ellipse((x-1,y-1,x+1,y+1),fill=c)
im.save(sys.argv[5])
