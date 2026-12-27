# -*- coding: utf-8 -*-
"""Ajoute au modele de page du visionneur le moteur en marche : bloc de commandes, tableau de valeurs, calcul, flou des pales. Remplace ou s'arrete.
python poser_marche.py <modele d'origine> <modele a ecrire>"""
import os, re, sys
s = open(sys.argv[1], "rb").read().decode("utf-8"); nl = "\r\n" if "\r\n" in s else "\n"; s = s.replace("\r\n", "\n")


def r(a, b, n=1):
    global s
    k = s.count(a); assert k == n, (k, a[:110]); s = s.replace(a, b)


# ================================================================== apparence
r("""#v-faits{font-size:15px;""", """#b-marche{display:grid;align-content:start;gap:8px}
#b-marche button:disabled,#b-marche input:disabled,#b-pas button:disabled,#b-pas input:disabled,#tourne:disabled{opacity:.38;cursor:default}
#m-depart{background:var(--rouge)!important;color:#fff}#m-depart:hover{background:#a91a27!important}
#m-tableau{position:fixed;right:16px;top:72px;width:236px;background:rgb(23 25 27/.93);color:var(--craie);border-radius:6px;padding:10px 14px 13px;font-size:14px}
body:has(#liste:not([hidden])) #m-tableau{right:356px}
#m-phase{font-weight:600;line-height:1.3;min-height:2.6em;margin-bottom:5px}
#m-jauges{display:grid;gap:5px}
#m-jauges div{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 10px;align-items:baseline;line-height:1.3}
#m-jauges dt{color:var(--gris)}#m-jauges dd{font-variant-numeric:tabular-nums}
#m-jauges i{grid-column:1/-1;height:4px;border-radius:2px;background:linear-gradient(90deg,var(--or) var(--p,0%),#3b3f43 var(--p,0%))}
#m-source{color:var(--gris);font-size:13px;line-height:1.35}
@media(min-width:1081px){
[data-avion][data-sujet=ensemble] #pupitre{--colonnes:minmax(0,1.9fr) minmax(0,1.25fr) minmax(0,1fr) minmax(0,1.15fr);grid-template-rows:auto 1fr;row-gap:14px}
[data-avion][data-sujet=ensemble] #b-fus{grid-area:1/1/3/2}[data-avion][data-sujet=ensemble] #b-capot{grid-area:1/2}[data-avion][data-sujet=ensemble] #b-marche{grid-area:2/2}
[data-avion][data-sujet=ensemble] #b-montage{grid-area:1/3/3/4}[data-avion][data-sujet=ensemble] #b-vues{grid-area:1/4/3/5}
[data-sujet=helice] #pupitre{--colonnes:minmax(0,1.6fr) minmax(0,1.05fr) minmax(0,1.05fr) minmax(0,1fr)}
}
#v-faits{font-size:15px;""")
r("""#pupitre .bloc{display:none;min-height:176px}""", """#m-tableau{position:static;width:auto;background:none;padding:0}#m-phase{min-height:0}#m-jauges{grid-template-columns:repeat(2,minmax(0,1fr));gap:6px 20px}
#pupitre .bloc{display:none;min-height:176px}""")

