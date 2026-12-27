# tout refaire apres une retouche de la forme : reperes du creux, construction par le chemin ordinaire, etiquette, controles, vues, images, puis planche
. "/h/TBM 980/TBM 960/TBM projet tempo/refonte/env.sh"; cd "/h/TBM 980/TBM 960/TBM projet tempo"; export LIMITE=1500; V=refonte/porte6/src/travail_prise/v4; B="H:/TBM 980/TBM 960/TBM projet tempo/$V"
$PY $V/prep.py
bl "$B/construit_v4.py" > $V/construit.log 2>&1; grep -n "PP_GARNITURE_HAUT\|total\|rror\|enregistre" $V/construit.log | cut -c1-200
bl "$B/etiq2.py" 2>&1 | tail -2 | tee $V/etiq2.log
bash $V/c2.sh 2>&1 | grep -v "bord ouvert\| comp " | tee $V/c2.log
[ "$1" = vite ] && exit; :
bl "$B/c2/rouge.py" > $V/c2/rouge.log 2>&1; bl "$B/c2/carte.py" > $V/c2/carte.log 2>&1
bl "$B/c2/vues.py" ras_bas,ras_haut,z_ras_bas,z_zoomf,pilote,ouv_siege,siege55,u_photo,zoom2,dehors3 1000 > $V/c2/v.log 2>&1
bl "$B/c2/deb.py" > $V/c2/deb.log 2>&1
bl "$B/ctl/rendu.py" m_pilote,m_ouverte,m_ouverte_bas,m_cabine 1100 > $V/r.log 2>&1
bl "$B/images_v4.py" a,b,c,d,f,za,zc 1400 > $V/i.log 2>&1; echo fini
