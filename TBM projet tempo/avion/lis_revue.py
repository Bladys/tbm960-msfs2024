import json,sys
f="C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/ad593b84-57c0-4319-bc90-a8f67d28efc5/subagents/workflows/%s/journal.jsonl"%sys.argv[1]; k=int(sys.argv[2]) if len(sys.argv)>2 else None; n=-1; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
for l in open(f,encoding="utf-8"):
    d=json.loads(l)
    if d.get("type")!="result": continue
    n+=1; r=d["result"]
    if k is None: print(n, d.get("agentId"), len(r.get("ecarts",[])), "ecarts :", " | ".join(e["gravite"][:3]+" "+e["titre"] for e in r.get("ecarts",[]))[:900]); continue
    if n!=k: continue
    for i,e in enumerate(r.get("ecarts",[])): print("\n#%d [%s/%s] %s\n   OU: %s\n   CONSTAT: %s\n   PREUVE: %s\n   CORRECTION: %s"%(i,e["gravite"],e["confiance"],e["titre"],e["ou"],e["constat"],e["preuve"].replace(W,""),e["correction"].replace(W,"")))
    print("\nJUSTES:"); [print("  -",x) for x in r.get("justes",[])]
    print("PAS VU:"); [print("  -",x) for x in r.get("pas_vu",[])]
