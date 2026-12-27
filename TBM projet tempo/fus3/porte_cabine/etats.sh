. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh"
D="$SP/fus3/porte_cabine"
for e in 0 .2 .4 .6 .8 1; do n=${e/./}; bash "$SP/fus3/voit.sh" porte_cabine centre=24,4,-214 dir=.80,.12,.59 large=120 nom=dehors_$n etat=cabine:$e taille=760 ech=12 > /dev/null 2>&1; bash "$SP/fus3/voit.sh" porte_cabine centre=20,4,-213 dir=-.93,.22,-.28 large=78 nom=dedans_$n etat=cabine:$e "seul=PC_,ESC_,RAMPE,CABINE_PLANCHER,CABINE_MUR_BAS_G,VITRE_HUBLOT_CADRE_F3,VITRE_HUBLOT_F3,PEAU_MI_G,KARMAN_" taille=760 ech=12 > /dev/null 2>&1; done
cd "$W/fus3/porte_cabine"; "$PY" - <<'PYE'
from PIL import Image
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_cabine/vues/"
for k in ("dehors","dedans"):
    I=[Image.open(D+"%s_%s.png"%(k,e)).convert("RGB") for e in ("0","2","4","6","8","1")]; w,h=I[0].size; R=Image.new("RGB",(3*w+12,2*h+6))
    for i,m in enumerate(I): R.paste(m,((i%3)*(w+6),(i//3)*(h+6)))
    R.save(D+"etats_%s.jpg"%k,quality=88); print(R.size)
PYE
