import sys, numpy as np; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/soute/outils"); sys.dont_write_bytecase=True
from pnp import *; from m1820 import sur_peau
np.set_printoptions(precision=2,suppress=True)
k=Cam(np.load(SP+"/train/travail/soute/outils/cam1820.npy")); print("1820")
for n,(u,v) in dict(c1=(1290,376),c2=(1400,380),c3=(1500,381),c4=(1600,374),c5=(1700,358),c6=(1800,315),c7=(1850,270),c8=(1900,225),limite_peinture_g=(300,115),lp2=(560,135),lp3=(750,130),lp4=(1000,112),lp5=(1270,100),trait_av=(250,0),trait_av2=(330,100),trait_av3=(400,185),ecrou=(385,115),fil_rouge=(745,120)).items(): print("  %-10s"%n,sur_peau(k,u,v))
k=Cam(np.load(SP+"/train/travail/soute/outils/cam1899.npy")); print("1899")
for n,(u,v) in dict(arc1=(1005,287),arc2=(1050,272),arc3=(1100,255),arc4=(1180,235),arc5=(1230,215),arc6=(1262,200),vis=(1045,238),vis_g=(1018,238),vis_d=(1072,238),bord_o=(1400,318)).items(): print("  %-10s"%n,sur_peau(k,u,v))
