"""plusieurs vues libres en un seul lancement : multi.py -- fichier.blend dossier vues=liste.json
vue : nom, centre, dir, large, [etat, seul, cache, taille, ratio, focale, dedans (lampes dans la cabine), pos (camera), gris]"""
import sys, os, json
SRC="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/voir_fus.py"; s=open(SRC,encoding="utf8").read(); ici=os.path.dirname(os.path.abspath(__file__)).replace("\\","/")
i=s.index("pose(ETAT)\nTYPES"); s=s[:i]; __file__=SRC; exec(compile(s,SRC,"exec"))
SC.cycles.transparent_max_bounces=48
PT=[bpy.data.objects.new("P%d"%k, bpy.data.lights.new("P%d"%k,"POINT")) for k in range(3)]
for l in PT: SC.collection.objects.link(l); l.data.shadow_soft_size=.06
for v in json.load(open(Q["liste"],encoding="utf8")):
    for o in PIECES: o.hide_render=("seul" in v and not choisi(o,v["seul"].split(","))) or ("cache" in v and choisi(o,v["cache"].split(",")))
    pose(K.lit(v.get("etat",""))); Q["taille"]=v.get("taille",1000); SC.cycles.samples=int(v.get("ech",40)); D=v.get("dedans"); foc=v.get("focale",85); old=lumiere
    if D:
        def lumiere(centre,d,large):
            for l in LU: l.data.energy=0
            for l,p,e in zip(PT,D,(1,1,1)): l.location=VB3@Vector(p[:3])*IN; l.data.energy=p[3]
    else:
        for l in PT: l.data.energy=0
    if "photo" in v:
        PH=json.load(open(ici+"/photos_vitrage.json",encoding="utf8")); q=PH["vues"][v["photo"]]; c=PH["cameras"][q["photo"]]; W=v.get("taille",1200); H=int(W*q["h"]/q["w"]); f=c["f"]; cx,cy=c["w"]/2,c["h"]/2; k=q["w"]/W
        R=Matrix(c["R"]); pos=Vector(c["pos"]); M=(VB3@R.transposed()@Matrix(((1,0,0),(0,-1,0),(0,0,-1)))).to_4x4(); M.translation=(VB3@pos)*IN; cam.matrix_world=M; cam.data.sensor_fit="HORIZONTAL"; cam.data.sensor_width=36; cam.data.lens=f/q["w"]*36; cam.data.shift_x=.5-(cx-q["x0"])/q["w"]; cam.data.shift_y=((cy-q["y0"])-H*k/2)/q["w"]; ce=Vector(q["centre"]); lumiere(ce,(pos-ce).normalized(),q["large"]); rend(os.path.join(OUT,"r_%s.png"%v["photo"]),W,H); lumiere=old; continue
    if "pos" in v: c,p=Vector(v["centre"]),Vector(v["pos"]); g=p-c; v["dir"]=list(g.normalized()); foc=v.get("focale") or g.length/v["large"]*36
    vue(v["nom"],v["centre"],v["dir"],v["large"],foc,v.get("ratio",.8)); lumiere=old
