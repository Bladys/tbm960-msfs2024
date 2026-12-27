import json,sys
j=json.load(open(sys.argv[1],encoding="utf-8"))
q=j.get("query",{})
for a in q.get("allimages",[]): print(a["name"],a["width"],a["height"],a["url"])
for a in q.get("categorymembers",[]): print(a["title"])
if "error" in j: print(j["error"])
if "continue" in j: print("suite",j["continue"])
