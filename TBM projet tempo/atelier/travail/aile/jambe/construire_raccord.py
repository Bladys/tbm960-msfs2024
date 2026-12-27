# essai : la meme construction avec le raccord de frein a la hauteur relevee sur la photo b (cote commune non modifiee)
import sys, os, runpy
R='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/'
sys.dont_write_bytecode=True; sys.path[:0]=[R+'commun',R+'aile']
import chemin, cotes_aile as G, numpy as np
G.RACCORD_FREIN=np.array([80.35, G.ESSIEU[1]+4.15, G.A_JAMBE+3.75]); print('raccord essaye', G.RACCORD_FREIN)
runpy.run_path(R+'commun/construire.py', run_name='__main__')
