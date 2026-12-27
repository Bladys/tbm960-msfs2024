import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from m_arriere900 import *
P=[(1046,440),(1052,435),(1085,430.5),(1106,431.5),(1118,436),(1121,439),(1104,447),(1075,452),(1050,456)]
for i,x in enumerate(cams):
    tf=dict(zip(NOMS,x[N:]))["tf"]; print("camera",i," ".join("(%d,%d) a%.2f u%.2f"%(*p,*inv(x,p,.74,1,tf,(-85,5.2))) for p in P))
