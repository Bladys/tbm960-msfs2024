# prise descendue de 24 mm : les vues de pres a et b visent le nouveau milieu (meme regard)
_d=_n.array([.1405,-.503,.787]); _d=_d/_n.linalg.norm(_d)*24/25.4
for _k in "ab": _t=list(VUES[_k]); _t[1]=tuple(_n.array(_t[1])+_d); _t[2]=tuple(_n.array(_t[2])+_d); VUES[_k]=tuple(_t)
