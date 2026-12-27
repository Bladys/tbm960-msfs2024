import sys, json; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/relecture_nez/helice")
from surpale import *
C,V=cadre30("n330kt",3000)
# quelle pale : essaie les cinq
def quel(k,uv,V):
    r=[]
    for p in range(5):
        try: s=sur(V,k,p,uv)
        except Exception as e: s=None
        if s: r.append((p,s))
    return r
H=(1350,150); B=(1250,1750)
for nom,o,pts in (("haut",H,dict(logo=(205,550),logo_haut=(222,484),logo_bas=(196,617),logo_g=(162,556),logo_d=(248,545),fin_filet=(48,646),bord_boot_ext=(55,652),bord_boot_int=(110,650),clair=(75,662),bande1_BA=(243,80),bande1b=(395,45),noir_BA=(232,103),blanc_BA=(207,137),blanc_d=(395,123))),
                  ("bas",B,dict(jaune=(319,669),jaune_g=(288,671),jaune_d=(350,667),boot_fin_BA=(120,464),boot_fin_int=(190,467),boot_int_haut=(215,250),tapis_fin=(130,437),tapis_int=(168,430)))):
    for n,(x,y) in pts.items(): print(nom,n,quel("n330kt",(o[0]+x,o[1]+y),V))
c=json.load(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/constats/helice.json",encoding="utf-8"))["ecarts"]
for i in (0,1,7,8,9,10): print(i+1,c[i]["titre"],"|",c[i]["ecart_estime"],"|",c[i]["correction"],"|",c[i]["constat"][:900]); print()
