import numpy as np
import cam_cad as b
from ri2 import zlow
F=np.exp(b.cam[6])
def show(n,p): print("  %-46s arm %.3f |y| %.3f z %.3f | a %.1f x %.1f y %.1f"%(n,p[0],-p[1],p[2],43.25-p[0]/.0254,-p[1]/.0254,39.8203*p[2]-.9306*p[0]-58.68))
for A in (5.25,5.28):
    print("ACTUATOR in the plane arm = %.2f"%A)
    E=b.onarm((986,113),A); show("eye bolt centre",E)
    pts=[("first ring (big body end)",(1093,137)),("second ring",(1148,152)),("start of outer big body",(1187,164)),("rear body rings",(1212,171)),("gland end of body",(1268,188)),("rod at the strut edge",(1402,232)),("hidden lug, if centred behind the tube",(1436,242)),("hidden lug, if just behind the edge",(1420,237))]
    for n,uv in pts:
        p=b.onarm(uv,A); show(n,p); print("        distance from the eye bolt %.3f m"%np.linalg.norm(p-E))
    sc=lambda uv:F/np.linalg.norm(b.onarm(uv,A)-b.cam[:3])
    ax=np.array([1402-986,232-113],float); ax/=np.hypot(*ax)
    print("   scales px/m: eye %.0f, gland %.0f, rod end %.0f"%(sc((986,113)),sc((1268,188)),sc((1402,232))))
    # perpendicular sizes in px (vertical extents times cos of the slope)
    c=abs(ax[0])
    for n,(uv,h) in {"inboard body dia (y 86-168 at x 1060)":((1060,130),(168-92)),"thin middle tube (x 1140, y 137-178)":((1140,155),(180-134)),"outboard body (x 1230, y 146-208)":((1230,176),(210-148)),"rod (x 1340, y 197-229)":((1340,214),(230-198))}.items():
        print("   %-44s %.0f mm"%(n,1000*h*c/sc(uv)))
print("DOOR and LEG details")
for n,uv,y in [("gooseneck bracket upper bolt",(1693,176),2.08),("gooseneck bracket lower bolt",(1694,203),2.08),("gooseneck bend, top",(1674,165),2.05),("rear hinge bracket at strut, bolts",(1487,215),2.09),("door mid bracket (rod end)",(1583,430),2.09),("door top edge above gooseneck",(1713,156),2.09),("door inner raised rim, inner line at kink",(1600,400),2.10),("black triangular bracket 1",(1585,167),2.06),("black triangular bracket 2",(1505,222),2.06),("block on the leg with hole",(1496,315),1.98),("upper torque link pin",(1464,360),1.92),("torque link apex pin",(1531,466),1.92),("lower torque link pin",(1459,576),1.92),("low door link upper bolt",(1538,577),1.95),("low door link lower bolts",(1563,659),2.05),("low door upper corner",(1595,608),2.08)]:
    show(n+" (|y|=%.2f)"%y,b.ony(uv,y))
