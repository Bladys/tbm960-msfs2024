import sys
src=open(sys.argv[2]+"/n2pd2.py",encoding="utf-8").read(); i=src.index("haut=np.array("); src=src[:i]+'exec(open(sys.argv[2]+"/surf.py",encoding="utf-8").read())\n'+src[i:].replace("n2pd.json","n2pd_c.json"); exec(src)
