import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/trappes")
from mes import *
D={-1:np.array([-.2,-18.5]),1:np.array([19.9,-3.7])}
def aff(c,deg,b,L):
    print("--- c %+d plan b=%.2f"%(c,b))
    for n,p in L.items(): u,v=coupe_a("3l95vt",np.array(p,float)+D[c],c,-45.05-b,deg); print("   %-26s %s  u %5.2f  v %5.2f"%(n,p,u,v))
# plan de la face avant du crochet (b = .05), porte ouverte
aff(-1,77.4,.05,dict(axe=(66,264.5),axe_g=(57,264),axe_d=(74,264),axe_bas=(66,272),dehors1=(54,272),dehors2=(57,279),dehors3=(62,286),dehors4=(66,293),dehors5=(69,308),dehors6=(72,325),dehors7=(76,346),dehors8=(82,380),
  sep_haut=(71,281),sep2=(74,292),sep3=(76,305),sep4=(79,318),levre_pointe=(80,321),coin_noir_bas=(87,331),noir_d1=(76,264),noir_d2=(78,282),noir_d3=(80,300),noir_d4=(83,314),
  levre_g1=(80,330),levre_g2=(82,345),levre_g3=(85,365),levre_g4=(88,384)))
aff(1,87.0,.05,dict(axe=(930,238),axe_g=(920,238),axe_d=(940,238),dehors1=(943,240),dehors2=(941,252),dehors3=(938,262),dehors4=(936,275),dehors5=(935,290),dehors6=(936,310),dehors7=(937,330),dehors8=(938,350),
  sep_haut=(931,250),sep2=(927,258),sep3=(927.5,280),sep4=(927.5,296),coin_noir_bas=(922.5,306),noir_g1=(920,240),noir_g2=(920,262),noir_g3=(921.5,290),levre_d1=(928,300),levre_d2=(930,320),levre_d3=(931,345),levre_d4=(932,370)))
