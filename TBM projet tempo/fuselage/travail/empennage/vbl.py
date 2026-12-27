# vbl.py : voir_fus.py avec d'autres cameras (cams.json de ce dossier) : vue arriere N2PD et profil N90KJ
import sys, os
S_="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/voir_fus.py"; s=open(S_,encoding="utf8").read(); a='os.path.join(ICI, "photos_fus.json")'; assert s.count(a)==1
s=s.replace(a,'"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/empennage/cams.json"'); g={"__name__":"__main__","__file__":S_}; exec(compile(s,S_,"exec"),g)
