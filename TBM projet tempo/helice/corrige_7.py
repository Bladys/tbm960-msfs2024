import os
p='helice/poser_marche.py'; s=open(p,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('{--colonnes:minmax(0,1.7fr) minmax(0,1.25fr) minmax(0,1fr) minmax(0,1.25fr);','{--colonnes:minmax(0,1.9fr) minmax(0,1.25fr) minmax(0,1fr) minmax(0,1.15fr);')
r('''manette: 0, drapeau: false, vite: false, avant: null }''','''manette: 0, drapeau: false, vite: false, avant: null, depuis: 0 }''')
r('''/* un film qui se joue : valeurs relevees, raccordees en douceur a l'etat d'avant */
const joue = film => { const e = Math.exp(-2.5 * MO.t); GRANDEURS.forEach((g, i) => { MO[g] = entre(film, MO.t, i + 1) + (MO.avant[g] - film[0][i + 1]) * (g === "itt" && film === MARCHE.depart ? Math.exp(-MO.t / 9) : e) }) };
const phase = e => { MO.etat = e; MO.t = 0; MO.avant = Object.fromEntries(GRANDEURS.map(g => [g, MO[g]])) };
''','''/* un film qui se joue a partir de l'instant « depuis » : valeurs relevees, raccordees en douceur a l'etat d'avant ; le regime garde sa proportion, pour ne jamais remonter pendant un arret */
const joue = film => {
  const d = MO.t - MO.depuis; GRANDEURS.forEach((g, i) => { const f0 = entre(film, MO.depuis, i + 1), f = entre(film, MO.t, i + 1); MO[g] = g === "np" && f0 > 5 ? f * (1 + (MO.avant.np / f0 - 1) * Math.exp(-d / 12)) : f + (MO.avant[g] - f0) * Math.exp(g === "itt" && film === MARCHE.depart ? -d / 9 : -2.5 * d) });
  MO.beta = Math.min(MO.beta, B.drapeau); MO.couple = Math.max(0, MO.couple);
};
const phase = (e, t = 0) => { MO.etat = e; MO.t = MO.depuis = t; MO.avant = Object.fromEntries(GRANDEURS.map(g => [g, MO[g]])) };
/* coupure : le film de l'arret commence au moment ou son Ng vaut celui du moteur */
const coupe_ = () => { let t = 0; while (t < 28 && entre(MARCHE.arret, t) > MO.ng) t += .05; MO.manette = 0; MO.drapeau = false; phase(MO.ng < 1 ? "arret" : "coupe", t); if (MO.ng < 1) MO.np = MO.couple = MO.ng = 0 };
''')
r('''if (MO.etat === "ralentit" && MO.ng < 59.5 && MO.np < 1260) phase("coupe") }''','''if (MO.etat === "ralentit" && MO.ng < 59.5 && MO.np < 1260) coupe_() }''')
r('''phase("ralentit") } else phase("coupe"); afficheMoteur(); reveille() });''','''phase("ralentit") } else coupe_(); afficheMoteur(); reveille() });''')
r('''  if (MO.etat === "coupe") return t < 3.5 ?''','''  if (MO.etat === "coupe") return MO.beta < 85 ?''')
r('''    const n = Math.min(reduit ? 12 : 24, Math.ceil(flou / (reduit ? 6 : 3))), plein = .97 - .42 * flou / 72,''','''    const n = Math.min(reduit ? 12 : 32, Math.ceil(flou / (reduit ? 4 : 1.5))), plein = .97 - .42 * flou / 72, g_ = grain_ = (grain_ + .618034) % 1,''')
r('''rotZ(etat.spin - flou * RAD * (k + .5) / n))''','''rotZ(etat.spin - flou * RAD * (k + g_) / n))''')
r('''let enCours = false, avantMoteur = 0;''','''let enCours = false, avantMoteur = 0, grain_ = 0;''')
open(p+'.neuf','w',encoding='utf-8',newline='\n').write(s); os.replace(p+'.neuf',p)
p='helice/essai_marche.mjs'; s=open(p,encoding='utf-8').read()
r('return { MARCHE, MO, entre, avanceMoteur, phase, angleDe }','return { MARCHE, MO, entre, avanceMoteur, phase, angleDe, coupe_ }')
r('''dit(saut < 1,''','''for (const quand of [4, 12, 25, 40, 50]) { Object.assign(MO, { beta: 86.1, np: 0, ng: 0, couple: 0, itt: 15, huile: 0, manette: 0 }); M.phase("depart"); av = { ...MO }; va(quand, suit); const av0 = r(MO.ng) + " %, " + Math.round(MO.np) + " tr/min"; M.coupe_(); let monte = 0, p = MO.np; va(45, () => { suit(); monte = Math.max(monte, MO.np - p); p = MO.np }); dit(MO.etat === "arret" && monte < .2, `coupure ${quand} s apres l'appui (Ng ${av0}) : l'helice ralentit sans jamais repartir (${r(monte)}), puis s'arrete`) }
dit(saut < 1,''')
open(p+'.neuf','w',encoding='utf-8',newline='\n').write(s); os.replace(p+'.neuf',p)
