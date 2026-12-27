import json,sys
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/constats/"
def show(s, nums, oub):
    d=json.load(open(W+s+".json",encoding="utf-8")); 
    try: v=json.load(open(W+"verdicts_"+s+".json",encoding="utf-8"))
    except Exception as e: v=None
    e=d["ecarts"]
    for n in nums:
        print("=====",s,n); print(json.dumps(e[n-1],ensure_ascii=False,indent=1))
        if v: print("--- verdict"); print(json.dumps(v["verdicts"][n-1],ensure_ascii=False,indent=1))
    if v:
        for n in oub:
            print("=====",s,"oubli",n); print(json.dumps(v["oublies"][n-1],ensure_ascii=False,indent=1))
show("avant",[4,6,8,10,12],[1,2,3])
show("cabine",[7],[])
show("mouvement",[11],[])
