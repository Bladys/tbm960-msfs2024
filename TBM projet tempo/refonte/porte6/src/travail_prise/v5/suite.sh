# tout refaire apres une retouche de la forme : reperes du creux, construction par le chemin ordinaire, etiquette, controles, vues, images, puis planche
. "/h/TBM 980/TBM 960/TBM projet tempo/refonte/env.sh"; cd "/h/TBM 980/TBM 960/TBM projet tempo"; export LIMITE=1500; V=refonte/porte6/src/travail_prise/v5; B="H:/TBM 980/TBM 960/TBM projet tempo/$V"
bl "$B/run.py" "$B/c2/rouge.py" > $V/c2/rouge.log 2>&1; bl "$B/run.py" "$B/c2/carte.py" > $V/c2/carte.log 2>&1
bl "$B/run.py" "$B/c2/vues.py" ras_bas,ras_haut,z_ras_bas,z_zoomf,pilote,ouv_siege,siege55,u_photo,zoom2,dehors3 1000 > $V/c2/v.log 2>&1
bl "$B/run.py" "$B/ctl/rendu.py" m_pilote,m_ouverte,m_ouverte_bas,m_cabine 1100 > $V/r.log 2>&1
bl "$B/run.py" "$B/images_v5.py" a,b,c,d,f,za,zc 1400 > $V/i.log 2>&1; echo fini
