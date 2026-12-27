import sys; sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/helice/outils")
from ed import Ed
e = Ed("pieces_pale.py")
e.r("[7.42, 7.9, 8.4, 8.9, 9.4, 10.0, 10.6, 11.2, 11.6, 11.95, 12.25, 12.55, 12.9, 13.25, 13.6, 13.95, 14.35, 14.9, 15.7, 17.2, 19.0,", "[7.42, 7.9, 8.4, 8.9, 9.4, 9.85, 10.28, 10.86, 11.39, 11.77, 12.08, 12.31, 12.57, 12.86, 13.16, 13.5, 13.83, 14.18, 14.58, 15.21, 16.36, 17.63, 19.0,")
e.fin()
e = Ed("exporter.py")
e.r('PART0 = {"FAISCEAUX_DEGIVRAGE": .58}', 'PART0 = {"FAISCEAUX_DEGIVRAGE": .46}')
e.fin()
