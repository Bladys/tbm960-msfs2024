import sys
A=sys.argv[sys.argv.index("--")+1:]; sys.path[:0]=[A[0],A[1]]
import numpy as np, pieces_aile_saumon as Z
from pieces_aile_saumon import *
G=Z.G; pt=Z.pt; LIM_H=Z.LIM_H; LIM_B=Z.LIM_B
print("RES LIM_H debut", LIM_H[:3].round(3).tolist(), "LIM_B fin", LIM_B[-3:].round(3).tolist())
print("RES pt H", pt(LIM_H[:3,0],LIM_H[:3,1]).round(3).tolist(), "pt B", pt(LIM_B[-3:,0],LIM_B[-3:,1]).round(3).tolist())
for a in (-175.6,-176.5,-177,-177.5,-178,-178.3,-178.6,-179):
    xh,xb=G.x_bout("saumon",np.array([a]),"h"),G.x_bout("saumon",np.array([a]),"b"); yh,yb=G.y_haut(xh,np.array([a])),G.y_bas(xb,np.array([a])); print("RES",a,"x",xh.round(3).tolist(),xb.round(3).tolist(),"y",yh.round(3).tolist(),yb.round(3).tolist(),"ep %.3f"%(yh-yb)[0])
