from m_cam2 import *
def L(c,b,**k):
    for n,p in k.items(): print("   %-22s %s b %.2f : u %.3f v %.3f"%(n.replace("_"," "),p,b,*plan_b(p,c,b)))
print("GAUCHE"); L(1,2.28,tube_centre=(898.5,309.3),tube_g=(887.3,309),tube_haut=(898.5,297.7),tube_bas=(898.5,320.5),alesage_g=(890.5,309),alesage_d=(906.5,309))
L(1,2.42,aile_haut=(888,322),aile_coin=(902,322),ame_coin=(905,327),ame_bord=(905.5,335),raie_claire_g=(900,335),raie_claire_d=(904.5,335))
L(1,2.62,vis1=(903.5,353)); L(1,.50,boulon1=(916,291)); L(1,1.38,boulon2=(911.5,317)); L(1,2.25,boulon3=(907,342.5))
L(1,3.0,rouge_ext=(880,350),aile_bord=(884,350)); L(1,1.0,creme_g=(921,315),creme_d=(926.5,315)); 
print("DROITE"); L(-1,2.28,tube_centre=(123,328.5),tube_haut=(124,318),tube_g=(113.5,329),tube_d=(134,333),alesage_g=(116.5,328),alesage_d=(128.5,328))
L(-1,2.42,aile_haut=(134.5,339),aile_coin=(121.5,341),ame_bord=(119.5,346)); L(-1,2.62,vis1=(127.5,370.5)); L(-1,3.95,vis2=(143,400)); L(-1,.50,boulon1=(90,313)); L(-1,1.38,boulon2=(105,338.5)); L(-1,2.25,boulon3=(118,363))
L(-1,3.0,rouge_ext=(152,363),aile_bord=(147.5,363)); L(-1,5.0,rouge_ext=(177,408),aile_bord=(172.5,408))
print("pli de la latte (raie) droite :"); L(-1,3.0,pli=(133,363)); L(-1,4.0,pli=(146,388))
