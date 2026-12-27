# course du boulon du tube a ressort selon le braquage : ou il va, et de combien il faudrait l'avancer pour qu'il reste devant les levres (a -91,70)
import bpy, sys, numpy as np
sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import cotes_train as K
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); IN=.0254; o=bpy.data.objects["DIR_TUBE_RESSORT"]; me=o.data; B=np.array(o.matrix_world); c=np.array([v.co for v in me.vertices])@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
A,Z=np.array(K.RELAIS_A,float),np.array(K.PEDALES_LOIN,float); d=(Z-A)/np.linalg.norm(Z-A); q=c-A; z=q@d; r=np.linalg.norm(q-np.outer(z,d),axis=1)
m=(z>10)&(r>.70)&(c[:,2]<-84)&(c[:,2]>-94); w=c[m]; print("BOULON sommets",m.sum(),"x %.2f..%.2f y %.2f..%.2f a %.2f..%.2f"%(w[:,0].min(),w[:,0].max(),w[:,1].min(),w[:,1].max(),w[:,2].min(),w[:,2].max()),"rayon max %.2f"%r[m].max(),"axe z %.2f..%.2f"%(z[m].min(),z[m].max()))
pire=0
for b in list(range(-30,31,2)):
    R=np.array(K.etat(1,0,b,0)["BIELLE_RESSORT"]); v=w@R[:3,:3].T+R[:3,3]; pire=min(pire,(v[:,2]-w[:,2]).min()); print("BOULON braq %+d : a %.2f..%.2f x max %.2f"%(b,v[:,2].min(),v[:,2].max(),v[:,0].max()))
print("BOULON recul maximal %.2f"%pire)