# ================================================================== commandes
r("""<button role="tab" aria-selected="false" data-bloc="b-fus" data-pour="ensemble fuselage">Portes</button>""", """<button role="tab" aria-selected="false" data-bloc="b-marche" data-pour="ensemble helice">Marche</button><button role="tab" aria-selected="false" data-bloc="b-fus" data-pour="ensemble fuselage">Portes</button>""")
r("""<div class="bloc" id="b-fus" data-pour="ensemble fuselage"></div>
""", """<div class="bloc" id="b-marche" data-pour="ensemble helice">
<div class="boutons"><button id="m-depart">Démarrer le moteur</button><button id="m-vite" aria-pressed="false" title="Fait passer le temps quatre fois plus vite">Temps × 4</button><button id="m-drapeau" aria-pressed="false" disabled title="GND FEATHER : pales en drapeau, moteur au ralenti">Drapeau au sol</button></div>
<div class="curseur"><div class="ligne"><label for="m-manette">Manette des gaz</label><output id="v-manette" for="m-manette">ralenti</output></div><input type="range" id="m-manette" min="-25" max="100" step="1" value="0" disabled></div>
<div id="m-tableau" hidden><p id="m-phase" role="status"></p>
<dl id="m-jauges"><div><dt>Hélice</dt><dd id="j-np"></dd><i></i></div><div><dt>Couple</dt><dd id="j-couple"></dd><i></i></div><div><dt>Générateur (Ng)</dt><dd id="j-ng"></dd><i></i></div><div><dt>Température (ITT)</dt><dd id="j-itt"></dd><i></i></div><div><dt>Pression d'huile</dt><dd id="j-huile"></dd><i></i></div><div><dt>Pas des pales</dt><dd id="j-beta"></dd><i></i></div></dl></div>
<p id="m-source">Départ et arrêt : valeurs relevées sur des films du TBM 960. Entre les deux : calcul avec les réglages du paquet MSFS.</p>
</div>
<div class="bloc" id="b-fus" data-pour="ensemble fuselage"></div>
""")

