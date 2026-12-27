# Adapte la visionneuse au train avant (et prepare le fuselage)
S="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/"
p=S+"visionneur_modele.html"; s=open(p,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
r('<title>TBM 960 : hélice, moteur et capot</title>','<title>TBM 960 : hélice, moteur, capot et train avant</title>')
r("moteur PT6E-66XT et ses accessoires, capot, prise d'air et échappements.\">","moteur PT6E-66XT et ses accessoires, capot, prise d'air et échappements, train avant et son mécanisme.\">")
r('#sujets{display:flex;gap:2px;margin-top:12px;width:max-content;max-width:100%;pointer-events:auto;background:var(--noir);border-radius:4px;overflow:hidden}','#sujets{display:flex;gap:2px;margin-top:12px;width:max-content;max-width:100%;pointer-events:auto;background:var(--noir);border-radius:4px;overflow:auto hidden;scrollbar-width:none}')
r('#sujets button{color:var(--craie);border-radius:0;padding:0 15px;min-height:42px}','#sujets button{flex:none;color:var(--craie);border-radius:0;padding:0 15px;min-height:42px}')
r('[data-sujet=moteur] #pupitre,[data-sujet=capot] #pupitre{--colonnes:minmax(0,1.3fr) minmax(0,1fr) minmax(0,1.2fr)}','[data-sujet=moteur] #pupitre,[data-sujet=capot] #pupitre{--colonnes:minmax(0,1.3fr) minmax(0,1fr) minmax(0,1.2fr)}\n[data-sujet=train] #pupitre{--colonnes:minmax(0,2fr) minmax(0,1fr) minmax(0,1.3fr)}')
r('#b-montage,#b-capot{display:grid;align-content:start}','#b-montage,#b-capot,#b-train{display:grid;align-content:start}\n#b-train{grid-template-columns:1fr 1fr;gap:2px 28px}\n#b-train .large{grid-column:1/-1}')
r('<header><h1 id="titre">Nez du TBM 960</h1><p id="sous-titre">Hélice, moteur et capot</p>','<header><h1 id="titre">Nez du TBM 960</h1><p id="sous-titre">Hélice, moteur, capot et train avant</p>')
r('<button data-sujet="capot" aria-pressed="false">Capot</button></nav>','<button data-sujet="capot" aria-pressed="false">Capot</button><button data-sujet="train" aria-pressed="false">Train avant</button></nav>')
r('<button role="tab" aria-selected="false" data-bloc="b-montage">Montage</button>','<button role="tab" aria-selected="false" data-bloc="b-train" data-pour="train">Train</button><button role="tab" aria-selected="false" data-bloc="b-montage">Montage</button>')
r('''<div class="bloc" id="b-montage">''','''<div class="bloc" id="b-train" data-pour="train">
<div class="large"><div class="ligne"><label for="relevage">Relevage</label><output class="v-relevage" for="relevage"></output></div><input type="range" id="relevage" class="relevage" min="0" max="100" step="0.5" value="100"></div>
<div class="boutons large"><button data-train="rentre">Rentré</button><button data-train="vol">Sorti, en vol</button><button data-train="pose">Avion posé</button><button id="manoeuvre" aria-pressed="false">Manœuvre en boucle</button></div>
<div><div class="ligne"><label for="braquage">Direction</label><output id="v-braquage" for="braquage"></output></div><input type="range" id="braquage" min="-28" max="28" step="0.5" value="0"></div>
<div><div class="ligne"><label for="enfonce">Amortisseur</label><output id="v-enfonce" for="enfonce"></output></div><input type="range" id="enfonce" min="0" max="100" value="0"></div>
<div class="boutons large"><button id="roule" aria-pressed="false">Faire tourner la roue</button><button id="phare" aria-pressed="false">Allumer le phare</button></div>
</div>
<div class="bloc" id="b-montage">''')
r('<div data-pour="ensemble helice"><div class="ligne"><label for="coupe">','<div data-pour="ensemble"><div class="ligne"><label for="relevage2">Train avant</label><output class="v-relevage" for="relevage2"></output></div><input type="range" id="relevage2" class="relevage" min="0" max="100" step="0.5" value="100"></div>\n<div data-pour="helice"><div class="ligne"><label for="coupe">')
# ---------------------------------------------------------------- articulations
r('''function articule(os) {
  const a = ART[os]; if (!a) return null;
  if (os === "BOUCHON") return mul(tra(...a.chemin.reduce((s, [x, y, z, ...t]) => plus(s, [x, y, z], lisse(t, etat.bouchon)), [0, 0, 0])), autour(a.p, a.a, a.g * lisse(a.t, etat.bouchon)));
  const m = autour(a.p, a.a, a.g * lisse(a.t, etat.porte)); return a.parent ? mul(articule(a.parent), m) : m;
}''','''/* mouvement releve image par image : quaternion et deplacement de l'origine, interpoles entre deux releves */
const releve = ({ p, s, q }, x) => {
  let i = 0; while (i < s.length - 2 && x > s[i + 1]) i++; const f = borne((x - s[i]) / (s[i + 1] - s[i]), 0, 1), v = [0, 1, 2, 3, 4, 5, 6].map(k => q[i * 7 + k] * (1 - f) + q[i * 7 + 7 + k] * f), l = Math.hypot(v[0], v[1], v[2], v[3]), [a, b, c, w] = v.map(e => e / l);
  const m = [1 - 2 * (b * b + c * c), 2 * (a * b + c * w), 2 * (a * c - b * w), 0, 2 * (a * b - c * w), 1 - 2 * (a * a + c * c), 2 * (b * c + a * w), 0, 2 * (a * c + b * w), 2 * (b * c - a * w), 1 - 2 * (a * a + b * b), 0];
  return new Float32Array([...m, ...[0, 1, 2].map(k => p[k] + v[4 + k] - m[k] * p[0] - m[4 + k] * p[1] - m[8 + k] * p[2]), 1]);
};
const TR = META.train.axe ? META.train : null, COURSE = TR ? TR.detente + TR.ecrasement : 1;
/* grandeur que suit chaque mouvement ; la direction s'efface des que la jambe quitte sa position verrouillee */
const VALEUR = { train: () => etat.sortie < 1 ? etat.sortie / 2 : .5 + (etat.enfonce + TR.detente) / COURSE / 2, braquage: () => etat.braquage * borne((etat.sortie - .7) / .3, 0, 1) };
function articule(os) {
  const a = ART[os]; if (!a) return null; const x = VALEUR[a.v] ? VALEUR[a.v]() : etat[a.v];
  const m = a.q ? releve(a, x) : a.chemin ? mul(tra(...a.chemin.reduce((s, [i, j, k, ...t]) => plus(s, [i, j, k], lisse(t, x)), [0, 0, 0])), autour(a.p, a.a, a.g * lisse(a.t, x))) : autour(a.p, a.a, a.t ? a.g * lisse(a.t, x) : a.g * x);
  const q = a.parent && articule(a.parent); return q ? mul(q, m) : m;
}''')
# ---------------------------------------------------------------- etat
r('porte: 0, capot: 0, bouchon: 0 }, but = { beta: B.petit, recul: 0, eclate: 0, coupe: 0, cone: 0, porte: 0, capot: 0, bouchon: 0 };','porte: 0, capot: 0, bouchon: 0, sortie: 1, enfonce: 0, braquage: 0, roue: 0, phare: 0 }, but = { beta: B.petit, recul: 0, eclate: 0, coupe: 0, cone: 0, porte: 0, capot: 0, bouchon: 0, sortie: 1, enfonce: 0, braquage: 0, phare: 0 };')
r('sujet: "ensemble", livree: 0, entour: 1 }','sujet: "ensemble", livree: 0, entour: 1, roule: false, boucle: 0 }')
r('''  ensemble: { titre: "Nez du TBM 960", sous: "Hélice, moteur et capot", g: [...HELICE, "MOTEUR", "ENTOURAGE", "CAPOT"], eclate: [-30, 1.35, 80], spin: 18,''','''  ensemble: { titre: "Nez du TBM 960", sous: "Hélice, moteur, capot et train avant", g: [...HELICE, "MOTEUR", "ENTOURAGE", "CAPOT", "TRAIN"], eclate: [-30, 1.35, 80], spin: 18,''')
r('''"Portes ouvertes": [60, 17, 0, ["CAPOT", "CONE"], { porte: 1, capot: 0 }], "Moteur"''','''"Portes ouvertes": [60, 17, 0, ["CAPOT", "CONE"], { porte: 1, capot: 0 }], "Train avant": [38, -4, 0, ["TRAIN"], { capot: 0, train: "pose" }], "Moteur"''')
r('''"Échappement": TUBE, "Intérieur": [62, 20, 0, null, { porte: 1 }] } }
};''','''"Échappement": TUBE, "Intérieur": [62, 20, 0, null, { porte: 1 }] } },
  train: { titre: "Train avant du TBM 960", sous: "Atterrisseur relevable vers l'arrière, roue orientable, phare à diodes", g: ["TRAIN"], eclate: [0, .9, 60],
    vues: { "Trois quarts": [36, 4, 0, null, { train: "pose" }], "Face": [0, 0, 0, null, { train: "pose" }], "Profil": [90, 0, 0, null, { train: "pose" }], "Arrière": [150, 6, 0, null, { train: "pose" }], "Dessous": [30, -48, 0, null, { train: "vol" }], "Phare": [16, 2, 6, TR ? TR.phare : [0, 0, 0], { train: "pose" }], "Roue": [64, 6, 12.5, TR ? TR.axe : [0, 0, 0], { train: "pose" }], "Mécanisme": [118, 16, 19, TR ? plus(TR.pivot, [0, -3, -4]) : [0, 0, 0], { train: "pose" }], "Rentré": [40, -34, 0, null, { train: "rentre" }] } }
};
if (!TR) { delete SUJETS.train; delete SUJETS.ensemble.vues["Train avant"]; SUJETS.ensemble.sous = "Hélice, moteur et capot" }''')
# ---------------------------------------------------------------- shader : verre et diodes
r('uniform float uOuvert,uChoix,uTexel,uTamis;','uniform float uOuvert,uChoix,uTexel,uTamis,uVerre,uLueur,uBiais;')
r('p.z-.0006))','p.z-uBiais))')
r('''vec3 x=d+e*F;x=mix(''','''if(uVerre>0.){float f=.04+.96*pow(1.-nv,5.),a=clamp(uVerre+f,0.,1.);vec3 v=k.rgb*uVerre*.5+e*f;v=mix(v,vec3(.95,.045,.07)*.7,uChoix*.6);o=vec4(srgb(neutre(v)),max(a,uChoix*.5));return;}
vec3 x=d+e*F+k.rgb*uLueur;x=mix(''')
r('o=vec4(uTeinte.xy,floor(z)/255.,fract(z));','o=vec4(uTeinte.xy,floor(z)/255.,fract(z));')
# ---------------------------------------------------------------- textures
r('''let k = 0; const dit = () => avance(12 + 86 * ++k / 49, "Chargement des textures"), t = reduit = petit ? 1024 : 0;
  await dit(); tex.H = await atlas("H", petit ? 2048 : 0, dit); tex.C = await atlas("C", t, dit); tex.P = await atlas("P", t, dit, tex.C); tex.K = await atlas("K", t && 2048, dit); tex.B = await atlas("B", t, dit, tex.K); for (const l of "MNIG") tex[l] = await atlas(l, t, dit);''','''let k = 0; const total = 1 + META.jeux.reduce((n, j) => n + (j[1] ? 3 : 6), 0), dit = () => avance(12 + 86 * ++k / total, "Chargement des textures"); reduit = petit ? 1024 : 0;
  await dit(); for (const [l, base, mini] of META.jeux) tex[l] = await atlas(l, petit ? mini : 0, dit, base && tex[base]);
  for (const [l, c, m] of [["V", [150, 158, 160, 255], [128, 128, 14, 0]], ["L", [240, 236, 224, 255], [128, 128, 70, 0]]]) tex[l] = { c: uni1(gl.SRGB8_ALPHA8, c), r: uni1(gl.RGBA8, m) };''')
r('''async function prepare() {''','''/* matiere sans image : un seul point de couleur */
const uni1 = (fmt, v) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, fmt, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(v)); regle(gl.NEAREST, gl.NEAREST); return t };
async function prepare() {''')
# ---------------------------------------------------------------- cadre, ombres, tri
r('pj = perspective(h, ra, Math.max(1, d - 190), d + 330); pj[9] = -hc;','pj = perspective(h, ra, Math.max(1, d - LOIN * .6), d + LOIN); pj[9] = -hc;')
r('const doux = t => t * t * (3 - 2 * t), CHAMP = 24 * RAD;','''const doux = t => t * t * (3 - 2 * t), CHAMP = 24 * RAD;
/* etendue du modele, vue eclatee comprise : profondeur de la camera et limites du deplacement */
const ETENDUE = Math.max(...P.map(p => p.lo[2] + p.t[2])) - Math.min(...P.map(p => p.lo[2])), LOIN = Math.max(330, ETENDUE * 1.15 + 60);''')
r('''rayon = Math.min(62 + SU().eclate[2] * etat.eclate, Math.max(9, K.d * K.h * Math.max(1, K.ra) * 1.15)), centre = K.c, oL = plus(centre, dir, 180), vpL = mul(ortho(rayon, 1, 400), regarde(oL, centre, [0, 1, 0]));''','''rayon = Math.min((SU().ombre || 62) + SU().eclate[2] * etat.eclate, Math.max(9, K.d * K.h * Math.max(1, K.ra) * 1.15)), centre = K.c, recule = Math.max(180, rayon * 1.6), vpL = mul(ortho(rayon, 1, 2.2 * recule), regarde(plus(centre, dir, recule), centre, [0, 1, 0]));''')
r('''if (visible(i) && fondu(p) < .5) trace(p, i, q.u, q, gl.TRIANGLES) }); gl.disable(gl.POLYGON_OFFSET_FILL);''','''if (visible(i) && p.a !== "V" && fondu(p) < .5) trace(p, i, q.u, q, gl.TRIANGLES) }); gl.disable(gl.POLYGON_OFFSET_FILL);''')
r('gl.uniform1f(u.uTexel, 1 / TO);','gl.uniform1f(u.uTexel, 1 / TO); gl.uniform1f(u.uBiais, .24 / (2.2 * recule)); gl.uniform1f(u.uVerre, 0); gl.uniform1f(u.uLueur, 0);')
r('''  P.forEach((p, i) => {
    if (!visible(i)) return; const t = tex[p.a === "C" && opt.poli ? "P" : p.a === "K" && opt.livree && tex.B ? "B" : p.a];
    if (t !== jeu) { jeu = t; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t.c); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, t.r); gl.uniform1f(u.uTamis, p.a === "G" ? 1 : 0) } gl.uniform1f(u.uChoix, teinte(i)); trace(p, i, u, q, gl.TRIANGLES);
  });''','''  const peint = (p, i) => {
    const t = tex[p.a === "C" && opt.poli ? "P" : opt.livree && tex[META.blanc[p.a]] ? META.blanc[p.a] : p.a];
    if (t !== jeu) { jeu = t; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t.c); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, t.r); gl.uniform1f(u.uTamis, p.a === "G" ? 1 : 0); gl.uniform1f(u.uLueur, p.a === "L" ? 5 * etat.phare : 0) } gl.uniform1f(u.uChoix, teinte(i)); trace(p, i, u, q, gl.TRIANGLES);
  };
  P.forEach((p, i) => { if (visible(i) && p.a !== "V") peint(p, i) });''')
r('''  gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, null); gl.activeTexture(gl.TEXTURE0); gl.disable(gl.POLYGON_OFFSET_FILL);''','''  /* vitres : apres tout le reste, de la plus lointaine a la plus proche, sans masquer ce qui est derriere */
  const vitres = P.map((p, i) => i).filter(i => P[i].a === "V" && visible(i)); if (vitres.length) {
    const loin = i => { const [m] = matrices(P[i], 0), c = app(m, P[i].lo.map((x, j) => x + P[i].t[j] / 2)); return Math.hypot(...sous(c, K.o)) }, od = vitres.map(i => [loin(i), i]).sort((a, b) => b[0] - a[0]);
    q = prog.forme; gl.useProgram(q.p); jeu = null; gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); gl.uniform1f(u.uVerre, .10); for (const [, i] of od) peint(P[i], i); gl.uniform1f(u.uVerre, 0); gl.depthMask(true); gl.disable(gl.BLEND);
  }
  gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, null); gl.activeTexture(gl.TEXTURE0); gl.disable(gl.POLYGON_OFFSET_FILL);''')
# ---------------------------------------------------------------- pointage sur 16 bits
r('portee = K.d + 330, r = new Uint8Array(4);','portee = K.d + LOIN, r = new Uint8Array(4);')
r('k => gl.uniform4f(q.u.uTeinte, (i + 1) / 255, (k + 1) / 255, 0, 0))','k => gl.uniform4f(q.u.uTeinte, (i + 1 & 255) / 255, (i + 1 >> 8 | k << 4) / 255, 0, 0))')
r('gl.bindVertexArray(null); if (!r[0]) return null;','gl.bindVertexArray(null); const n = r[0] | (r[1] & 15) << 8; if (!n) return null;')
r('return { i: maitre(r[0] - 1), k: r[1] - 1, p: plus(K.o, d, z) };','return { i: maitre(n - 1), k: r[1] >> 4, p: plus(K.o, d, z) };')
r('pj = perspective(h, 1, Math.max(1, d - 190), d + 330); let mieux','pj = perspective(h, 1, Math.max(1, d - LOIN * .6), d + LOIN); let mieux')
r('const l = Math.hypot(...vise.c); if (l > 130) vise.c = vise.c.map(x => x * 130 / l) };','const l = Math.hypot(...vise.c), lim = ETENDUE + 60; if (l > lim) vise.c = vise.c.map(x => x * lim / l) };')
r('const r = borne(vise.r * f, .8, 150),','const r = borne(vise.r * f, .8, ETENDUE),')
# ---------------------------------------------------------------- cotes du train
r('''  if (releve) return; svg.setAttribute("viewBox"''','''  if (su === "train" && plie && TR) {
    const [, ya, za] = TR.axe, posee = etat.sortie > .999 && Math.abs(etat.enfonce) < .05, R_ = 8.75, dv = etat.enfonce;
    if (posee) {
      if (cam.r > 17) { if (cote_) { cote([0, ya - R_, za], [0, ya + R_, za], [0, 0, 15], `Pneu Ø ${mm(2 * R_)} (17,5 in)`); cote([0, TR.sol, TR.pivot[2]], [0, TR.pivot[1], TR.pivot[2]], [0, 0, -26], `Pivot à ${mm(TR.pivot[1] - TR.sol)} du sol`) } else { cote([0, TR.sol, za], [0, 0, za], [22, 0, 0], `Axe d'hélice à ${nb(-TR.sol * .0254, 3)} m du sol`); cote([-2.5, ya, za], [2.5, ya, za], [0, -13, 0], `Pneu ${mm(5)}`) } }
      if (cam.r > 9) note(TR.phare, plus(TR.phare, [face ? 9 : 0, 5, 8]), "Phare à diodes, Ø 110 mm");
    }
  }
  if (releve) return; svg.setAttribute("viewBox"''')
# ---------------------------------------------------------------- boucle
r('''  for (const c of ["az", "el", "r"]) vers(cam''','''  /* train : l'amortisseur se detend avant que la jambe ne rentre, et ne s'enfonce qu'une fois la jambe sortie */
  if (TR) {
    if (opt.boucle) { const f = etat.sortie === but.sortie && etat.enfonce === (but.sortie < 1 ? -TR.detente : but.enfonce); if (f && (opt.boucle += dt) > 1.2) { opt.boucle = 1e-3; but.sortie = +(but.sortie < .5); but.enfonce = -TR.detente } suite = true }
    const rampe = (c, b, v) => { const d = b - etat[c]; if (Math.abs(d) <= v * dt || net) etat[c] = b; else { etat[c] += Math.sign(d) * v * dt } suite = true; afficheTrain() };
    if (but.sortie < 1 && etat.sortie === 1 && etat.enfonce !== -TR.detente) rampe("enfonce", -TR.detente, 5); else if (etat.sortie !== but.sortie) rampe("sortie", but.sortie, 1 / 5.5); else if (etat.sortie === 1 && etat.enfonce !== but.enfonce) rampe("enfonce", but.enfonce, 5);
    if (etat.braquage !== but.braquage) { vers(etat, "braquage", but.braquage, 9, .05); afficheTrain() } vers(etat, "phare", but.phare, 12, .01); if (opt.roule) { etat.roue = (etat.roue + dt * 150) % 360; suite = true }
  }
  for (const c of ["az", "el", "r"]) vers(cam''')
r('''/* sujet examine : ensemble, helice, moteur ou capot */''','''/* train avant : relevage, direction, amortisseur, roue, phare */
const POSES = { rentre: [0, "rentré"], vol: [1, "sorti, en vol"], pose: [1, "sorti, avion posé"] };
function afficheTrain() {
  if (!TR) return; const x = etat.sortie, v = etat.enfonce, b = etat.braquage;
  $$(".relevage").forEach(e => { if (document.activeElement !== e || but.sortie !== etat.sortie) e.value = x * 100; e.style.setProperty("--p", x * 100 + "%") }); $$(".v-relevage").forEach(e => { e.textContent = x < .001 ? "rentré" : x < .999 ? nb(x * 100, 0) + " %" : v < -TR.detente + .05 ? "sorti, en vol" : Math.abs(v) < .05 ? "sorti, avion posé" : "sorti" });
  const e = $("#enfonce"), q = (v + TR.detente) / COURSE * 100; if (document.activeElement !== e || but.enfonce !== v) e.value = q; e.style.setProperty("--p", q + "%"); e.disabled = x < 1; $("#v-enfonce").textContent = x < 1 ? "détendu" : q < .5 ? "détendu" : q > 99.5 ? "à fond" : `enfoncé de ${nb((v + TR.detente) * 25.4, 0)} mm`;
  $("#v-braquage").textContent = Math.abs(b) < .25 ? "droit" : nb(Math.abs(b), 0) + "° à " + (b > 0 ? "gauche" : "droite");
  presse($$("[data-train]"), n => n.dataset.train === (but.sortie < .001 ? "rentre" : but.sortie < 1 ? "" : but.enfonce < -TR.detente + .05 ? "vol" : Math.abs(but.enfonce) < .05 ? "pose" : ""));
}
const arreteBoucle = () => { opt.boucle = 0; $("#manoeuvre").setAttribute("aria-pressed", "false") };
const train = n => { if (!TR) return; arreteBoucle(); but.sortie = POSES[n][0]; but.enfonce = n === "pose" ? 0 : -TR.detente; if (n !== "pose" && $("#braquage").value !== "0") direction(0); afficheTrain(); recadre(); reveille() };
const direction = v => { but.braquage = v; const e = $("#braquage"); e.value = -v; e.style.setProperty("--p", (28 - v) / 56 * 100 + "%"); reveille() };
if (TR) {
  $$("[data-train]").forEach(b => b.addEventListener("click", () => train(b.dataset.train)));
  $$(".relevage").forEach(e => e.addEventListener("input", () => { arreteBoucle(); const v = e.value / 100; etat.sortie = but.sortie = v; if (v < 1) etat.enfonce = but.enfonce = -TR.detente; afficheTrain(); reveille() }));
  $("#braquage").addEventListener("input", e => { etat.braquage = -e.target.value; direction(-e.target.value); afficheTrain() }); $("#enfonce").addEventListener("input", e => { etat.enfonce = but.enfonce = e.target.value / 100 * COURSE - TR.detente; afficheTrain(); reveille() });
  $("#manoeuvre").addEventListener("click", e => { const on = !opt.boucle; if (on) { direction(0); opt.boucle = 1; but.sortie = +(etat.sortie < .5); but.enfonce = -TR.detente } else arreteBoucle(); e.currentTarget.setAttribute("aria-pressed", on); reveille() });
  $("#roule").addEventListener("click", e => { opt.roule = !opt.roule; e.currentTarget.setAttribute("aria-pressed", opt.roule); reveille() }); $("#phare").addEventListener("click", e => { but.phare = +!but.phare; e.currentTarget.setAttribute("aria-pressed", !!but.phare); reveille() });
  direction(0);
} else $$('[data-sujet=train],[data-bloc=b-train],#b-train,.relevage').forEach(e => (e.closest("div[data-pour=ensemble]") || e).remove());
/* sujet examine : ensemble, helice, moteur, capot ou train */''')
r('if (f.porte !== undefined) portes(f.porte);','if (f.porte !== undefined) portes(f.porte); if (f.train) train(f.train);')
r('if ($(".bloc.ouvert").hidden) onglet(n === "helice" ? "b-pas" : "b-capot");','if ($(".bloc.ouvert").hidden) onglet(n === "helice" ? "b-pas" : n === "train" ? "b-train" : "b-capot");')
r('''  const e = $("#eclate"); if (+e.value) { e.value = 0; e.dispatchEvent(new Event("input")) }''','''  for (const e of [$("#eclate"), $("#coupe")]) if (+e.value) { e.value = 0; e.dispatchEvent(new Event("input")) }''')
# ---------------------------------------------------------------- fiches
r('''const GROUPES = [["CONE", "Cône"]''','''Object.assign(MOBILES, { T_JAMBE: "Bascule vers l'arrière autour de ses tourillons", T_TOURNANT: "Tourne avec la direction", T_COULISSANT: "Coulisse avec l'amortisseur et tourne avec la direction", T_ROUE: "Tourne sur l'essieu", T_COMPAS_HAUT: "Se replie avec l'amortisseur", T_COMPAS_BAS: "Se replie avec l'amortisseur", T_VERIN_CORPS: "Pivote sur son attache pendant le relevage", T_VERIN_TIGE: "Rentre dans le vérin quand le train remonte", T_ARBRE_PORTES: "Entraîné par la jambe, il commande les deux trappes",
  T_PORTE_G: "Se ferme quand le train rentre", T_PORTE_D: "Se ferme quand le train rentre", T_BIELLE_PORTE_G: "Tire la trappe gauche", T_BIELLE_PORTE_D: "Tire la trappe droite", T_LEVIER_GALET_G: "Pousse la came de direction", T_LEVIER_GALET_D: "Pousse la came de direction", T_BIELLE_LIAISON: "Relie les deux leviers à galet", T_BIELLE_DIRECTION: "Transmet l'ordre des palonniers", T_LEVIER_RELAIS: "Renvoie l'ordre des palonniers", T_BIELLE_RESSORT: "Suit les palonniers, son ressort absorbe les chocs", T_AMORT_CORPS: "Freine les oscillations de la roue", T_AMORT_TIGE: "Coulisse quand la roue tourne", T_FIXE: "Fixé à l'avion" });
const GROUPES = [["CONE", "Cône"]''')
r('["ENTOURAGE", "Autour du moteur"]];','["ENTOURAGE", "Autour du moteur"], ["TRAIN", "Train avant"]].filter(([g]) => P.some(p => p.g === g));')
r('''} else if (opt.sujet === "ensemble" && !p.k && !but.capot) capot(1);''','''} else if (opt.sujet === "ensemble" && p.g !== "TRAIN" && !p.k && !but.capot) capot(1);''')
r('for (const c of ["porte", "capot", "bouchon", "cone", "eclate"]) etat[c] = but[c];','for (const c of ["porte", "capot", "bouchon", "cone", "eclate", "sortie", "enfonce"]) etat[c] = but[c];')
r('''affichePas(); $$("#sujets button")''','''affichePas(); afficheTrain(); $$("#sujets button")''')
r('sujet, va, ajuste, SUJETS, capot, portes, cone, P };','sujet, va, ajuste, SUJETS, capot, portes, cone, train, direction, P };')
open(p,"w",encoding="utf-8",newline="\n").write(s); print("visionneuse adaptee", len(s))
p=S+"visionneur.py"; s=open(p,encoding="utf-8").read()
r('meta["jeux"] = "".join(JEUX);','meta["jeux"] = [[l, j[4], {"H": 2048, "K": 2048}.get(l, 1024)] for l, j in JEUX.items()]; meta["blanc"] = {"K": "B", "S": "W"}   # lettre, jeu dont le relief est partage, taille sur petit ecran\n')
s=s.replace('taille sur petit ecran\n geo','taille sur petit ecran\ngeo'); open(p,"w",encoding="utf-8",newline="\n").write(s)
