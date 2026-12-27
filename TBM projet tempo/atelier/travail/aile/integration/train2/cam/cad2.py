import numpy as np
import cam_cad as b
from ri2 import zlow
def show(n,p): print("  %-44s arm %.3f |y| %.3f z %.3f | a %.1f x %.1f y %.1f"%(n,p[0],-p[1],p[2],43.25-p[0]/.0254,-p[1]/.0254,39.8203*p[2]-.9306*p[0]-58.68))
print("wall behind the boss (rib roots): intersect with arm = const")
for a in (5.24,5.28,5.32,5.35):
    print(" arm",a)
    for n,uv in [("actuator eye bolt centre",(986,113)),("eye outer left",(949,115)),("boss rim left",(938,115)),("vertical stiffener at 848 top",(843,95)),("vertical stiffener at 848 foot",(850,167)),("rib foot below boss",(950,174)),("stiffener right of boss foot",(1040,177))]:
        show(n,b.onarm(uv,a))
print("strut axis: ray through tube centre at several heights, plane |y|=1.92")
for n,uv in [("tube centre, y=150 px",(1434,150)),("tube centre, y=232 px (rod height)",(1435,232)),("tube centre y=300",(1436,300)),("collar lower rim centre",(1441,391)),("chrome tube centre y=470",(1442,470)),("fork collar top centre",(1441,556)),("fork collar bottom centre",(1442,613)),("axle end centre (inboard)",(1408,816)),("tyre outline centre",(1453,816))]:
    for y in (1.92,1.85): show(n+" y=%.2f"%y,b.ony(uv,y))
print("tube widths px: upper tube 1402-1468, chrome 1415-1471")
P=b.ony((1435,232),1.92); F=np.exp(b.cam[6]); d=np.linalg.norm(P-b.cam[:3]); print("  scale at strut %.1f px/m -> upper tube dia %.3f m, chrome dia %.3f m, lower collar (1396-1481?) %.3f"%(F/d,66/(F/d),56/(F/d),85/(F/d)))
print("  tyre height px 633-998 =",365,"-> dia %.3f m"%(365/(F/np.linalg.norm(b.ony((1453,816),1.92)-b.cam[:3]))))
