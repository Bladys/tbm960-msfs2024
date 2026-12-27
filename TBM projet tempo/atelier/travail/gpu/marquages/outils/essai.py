import sys, os, time
sys.dont_write_bytecode=True
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0]=[W+"gpu",W+"commun"]
import dessins_gpu_marquages as D
t=time.time(); S=W+"travail/gpu/marquages/essais_dessins"; D.dessine(S,sys.argv[1:] or None); print("%.1f s"%(time.time()-t)); 
from PIL import Image
for n in sys.argv[1:] or D.DESSINS: i=Image.open(S+"/%s.png"%n); print(n,i.size,i.mode)
