import json,sys
p=r"C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc5\subagents\workflows\%s\journal.jsonl"%sys.argv[1]
L=[json.loads(l) for l in open(p,encoding="utf8")]; lab={x["agentId"]:x.get("label") for x in L if x.get("label")}; fin={x["agentId"] for x in L if x["type"]=="result"}
print({v:("fini" if k in fin else "en cours") for k,v in lab.items()})
for x in L:
    if x["type"]=="result" and len(sys.argv)>2 and lab.get(x["agentId"])==sys.argv[2]:
        r=x["result"]; print("note",r.get("note_sur_10"),r.get("au_niveau"))
        for d in r.get("defauts",[]): print("-",d.get("gravite"),"|",str(d.get("ou"))[:150],"|",str(d.get("constat"))[:330])
