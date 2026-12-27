/* lit le vrai plan (copie sans identite) avec le module de la tablette et calcule la charge. usage : node essai_reel.js <dossier source> [fichier json] */
"use strict";
const fs = require("fs"), vm = require("vm"), path = require("path");
const SRC = process.argv[2], F = process.argv[3] ? [process.argv[3]] : ["ofp_reel.json", "ofp_reel_json1.json"], lis = f => fs.readFileSync(path.join(SRC, f), "utf8");
const monde = vm.createContext({ setTimeout: () => 0, clearTimeout: () => 0, console: console, SORTIE: null });
vm.runInContext(["1_base.js", "2_calculs.js", "2b_simbrief.js"].map(lis).join("") + "\nSORTIE = { SimBrief: SimBrief, U: U, POSTES: POSTES, MASSES: MASSES };\n})();", monde);
const { SimBrief, POSTES } = monde.SORTIE;
F.forEach(f => {
	const r = SimBrief.lire(fs.readFileSync(path.join(__dirname, f), "utf8")); if (r.erreur) { console.log(f, "ERREUR", r.erreur); return; }
	const p = r.plan; console.log("==", f); console.log(JSON.stringify(Object.assign({}, p, { points: p.points.length + " points", depart: Object.assign({}, p.depart, { taf: "..." }), arrivee: Object.assign({}, p.arrivee, { taf: "..." }), degagement: p.degagement && Object.assign({}, p.degagement, { taf: "..." }) }), null, 1).replace(/\n\s+/g, " ")); console.log(p.points.map(q => q.nom + " " + q.niveau + " " + q.distance + " nm " + Math.round(q.carburant) + " lb").join(" | "));
	[[170, 0, p.passagers], [p.massePassager, 0, p.passagers - 1]].forEach(c => { const x = SimBrief.repartir({ pilote: c[0], copilote: c[1], passagers: c[2], massePassager: p.massePassager, bagages: p.bagages + p.fret, gallons: p.carburant.bloc / 6.7, etapeLb: p.carburant.etape, roulageLb: p.carburant.roulage });
		console.log("-- pilote", Math.round(c[0]), "passagers", c[2], "postes", JSON.stringify(x.postes.map(w => Math.round(w * 10) / 10)), "gallons", JSON.stringify(x.gallons.map(w => Math.round(w * 100) / 100))); console.log("   masses : sans", Math.round(x.sans.total), "roulage", Math.round(x.roulage.total), "decollage", Math.round(x.decollage.total), "atterrissage", Math.round(x.atterrissage.total), "centrage", x.decollage.cg.toFixed(1), x.atterrissage.cg.toFixed(1)); console.log("   alertes", JSON.stringify(x.alertes)); console.log("   notes", JSON.stringify(x.notes)); });
});