# ================================================================== calcul : avant la boucle d'image
r("""/* ------------------------------------------------------------------ boucle : on ne dessine que si quelque chose bouge */
""", """/* ------------------------------------------------------------------ moteur en marche
   Depart et arret : valeurs relevees image par image sur des films du TBM 960, lignes [t, Ng, regime, couple, ITT, huile, pas]. Entre les deux : calcul avec les tables du paquet.
   Ligne de donnees ecrite par marche_visionneur.py, ne pas la modifier a la main */
const MARCHE = null;
const entre = (t, x, j = 1) => { let i = 1; while (i < t.length - 1 && t[i][0] < x) i++; const a = t[i - 1], b = t[i]; return a[j] + (b[j] - a[j]) * borne((x - a[0]) / (b[0] - a[0]), 0, 1) };
const MO = { etat: "arret", t: 0, ng: 0, np: 0, couple: 0, itt: 15, huile: 0, beta: B.drapeau, manette: 0, drapeau: false, vite: false, avant: null, depuis: 0 }, GRANDEURS = ["ng", "np", "couple", "itt", "huile", "beta"];
/* angle ou l'helice absorbe ce couple (ramene a 1 925 tr/min), au-dessus de 4 degres : la courbe y monte toujours */
const angleDe = k => { const t = MARCHE.traine.filter(x => x[0] >= 4); let i = 1; while (i < t.length - 1 && t[i][1] < k) i++; const a = t[i - 1], b = t[i]; return a[0] + (b[0] - a[0]) * borne((k - a[1]) / (b[1] - a[1]), 0, 1) };
/* un petit pas de temps : Ng suit la manette, le couple suit Ng, le regulateur ouvre le pas pour tenir 1 925 tr/min */
function pasMoteur(h) {
  const m = MO.manette, v = borne((entre(MARCHE.manette, m) - MO.ng) * 1.1, -entre(MARCHE.baisse, MO.ng), entre(MARCHE.hausse, MO.ng)); MO.ng += v * h; MO.couple = 100 * entre(MARCHE.ng, MO.ng) * entre(MARCHE.np, MO.np);
  const k = (MO.np / 1925) ** 2, inertie = 10 * MARCHE.inertie * Math.PI / 30 / 2442, mini = m < 0 ? 11 + m * (11 - B.inversion) / 25 : 11; let but_, lent;
  if (MO.drapeau) [but_, lent] = [B.drapeau, 27]; else if (MO.beta > 35.5) [but_, lent] = [mini, MO.beta > 80 ? 2.7 : MO.beta > 60 ? 5.5 : MO.beta > 44 ? 4.5 : 2.3];
  else [but_, lent] = [m < 0 ? mini : borne(angleDe((MO.couple - (1925 - MO.np) * inertie * 25) / Math.max(k, .02)), mini, 40), MO.np < 1500 && m >= 0 ? 8 : 15];
  MO.beta += borne(but_ - MO.beta, -lent * h, lent * h); MO.np = Math.max(0, MO.np + (MO.couple - entre(MARCHE.traine, MO.beta) * k) / inertie / 10 * h);
  MO.itt += (entre(MARCHE.itt, MO.ng) + 9 * Math.max(v, -4) - MO.itt) * h / .6; MO.huile = entre(MARCHE.huile, MO.ng);
}
/* un film qui se joue a partir de l'instant « depuis » : valeurs relevees, raccordees en douceur a l'etat d'avant ; le regime garde sa proportion, pour ne jamais remonter pendant un arret */
const joue = film => {
  const d = MO.t - MO.depuis, np = MO.np; GRANDEURS.forEach((g, i) => { const f0 = entre(film, MO.depuis, i + 1), f = entre(film, MO.t, i + 1); MO[g] = g === "np" && f0 > 5 ? f * (1 + (MO.avant.np / f0 - 1) * Math.exp(-d / 12)) : f + (MO.avant[g] - f0) * Math.exp(g === "itt" && film === MARCHE.depart ? -d / 9 : -2.5 * d) });
  MO.beta = Math.min(MO.beta, B.drapeau); MO.couple = Math.max(0, MO.couple); if (film === MARCHE.arret) MO.np = Math.min(np, MO.np);
};
const phase = (e, t = 0) => { MO.etat = e; MO.t = MO.depuis = t; MO.avant = Object.fromEntries(GRANDEURS.map(g => [g, MO[g]])) };
/* coupure : le film de l'arret commence au moment ou son Ng vaut celui du moteur */
const coupe_ = () => { let t = 0; while (t < 28 && entre(MARCHE.arret, t) > MO.ng) t += .05; MO.manette = 0; MO.drapeau = false; phase(MO.ng < 1 ? "arret" : "coupe", t); if (MO.ng < 1) MO.np = MO.couple = MO.ng = 0 };
function avanceMoteur(dt) {
  const d = Math.min(.1, dt) * (MO.vite ? 4 : 1); MO.t += d;
  if (MO.etat === "prepare") { MO.beta = Math.min(B.drapeau, MO.beta + 55 * d); if (MO.beta >= B.drapeau) phase("depart") }
  else if (MO.etat === "depart") { joue(MARCHE.depart); if (MO.t >= MARCHE.depart.at(-1)[0]) phase("marche") }
  else if (MO.etat === "coupe") { joue(MARCHE.arret); if (MO.t >= MARCHE.arret.at(-1)[0]) { phase("arret"); MO.np = MO.ng = MO.couple = 0 } }
  else if (MO.etat !== "arret") { for (let r = d; r > 1e-6; r -= .005) pasMoteur(Math.min(r, .005)); if (MO.etat === "ralentit" && MO.ng < 59.5 && MO.np < 1260) coupe_() }
}
const motMoteur = () => {
  const t = MO.t, m = MO.manette; if (MO.etat === "arret") return "Moteur arrêté, pales en drapeau"; if (MO.etat === "prepare") return "Les pales vont au drapeau"; if (MO.etat === "ralentit") return "Retour au ralenti avant la coupure";
  if (MO.etat === "coupe") return MO.beta < 85 ? "Carburant coupé : les pales passent en drapeau" : "L'hélice s'arrête sur son élan"; if (MO.etat === "depart") return t < 9.5 ? "Démarreur seul : la turbine prend de la vitesse" : t < 13 ? "Carburant, puis allumage" : t < 32.2 ? "Flamme et démarreur : la turbine accélère" : t < 37 ? "Démarreur coupé : les pales quittent le drapeau" : "Les pales vont au petit pas, l'hélice accélère";
  return MO.drapeau ? "Drapeau au sol, moteur au ralenti" : MO.beta > 36 ? "Les pales quittent le drapeau" : m < 0 ? "Inversion : l'hélice freine l'avion" : MO.np > 1900 ? "Régime tenu à 1\\u202f925 tr/min : le pas suit la puissance" : m > 0 ? "Montée en régime" : MO.np > 1180 ? "Retour au ralenti" : "Ralenti";
};
/* flou des pales : angle balaye pendant une pose d'un soixantieme de seconde, au plus l'ecart entre deux pales ; plus vite, la rotation montree ralentit, sinon l'image donnerait une helice qui saute */
const balaye = () => MO.np > 20 ? Math.min(72, MO.np / 10) : 0, tourMontre = () => { const f = balaye(), w = MO.np * 6; return f <= 24 ? w : 1440 + (50 - 1440) * (f - 24) / 48 };
const texte_ = (e, v) => { if (e.textContent !== v) e.textContent = v };
function afficheMoteur() {
  const on = MO.etat !== "arret", prete = MO.etat === "marche", m = MO.manette, J = [["np", MO.np, 2000, nb(Math.round(MO.np / 5) * 5, 0) + " tr/min"], ["couple", MO.couple, 100, nb(MO.couple, 0) + " %"], ["ng", MO.ng, 104, nb(MO.ng) + " %"], ["itt", MO.itt, 900, nb(MO.itt, 0) + " °C"], ["huile", MO.huile, 135, nb(MO.huile, 0) + " psi"], ["beta", MO.beta - B.inversion, B.drapeau - B.inversion, nb(MO.beta) + "°"]];
  for (const [g, v, max, t] of J) { const e = $("#j-" + g); texte_(e, t); e.nextElementSibling.style.setProperty("--p", borne(v / max * 100, 0, 100).toFixed(1) + "%") } texte_($("#m-phase"), motMoteur());
  texte_($("#m-depart"), on && !["ralentit", "coupe"].includes(MO.etat) ? "Arrêter le moteur" : on ? "Arrêt en cours" : "Démarrer le moteur"); $("#m-depart").disabled = ["ralentit", "coupe"].includes(MO.etat); $("#m-manette").disabled = !prete; $("#m-drapeau").disabled = !prete || m !== 0; $("#m-drapeau").setAttribute("aria-pressed", MO.drapeau);
  if (+$("#m-manette").value !== m) $("#m-manette").value = m; $("#m-manette").style.setProperty("--piste", `linear-gradient(90deg,var(--or) 0 20%,var(--craie) 20% ${20 + Math.max(0, m) * .8}%,#4a4e52 0)`); texte_($("#v-manette"), MO.etat === "depart" || MO.etat === "prepare" ? "attendre le ralenti" : !m ? "ralenti" : m < 0 ? "inversion, " + nb(-m * 4, 0) + " %" : nb(m, 0) + " %");
  for (const e of [$("#pas"), ...$$("[data-pas]"), $("#cycle"), $("#tourne")]) e.disabled = on;
}

/* ------------------------------------------------------------------ boucle : on ne dessine que si quelque chose bouge */
""")
r("""  if (opt.cycle) { opt.cycle += dt;""", """  if (MO.etat !== "arret") { avanceMoteur(borne((t - avantMoteur) / 1000, 0, .1)); etat.beta = but.beta = MO.beta; etat.spin = (etat.spin + tourMontre() * RAD * dt) % (2 * Math.PI); redresse = false; suite = true; affichePas(); afficheMoteur() } avantMoteur = t;
  if (opt.cycle) { opt.cycle += dt;""")
