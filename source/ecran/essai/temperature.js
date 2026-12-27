/* essai de TemperatureTurbine : films du vrai avion, puis vols enregistres de notre avion.  node temperature.js <csv> ... */
const fs = require("fs"), path = require("path");
global.window = { performance: null, location: { search: "" } }; global.BaseInstrument = class { }; let C = null; global.registerInstrument = (n, c) => { C = c; };
const F = path.join(__dirname, "../sortie/html_ui/Pages/VCockpit/Instruments/Rays/TBM960/Ecran/TBM960_Ecran.js"); (0, eval)(fs.readFileSync(F, "ascii"));
const T = C.outils.TemperatureTurbine;
/* tableaux du film : cockpit/faits/faits_helice_moteur.md */
const M = fs.readFileSync(path.join(__dirname, "../../cockpit/faits/faits_helice_moteur.md"), "utf-8").split(/\r?\n/), nb = s => { const x = parseFloat(String(s).replace(",", ".").replace("−", "-")); return isFinite(x) ? x : null; };
function tableau(debut, cols) { let i = M.findIndex(l => l.startsWith(debut) && (debut !== "| t apr" || l.includes("Source"))); const S = []; for (i += 2; M[i] && M[i].startsWith("|"); i++) { const c = M[i].split("|").map(x => x.trim()); S.push(cols.map(k => k === null ? null : nb(c[k]))); } return S; }
function joue(nom, S, feu, air, alt) {       /* S : t, ng, couple, itt du film */
	const m = new T(); let e = 0, n = 0, pire = 0; const lignes = [];
	S = S.filter(r => r[0] !== null && r[1] !== null); let k = 0;
	for (let t = S[0][0]; t <= S[S.length - 1][0] + 1e-6; t += 0.02) {
		while (k < S.length - 2 && S[k + 1][0] <= t) { k++; }
		const a = S[k], b = S[k + 1], u = Math.min(1, Math.max(0, (t - a[0]) / (b[0] - a[0]))), V = { ng: a[1] + (b[1] - a[1]) * u, couple: (a[2] || 0) + ((b[2] || 0) - (a[2] || 0)) * u, combustion: feu(t) ? 1 : 0, air: air, altP: alt };
		const x = m.maj(V, 0.02);
		for (const r of S) { if (Math.abs(r[0] - t) < 0.0101 && r[3] !== null && !r.vu) { r.vu = true; const d = x - r[3]; e += Math.abs(d); n++; pire = Math.max(pire, Math.abs(d)); lignes.push(r[0] + " s : " + Math.round(x) + "/" + r[3]); } }
	}
	console.log("== " + nom + " : ecart moyen " + (e / n).toFixed(0) + " degres, le pire " + pire.toFixed(0) + " (" + n + " points)\n   calcule/film  " + lignes.join(" ; "));
}
joue("demarrage V1", tableau("| Chrono (s) | V1 (s)", [1, 4, 5, 6]), t => t > 11.5, 7, 0);
joue("mise en puissance V1", tableau("| t (s) | V1 (s) | Manette", [1, 5, 7, 8]), t => true, 7, 0);
joue("atterrissage V1", tableau("| t (s) | V1 (s) | Np", [1, 4, 5, 6]), t => true, 7, 0);
joue("arret V4", tableau("| t apr", [1, 4, 5, 6]), t => t < 0.2, 7, 0);
for (const [q, a, f] of [[29, 0, 535], [37, 0, 588], [8, 0, 533], [53, 0, 643], [16, 0, 586], [24, 0, 598], [100, 25000, 768], [94, 27000, 786]]) { console.log("   couple " + q + " %, " + a + " ft : " + Math.round(new T().posee({ couple: q, altP: a })) + " pour " + f + " sur le film"); }
for (const f of process.argv.slice(2)) {
	const L = fs.readFileSync(f, "utf-8").replace(/^\uFEFF/, "").split(/\r?\n/).filter(l => l && l[0] !== "#"), H = L[0].split(","), K = n => H.indexOf(n), i = { ph: K("phase"), t: K("t"), ng: K("ng"), q: K("couple"), it: K("itt"), m: K("marche"), alt: K("alt"), air: K("temp") };
	const m = new T(); let p = null, ph = "", der = null, max = 0; console.log("== " + path.basename(f)); let S = [];
	for (const l of L.slice(1)) {
		const c = l.split(","); const t = +c[i.t]; if (!isFinite(t) || c.length < H.length) { continue; }
		const dt = p === null ? 0 : Math.min(0.5, Math.max(0, t - p)); p = t;
		const x = m.maj({ ng: +c[i.ng], couple: c[i.q] / 24.42, combustion: +c[i.m], air: +c[i.air], altP: +c[i.alt] }, dt); max = Math.max(max, x);
		if (!isFinite(x)) { console.log("PAS UN NOMBRE", l); break; }
		if (c[i.ph] !== ph) { if (der) { S.push(ph.slice(0, 22) + " fin " + Math.round(der[0]) + " (jeu " + Math.round(der[1]) + ")"); } ph = c[i.ph]; }
		der = [x, +c[i.it]];
	}
	S.push(ph.slice(0, 22) + " fin " + Math.round(der[0]) + " (jeu " + Math.round(der[1]) + ")"); console.log("   maximum " + Math.round(max) + " ; " + S.join(" ; "));
}
