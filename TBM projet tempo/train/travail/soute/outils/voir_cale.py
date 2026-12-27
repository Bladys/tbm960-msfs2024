# rendu sous l'angle des images de la video : blender ... --python voir_cale.py -- <blend> <dossier> vues=z1ljcq,1872 [cache=..] [seul=..] [gris=1] [ech=40] [taille=1800] [etat=1,0,0,0]
# rend une image sans distorsion ; superpose_cale.py la deforme ensuite comme la photo
import sys, os, json
sys.dont_write_bytecode=True
SP="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; src=open(SP+"/train/src/voir_train.py",encoding="utf-8").read(); i=src.index("pose(ETAT)\nTYPES"); src=src[:i].replace("os.path.dirname(os.path.abspath(__file__))","r'%s/train/src'"%SP); exec(compile(src,"voir_train","exec"))
pose(ETAT); CJ=json.load(open(SP+"/train/travail/soute/outils/cams.json")); CHAMP=dict(z1ljcq=(2.0,1.15,(0,-18,-74)),**{k:(.75,.45,(-2,-20,-86)) for k in ("1872","1899")},**{"1820":(.80,.50,(9,-25,-84))})
for v in Q["vues"].split(","):
    c=CJ[v]; xm,ym,ce=CHAMP[v]; W=int(Q.get("taille",1800)); H=int(W*ym/xm); R=Matrix(c["R"]); M=(VB3@R.transposed()@Matrix(((1,0,0),(0,-1,0),(0,0,-1)))).to_4x4(); M.translation=(VB3@Vector(c["c"]))*IN; cam.matrix_world=M
    cam.data.sensor_fit="HORIZONTAL"; cam.data.sensor_width=36; cam.data.lens=36/(2*xm); cam.data.shift_x=cam.data.shift_y=0; d=Vector(c["c"])-Vector(ce); lumiere(ce,d.normalized(),float(Q.get("large",26))); rend(os.path.join(OUT,"c_%s%s.png"%(v,Q.get("suffixe",""))),W,H)
