# triangles des petites pieces du module (dans Blender)
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import pieces_train_soute as S, numpy as np
t=lambda p: sum(len(f)-2 for f in p.f)
for n,p in dict(six_pans=S.six_pans(.25,.15), rivet=S.rivet(), vis8=S.vis_croix(n=8), vis10=S.vis_croix(), boulon=S.boulon(.34,.17,rond=1.3), feston=S.feston(), plafond=S.plafond(), paroi_d=S.paroi(-1), paroi_g=S.paroi(1), arriere=S.paroi_arriere(), boite=S.boite((0,1),(0,1),(0,1),"inox"), tige=S.tige(0,1,.1,8,"inox"), bride=S._bride(S.v_(0,0,0),.3,.5,1), cable=S.cable_gaine()).items(): print("%-10s %d"%(n,t(p)))
