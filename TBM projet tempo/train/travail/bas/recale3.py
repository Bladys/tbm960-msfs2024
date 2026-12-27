import json, sys
sys.argv=["x"]
src=open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/recale2.py",encoding="utf-8").read().split("out={}")[0]
exec(src)
P=TR+"/travail/bas/vues_plus.json"; out=json.load(open(P)); out["a14"]=cherche("14_ldu591","ia07gt",(330,330,930,880),2.0,.12); json.dump(out,open(P,"w"),indent=1)
