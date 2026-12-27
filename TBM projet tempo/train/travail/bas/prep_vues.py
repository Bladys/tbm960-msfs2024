# cameras_bas.json et vues_bas.json : cameras et vues communes + camera de face recalee ("face") et cadrages supplementaires
import json
T = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"; B = T + "travail/bas/"
c = json.load(open(T + "cameras.json")); v = json.load(open(T + "vues.json")); J = json.load(open(B + "cam_face.json")); v.update(json.load(open(B + "vues_plus.json")))
c["face"] = dict(f=J["f"], c=J["c"], R=J["R"], t=J["t"], braquage=J["braquage"], compression=J["compression"])
for k, q in list(v.items()):
    if q["photo"] == "aopa": v[k + "_f"] = dict(q, photo="face")
json.dump(c, open(B + "cameras_bas.json", "w")); json.dump(v, open(B + "vues_bas.json", "w")); print(sorted(v))
s = open(T + "src/voir_train.py", encoding="utf-8").read()
s = s.replace('ICI = os.path.dirname(os.path.abspath(__file__))', 'ICI = r"%ssrc"' % T); a = '(json.load(open(os.path.join(TR, f))) for f in ("cameras.json", "vues.json"))'; assert a in s
s = s.replace(a, '(json.load(open(os.path.join(TR, "travail", "bas", f))) for f in ("cameras_bas.json", "vues_bas.json"))'); open(B + "voir_bas.py", "w", encoding="utf-8").write(s)
p = open(T + "superpose.py", encoding="utf-8").read(); p = p.replace('D=os.path.dirname(os.path.abspath(__file__)); vues=json.load(open(D+"/vues.json"))', 'D=r"%s"; vues=json.load(open(D+"/travail/bas/vues_bas.json"))' % T[:-1]); assert "vues_bas" in p; open(B + "superpose_bas.py", "w", encoding="utf-8").write(p)
