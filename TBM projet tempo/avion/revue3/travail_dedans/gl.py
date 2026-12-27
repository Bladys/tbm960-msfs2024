# Compare la maille exportee (glTF) : noeuds de la cabine, boites, triangles, UV
import json,struct,numpy as np,os,sys
P="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/projet/model/TBM960_FUSELAGE_LOD0"
g=json.load(open(P+".gltf",encoding="utf-8")); b=open(P+".bin","rb").read()
print(g["nodes"][:3]); print(g["meshes"][0]); print(g["accessors"][:4]); print(g["bufferViews"][:3])
for i,n in enumerate(g["nodes"]): print(i,n.get("name"),"mesh",n.get("mesh"),"enf",n.get("children"), "T",n.get("translation"),"R",n.get("rotation"))
