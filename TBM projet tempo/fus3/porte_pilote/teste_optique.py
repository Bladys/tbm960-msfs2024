import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_pilote/src")
import file_attente, pieces_fus_porte_pilote as Q
from collections import Counter
p=Q.optique(.3); print("OPTIQUE",len(p.f),Counter(p.m)); print([x["nom"] for x in Q.phare()])
