/* cherche un chargement tapable par le pilote ou le centrage ne sort du domaine qu'en vol, entre les quatre lignes du panneau */
const { monter } = require("../ecran2/essai/faux_page.js");
(async () => {
	const E = await monter({ attente: 100 }), S = E.O.SimBrief; let n = 0;
	for (let pil = 170; pil <= 300 && n < 8; pil += 10) for (let cop = 0; cop <= 300 && n < 8; cop += 50) for (let bag = 0; bag <= 330 && n < 8; bag += 30) for (let pas = 0; pas <= 2 && n < 8; pas++) for (let g = 200; g <= 292 && n < 8; g += 23) for (let et = 60; et <= g - 20 && n < 8; et += 40) {
		const R = S.repartir({ pilote: pil, copilote: cop, passagers: pas, massePassager: 175, bagages: bag, gallons: g, etapeLb: et * 6.7, roulageLb: 0 });
		if (!R.hors) { continue; }
		const L = [[R.roulage, true], [R.decollage, false], [R.atterrissage, false], [R.sans, false]].map(q => E.O.limites(q[0], q[1]).length);
		if (L.every(x => x === 0)) { n++; console.log(JSON.stringify([pil, cop, pas, bag, g, et]), R.postes.map(Math.round).join(), JSON.stringify(R.alertes)); }
	}
	console.log("trouves", n);
})();
