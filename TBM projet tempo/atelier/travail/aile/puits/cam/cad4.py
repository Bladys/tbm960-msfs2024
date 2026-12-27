import numpy as np, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import cam_cad as c
from ri2 import zlow
v=np.load("verin_fit2.npy"); c.cam=v[:7]
conv=lambda q:(43.25-q[0]/.0254,abs(q[1])/.0254,39.8203*q[2]-.9306*q[0]-58.68)
def show(n,q): print("  %-44s arm %.3f |y| %.3f z %.3f | a %.1f x %.1f y %.1f"%(n,q[0],-q[1],q[2],*conv(q)))
print("REAR SPAR WEB (plane arm 5.33) : boss and ribs")
for n,uv in [("boss, left rim",(938,112)),("boss, lower rim",(950,150)),("vertical stiffener inboard, top",(845,95)),("vertical stiffener inboard, foot",(849,167)),("lower web line, inboard end",(727,130)),("rib up-left A root",(895,86)),("rib up-left B root",(925,79)),("rib left root",(853,142)),("curved rib foot",(929,174)),("rib down foot",(949,174)),("stiffener outboard foot",(1040,177)),("light web panel left (1210)",(1065,75)),("light web panel right",(1105,68))]: show(n,c.onarm(uv,5.33))
print("PIPES, plane arm 5.27")
for n,uv in [("fitting at eye end, pipe",(985,79)),("pipe 1 start",(957,75)),("pipe 2 to inboard union",(1048,88)),("switch/fitting 1 on body",(1090,107)),("pipe 3 high point",(1100,72)),("pipe 3 bend",(1140,85)),("pipe 3 end elbow",(1213,115)),("switch/fitting 2 on body",(1215,143))]: show(n,c.onarm(uv,5.27))
print("OTHER")
show("hanging green lug near the strut (arm 5.30)",c.onarm((1337,175),5.30)); show("white cylinder by the strut (arm 5.20)",c.onarm((1380,130),5.20))
print("DOOR / LEG FITTINGS")
for n,uv,y in [("fwd gooseneck: upper bolt",(1693,176),2.08),("fwd gooseneck: lower bolt",(1694,203),2.08),("fwd gooseneck: end toward the wing",(1662,170),2.04),("aft hinge bracket bolts, upper",(1487,213),2.08),("door mid bracket",(1583,432),2.08),("block on the leg (hole)",(1496,315),1.95),("upper torque-link pin",(1464,360),1.90),("torque-link apex",(1531,466),1.91),("lower torque-link pin",(1459,576),1.92),("low-door bracket upper bolt",(1538,577),1.96),("low-door bracket middle bolt",(1542,620),2.02),("low-door bracket lower bolt",(1563,659),2.05),("low door upper edge, fwd",(1595,608),2.08),("low door lower fwd corner",(1676,908),2.08),("fork collar top",(1441,556),1.91),("strut lower collar rim",(1441,391),1.90),("axle end inboard",(1408,816),1.80)]: show(n+" |y|=%.2f"%y,c.ony(uv,y))
# actuator closure
O=np.array([1.894,1.197]); E=np.array([1.204,1.062]); th=np.radians(87.8)
print("CLOSURE (plane of the swing at arm 5.25)")
for ly in (1.93,1.944,1.957):
    for lz in (1.035,1.050):
        r=np.array([ly,lz])-O
        # rotate down -> inboard
        def pos(t): 
            ct,st=np.cos(t),np.sin(t); return O+np.array([r[0]*ct+r[1]*st, -r[0]*st+r[1]*ct])
        L=[np.linalg.norm(pos(th*k/4)-E) for k in range(5)]
        q=pos(th); print("  pin |y| %.3f z %.3f: radius %.3f m; length at 0/25/50/75/100%% of the swing %s; stroke %.3f; retracted pin |y| %.3f z %.3f"%(ly,lz,np.hypot(*r),np.round(L,3),L[0]-L[-1],*q))
