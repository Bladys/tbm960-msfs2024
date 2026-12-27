import sys,os,math,time
sys.dont_write_bytecode=True; sys.path.insert(0,r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import bpy,numpy as np
from geo import *; from formes import *; from fonte import *
import cotes_train as K
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
X=(1,0,0); Y=(0,1,0); Z=(0,0,1)
# corps superieur du train avant : premier jet
col=cylindre((0,14.6,0),(0,24.6,0),K.R_CORPS,.05)
tete=tourne([(24.3,0),(24.3,1.98),(25.2,2.02),(27.2,2.16),(29.0,2.2),(29.75,2.12),(29.95,1.95),(29.95,0)],repere((0,0,0),Y,X),0)
bras=cylindre((-5.85,27.2,3.0),(5.85,27.2,3.0),1.10,.06)
ame=prisme([(-4.9,28.1),(4.9,28.1),(5.0,27.0),(2.4,24.9),(1.9,24.4),(-1.9,24.4),(-2.4,24.9),(-5.0,27.0)],np.eye(4),1.35,2.35,.12)
f=union(union(tete,col,r=.3),union(bras,ame,r=.45),r=.7)
or1=capsule((-3.05,21.87,3.0),(-1.5,21.87,3.0),1.08); or2=capsule((.55,21.87,3.0),(1.45,21.87,3.0),.92)
o1=inter(cylindre((-3.0,21.87,3.0),(-1.55,21.87,3.0),1.12,.12),plan((0,0,10),Z)); o2=cylindre((.45,21.87,3.0),(1.45,21.87,3.0),.95,.12)
voile1=prisme([(-3.0,22.6),(-1.55,22.9),(-1.2,20.2),(-1.9,19.6)],np.eye(4),0,3.0,.1); voile2=prisme([(.45,22.6),(1.45,22.6),(1.7,20.2),(.6,20.0)],np.eye(4),0,3.0,.1)
f=union(f,union(o1,voile1,r=.25),union(o2,voile2,r=.25),r=.5)
jupe=tourne([(14.2,0),(14.2,2.5),(15.2,2.55),(16.4,2.42),(17.4,2.1),(18.2,1.95),(18.2,0)],repere((0,0,0),Y,X),0)
f=union(f,jupe,r=.3)
f=union(f,pave(repere((0,17.4,2.0),Z,X),.42,2.9,1.2,.08),r=.12)
f=moins(f,cylindre((-4,21.87,3.0),(4,21.87,3.0),.50,0),cylindre((0,13,0),(0,17.0,0),1.95,0),r=.03)
t0=time.time(); o=coule(f,(-6.2,14,-2.8),(6.2,30.2,4.4),"CORPS",14000,"peinture_blanche",K.T2H,.05); print("total %.1f"%(time.time()-t0))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)),"corps0.blend"))
