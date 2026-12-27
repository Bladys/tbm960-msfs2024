# photo seule, dans les pixels d'origine : autour.py x0 y0 x1 y1 grossissement sortie [sources]
from compare_sup import *
x0,y0,x1,y1,g=[float(a) for a in sys.argv[1:6]]; src=sys.argv[7].split(",") if len(sys.argv)>7 else ("06","07","7b","28","3l","03")
W_,H_=int((x1-x0)*g),int((y1-y0)*g); X,Y=np.meshgrid(x0+(np.arange(W_)+.5)/g,y0+(np.arange(H_)+.5)/g); q=np.stack([X.ravel(),Y.ravel()],1); a=photo(q,src).reshape(H_,W_,3); Image.fromarray(a.astype(np.uint8)).save(S+"vues/"+sys.argv[6],quality=94); print(W_,H_)
