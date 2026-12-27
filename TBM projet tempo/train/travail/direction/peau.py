import sys; sys.dont_write_bytecode=True
sys.path.insert(0,'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src')
import peau_ventre as PV
for x,a in ((-8.1,-73),(-8.1,-74),(-9.5,-74),(-7.2,-74),(-10.97,-56),(-9,-50),(-7.2,-50),(7.2,-50),(-13.5,-55),(-7.2,-57),(-3,-75),(-12.5,-54),(-13,-58)): print("peau",x,a,round(float(PV.y_peau(x,a)),2))
