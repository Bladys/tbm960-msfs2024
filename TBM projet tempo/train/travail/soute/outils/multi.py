# plusieurs vues libres en un seul demarrage : multi.py -- <blend> <dossier> liste=<fichier.json> [taille=] [ech=] [gris=1] [fort=1.6]
# chaque vue : dict(nom, centre, dir, large, focale, ratio, seul, cache, montre, pos) ; pos = position de la camera (vue de l'interieur, la direction vise centre) ; sous = eclairage pose cote camera
import sys, os, json
sys.dont_write_bytecode=True
SP="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; src=open(SP+"/train/src/voir_train.py",encoding="utf-8").read(); i=src.index("pose(ETAT)\nTYPES"); src=src[:i].replace("os.path.dirname(os.path.abspath(__file__))","r'%s/train/src'"%SP); exec(compile(src,"voir_train","exec"))
pose(ETAT); TOUS=[o for o in SC.objects if o.type=="MESH"]
def ok(o,L): return any(o.name.startswith(n) or o.get("os")==n or o.get("module","")==n for n in L)
fort=float(Q.get("fort",1)); lum0=lumiere
def lumiere(c,d,l):
    lum0(c,d,l)
    for x in LU: x.data.energy*=fort
for v in json.load(open(Q["liste"],encoding="utf-8")):
    if Q.get("noms") and v["nom"] not in Q["noms"].split(","): continue
    for o in TOUS: o.hide_render=("seul" in v and not ok(o,v["seul"])) or ("cache" in v and ok(o,v["cache"]))
    if "pos" in v:                                                            # vue de l'interieur, focale en mm (36 mm de large)
        T=int(Q.get("taille",1100)); p=VB3@Vector(v["pos"])*IN; c=VB3@Vector(v["centre"])*IN; z=(p-c).normalized(); up=Vector((0,0,1)); x=up.cross(z); x=x.normalized() if x.length>1e-3 else Vector((1,0,0)); y=z.cross(x)
        cam.data.sensor_fit="HORIZONTAL"; cam.data.sensor_width=36; cam.data.lens=v.get("focale",24); cam.data.shift_x=cam.data.shift_y=0; cam.matrix_world=Matrix.Translation(p)@Matrix((x,y,z)).transposed().to_4x4()
        d=(p-c).length; k=v.get("watt",1.0)*fort
        for l,(ax,ay,az,e,t) in zip(LU,v.get("lampes",((-3.0,3.0,0.5,1.0,3.5),(4.0,-1.5,.5,.45,3.5),(0,5.0,-3.0,.25,3.0)))):
            l.location=p+(x*ax+y*ay+z*az)*IN; l.rotation_euler=(-(z*d+x*ax*.0)).to_track_quat("-Z","Y").to_euler(); l.data.size=t*IN; l.data.energy=k*e*(d/.33)**2*.9
        rend(os.path.join(OUT,v["nom"]+".png"),T,int(T*v.get("ratio",.8)))
    else: vue(v["nom"],v["centre"],v["dir"],v["large"],v.get("focale",85),v.get("ratio",.8))
