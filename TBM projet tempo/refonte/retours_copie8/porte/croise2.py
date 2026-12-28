import sys; sys.argv=["x"]; sys.path[:0]=["refonte/retours_copie8/porte"]
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from croise import *
croise("ilot S",[(600,1605),(622,1590),(638,1560),(643,1520),(645,1480),(655,1450),(675,1425),(710,1413),(745,1420),(765,1445)],[(1010,668),(1050,650),(1080,632),(1110,600),(1135,570),(1152,540),(1163,500),(1165,450),(1175,415),(1195,395),(1225,385),(1255,390)])
croise("anneau dehors",[(655,1475),(675,1440),(710,1424),(745,1440),(760,1475)],[(1180,440),(1190,410),(1225,396),(1260,415),(1270,440)])
r=lambda a,y,x: np.array([[x,y,a]])
print("cuvette mur x a -122..",[round(float(PP._pch(a,PP.XF)),2) for a in (-130,-126,-124,-122,-120,-118)])