r("""let enCours = false;
function image(t) {""", """let enCours = false, avantMoteur = 0, grain_ = 0;
function image(t) {""")
r("""  if (opt.tourne) { redresse = false;""", """  if (opt.tourne && MO.etat === "arret") { redresse = false;""")
r("""const arreteCycle = () => { opt.cycle = 0; $("#cycle").setAttribute("aria-pressed", "false") };
""", """const arreteCycle = () => { opt.cycle = 0; $("#cycle").setAttribute("aria-pressed", "false") };
$("#m-depart").addEventListener("click", () => { arreteCycle(); if (opt.tourne) $("#tourne").click(); if (MO.etat === "arret") { MO.beta = etat.beta; MO.manette = 0; MO.drapeau = false; $("#m-tableau").hidden = false; phase("prepare") } else if (MO.etat === "marche" && MO.ng > 50) { MO.manette = 0; MO.drapeau = false; phase("ralentit") } else coupe_(); afficheMoteur(); reveille() });
$("#m-manette").addEventListener("input", e => { const v = +e.target.value; MO.manette = Math.abs(v) < 2 ? 0 : v; if (MO.manette) MO.drapeau = false; afficheMoteur(); reveille() });
$("#m-drapeau").addEventListener("click", () => { MO.drapeau = !MO.drapeau; afficheMoteur(); reveille() }); $("#m-vite").addEventListener("click", e => { MO.vite = !MO.vite; e.currentTarget.setAttribute("aria-pressed", MO.vite); reveille() });
""")

