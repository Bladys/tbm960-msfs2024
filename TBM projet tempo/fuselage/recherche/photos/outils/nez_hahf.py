import numpy as np, importlib.util, os
D=os.path.dirname(os.path.abspath(__file__))
def load(n):
    s=importlib.util.spec_from_file_location(n,os.path.join(D,n+".py")); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
an=load("angles"); c1=an.Cam(np.load(os.path.join(D,"cam_hahf.npy")),1920,1280)
W=np.array([[0.10,.149],[.2,.246],[.3,.33],[.7,.567],[1.5,1.081],[1.6,1.125],[1.75,1.191],[2,1.265],[2.25,1.292],[2.5,1.309],[2.75,1.331],[3,1.34],[3.25,1.344],[3.4,1.344],[5.75,1.34],[6,1.296],[6.25,1.265],[6.5,1.217]])
hw=lambda X: np.interp(X,W[:,0],W[:,1])/2
def skin(x,y,k=1.0,cam=c1):
    X=2.
    for _ in range(15): q=cam.planeY(x,y,k*hw(X)); X=q[0]
    return q
if __name__=="__main__":
    F=[("front cowl seam mid",826,1190,1),("front cowl seam top",829,1061,.55),("front cowl seam low",824,1308,.95),("rear cowl seam mid",1159.5,1150,1),("rear cowl seam top",1150.6,1042.6,.35),("rear cowl seam low",1157,1280,.95),
     ("flat latch 1 front",845.5,1212,1),("flat latch 1 rear",884.7,1212,1),("vertical latch top",992,1210,1),("vertical latch bottom",992,1227,1),("flat latch 2 front",1098.5,1218,1),("flat latch 2 rear",1137.7,1218,1),("split line at front seam",826,1230,1),("split line at rear seam",1159,1238,1),
     ("front seam fastener A",819.5,1092,.8),("front seam fastener B",816,1146.6,.98),("front seam fastener C",817,1174,1),("front seam pair D fwd",819.5,1247,1),("front seam pair D aft",829,1247,1),("front seam pair E fwd",822.6,1309,.95),("front seam pair E aft",832,1309,.95),("front seam pair F fwd",826.7,1359,.8),("front seam pair F aft",836,1359,.8),("rear seam screw",1153,1257,1),
     ("scoop front",1065.7,1183,1),("scoop rear",1081,1181,1),("NACA inlet front tip",896.6,1335,.85),("NACA inlet rear top",976,1323,.88),("NACA inlet rear bottom",979,1344,.8),("GPU placard front",1104,1322,.88),("GPU placard rear",1141,1322,.88),("screw aft of GPU placard",1150.6,1325,.88),
     ("baggage door front edge",1179.3,1190,1),("baggage door rear edge",1310.2,1190,1),("baggage door top edge",1245,1114.6,.90),("hinge strip front",1203,1114,.90),("hinge strip rear",1290,1114,.90),("door latch front, fwd end",1187,1258.6,1),("door latch front, aft end",1203,1258.6,1),("key lock",1272,1260.6,1),("door latch rear, fwd end",1281.5,1260.6,1),("door latch rear, aft end",1297.7,1260.6,1),("windshield base on skin line",1312,1035,.3)]
    for n,x,y,k in F: print("  %-28s X %.3f Y %.3f Z %+.3f"%(n,*skin(x,y,k)))
