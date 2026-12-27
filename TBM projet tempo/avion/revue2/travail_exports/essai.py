from gl import *;from rast import *;import time
t=time.time();pr=[]
for m,n in LODS.items(): pr+=G(m,0).prims()
print(len(pr),time.time()-t)
c=cam((5.35,1.2,2.0),(0,0,-4.4),45,1600,900)
im,tr,z,pi=rendre(pr,c);print(time.time()-t);sauver(im,'essai0.png')
