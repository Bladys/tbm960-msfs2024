import json,glob,os
for d in ("projet","travail"):
    for f in glob.glob(d+"/**/*.gltf",recursive=True):
        if "final" in f: continue
        J=json.load(open(f,encoding="utf-8")); m=[x["name"] for x in J.get("materials",[]) if "__" in x.get("name","")]; det=[i["uri"] for i in J.get("images",[]) if "DETAIL" in i.get("uri","")]
        if m or det: print(f,m,det)
