/* Revue automatique : joue tout le vol et toutes les alarmes, releve les textes qui debordent et les defauts.
   Dans la console du navigateur : REVUE() */
"use strict";
window.REVUE = function (pas) {
	const trouves = {}, noter = (ou, l) => l.forEach(t => { const c = t.replace(/[0-9]/g, "0"); if (!trouves[c]) { trouves[c] = ou + " | " + t; } });
	const cas = BANC.cas, pause = BANC.pause;
	BANC.pause = true;
	BANC.cas = "";
	for (let t = 14; t < 900; t += pas || 10) { BANC.aller(t); BANC.avancer(12); noter("t=" + t, BANC.debordements()); }
	Object.keys(CAS).forEach(k => { BANC.cas = k; BANC.aller(CAS[k].t); BANC.avancer(120, 0.2); noter(k, BANC.debordements()); });
	BANC.cas = cas; BANC.pause = pause;
	return { taille: BANC.ecran.taille, police: getComputedStyle(BANC.ecran.querySelector("#Ecran")).fontFamily, debordements: Object.keys(trouves).map(k => trouves[k]), defauts: Object.keys(BANC.ecran.defauts) };
};