# ================================================================== dessin : ombre, pales nettes ou floues
r("""if (visible(i) && p.a !== "V" && fondu(p) < .5) trace(p, i, q.u, q, gl.TRIANGLES) }); gl.disable(gl.POLYGON_OFFSET_FILL);""", """if (visible(i) && p.a !== "V" && fondu(p) < .5 && !(flou > 12 && p.g === "PALES")) trace(p, i, q.u, q, gl.TRIANGLES) }); gl.disable(gl.POLYGON_OFFSET_FILL);""")
r("""function rendu() {
  const K = camera(),""", """function rendu() {
  const flou = opt.mailles ? 0 : balaye(), K = camera(),""")
r("""  P.forEach((p, i) => { if (visible(i) && p.a !== "V") peint(p, i) }); gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE);
""", """  P.forEach((p, i) => { if (visible(i) && p.a !== "V" && !(flou > 2 && p.g === "PALES")) peint(p, i) }); gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE);
""")
r("""  /* vitres : apres tout le reste,""", """  /* pales en rotation : la meme pale dessinee a plusieurs angles de la pose, chaque fois un peu transparente */
  if (flou > 2) {
    const n = Math.min(reduit ? 12 : 32, Math.ceil(flou / (reduit ? 1.5 : .6))), plein = .97 - .42 * flou / 72, g_ = grain_ = (grain_ + .618034) % 1, l = P.map((p, i) => i).filter(i => P[i].g === "PALES" && visible(i)); q = prog.forme; gl.useProgram(q.p); jeu = null; gl.enable(gl.BLEND); gl.enable(gl.CULL_FACE); gl.depthMask(false); gl.blendColor(0, 0, 0, 1 - (1 - plein) ** (1 / n)); gl.blendFunc(gl.CONSTANT_ALPHA, gl.ONE_MINUS_CONSTANT_ALPHA);
    for (let k = 0; k < n; k++) { q.spin = mul(CALAGE, rotZ(etat.spin - flou * RAD * (k + g_) / n)); for (const i of l) peint(P[i], i) } q.spin = spin; gl.depthMask(true); gl.disable(gl.CULL_FACE); gl.disable(gl.BLEND); gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE);
  }
  /* vitres : apres tout le reste,""")
r("""affichePas(); afficheTrain(); for (const [c] of [...OUVRANTS, ...GOUV])""", """affichePas(); afficheMoteur(); afficheTrain(); for (const [c] of [...OUVRANTS, ...GOUV])""")
r('''b > 80 ? "drapeau" : b >= B.petit + .3 ? "en vol" :''', '''b > 80 ? "drapeau" : b >= B.petit + .3 ? MO.etat === "marche" && !MO.drapeau && b < 41 ? "puissance" : MO.etat !== "arret" ? "en route" : "en vol" :''')
with open(sys.argv[2] + ".neuf", "wb") as f: f.write(s.replace("\n", nl).encode("utf-8"))
os.replace(sys.argv[2] + ".neuf", sys.argv[2]); print("modele de page ecrit :", len(s), "caracteres")
