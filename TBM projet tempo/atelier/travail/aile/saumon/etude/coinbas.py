import sys, io, contextlib
src=open(sys.argv[2]+"/cinq.py",encoding="utf-8").read(); src=src[:src.rindex('if __name__')]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
for q,v in ((240.3,6.9),(240.6,7.0),(240.8,7.08),(240.95,7.1),(241.1,7.02),(241.5,6.85),(240.1,6.55),(239.2,5.93),(238,5.27)): print((q,v),"a %.2f"%pt(np.array([q]),np.array([v]))[0,2])
sys.path.insert(0,sys.argv[1]); import cotes_aile as G; print("VIS_SAUMON a",np.round(np.asarray(G.VIS_SAUMON),2).tolist())
