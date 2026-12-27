import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from ferme import *
def atleft(u,l):
    p,d=ray(c,u,W,H); return p+d*((l-p[1])/d[1])
print('hinge strip at left .33:'); 
for n,u in (('fwd spike',(279.4,545)),('strip starts',(338.2,546)),('strip ends',(787.6,533)),('aft spike end',(865.6,530)),('door top aft corner of the joint',(823,536))): print('  ',n,atleft(u,.33).round(3))
print('fairing, left assumed'); 
for n,u,l in (('lower edge at the cut',(249.4,1252),.713),('lower edge',(347,1234.7),.66),('lower edge',(558.8,1205.3),.56),('lower edge',(678.8,1190.6),.50),('tip',(708.2,1180.3),.45),('jog end',(258.8,1190),.68),('jog start',(235.3,1164),.68),('joint widest',(235.3,1143.5),.67),('screw u1',(247,1105.3),.65),('screw u2',(303.8,1120.6),.65),('screw u3',(366.5,1131.8),.63),('screw u4',(429.4,1143),.61),('screw u5',(492.4,1152.4),.585),('screw u6',(590.6,1167),.535),('screw l1',(239.7,1161.8),.685),('screw l2',(270.6,1163.5),.68),('screw l3',(390.6,1179.4),.645),('screw l4',(549.7,1181),.565),('screw bottom',(259.7,1228),.70)):
    X=atleft(u,l); print('   %-24s left %.3f  arm %.3f  Z %.3f'%(n,l,X[0],X[2]))
# diameters
import math
for n,a,b in (('sight window',(273,811.8),(281.8,811.8)),('lock',(380.5,896.5),(390,896.5)),('lever disc',(395,897),(424,897)),('button',(1001.5,932),(1018.5,932)),('ring outer',(996,932),(1023.5,932)),('recess height mid',(460,882.5),(460,915)),('lever height',(480,887),(480,912))):
    A_,B_=skin(a),skin(b); print('   %-20s %.4f m'%(n,np.linalg.norm(A_-B_)))
