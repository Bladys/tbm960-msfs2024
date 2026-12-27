	/* ============================== 4. Avion : masse et centrage ============================== */

	/* silhouette vue de dessus, relevee sur notre modele 3D, en centimetres : x vers la droite, y vers l'arriere */
	const SILHOUETTE = /*SILHOUETTE*/null;

	/* tableaux du manuel, section 5 [O] : releves par outils/extrait_manuel.py */
	const MANUEL = /*MANUEL*/null;

	/* postes de chargement : numero du simulateur, nom, bras en pouces [O 6.4], masse maximale [O 2.5 pour les soutes, E pour les sieges] */
	const POSTES = [
		{ n: 1, nom: "Pilot", bras: 178.5, max: 300 }, { n: 2, nom: "Copilot", bras: 178.5, max: 300 },
		{ n: 3, nom: "Mid left", bras: 224.8, max: 300 }, { n: 4, nom: "Mid right", bras: 224.8, max: 300 },
		{ n: 5, nom: "Rear left", bras: 267.1, max: 300 }, { n: 6, nom: "Rear right", bras: 267.1, max: 300 },
		{ n: 7, nom: "AFT baggage", bras: 303.0, max: 220 }, { n: 8, nom: "FWD baggage", bras: 128.0, max: 110 }
	];
	/* avion vide [O 1.3 et 6.4.3] ; carburant a 4,820 m [O 6.4] */
	const VIDE = { masse: 4784, bras: 186.10 }, BRAS_CARBURANT = 189.76;
	const MASSES = { roulage: 7650, decollage: 7615, atterrissage: 7110, sansCarburant: 6252 };
	/* limites de centrage en % de la corde, train sorti, volets rentres [O 2.5] : [masse, %] */
	const CENTRAGE_AVANT = [[4409, 14], [6250, 18], [6579, 20.85], [7024, 23.8], [7394, 23.8], [7615, 34.4]];
	const CENTRAGE_ARRIERE = [[6986, 35.5], [7394, 35], [7615, 34.7]];
	const pourcent = bras => (bras - 172.93) / 59.45 * 100;        /* [O 6.4] */

	function chargement(V) {
		let charge = 0, moment = VIDE.masse * VIDE.bras;
		for (let i = 0; i < 8; i++) { const w = Math.max(0, V["s" + (i + 1)]); charge += w; moment += w * POSTES[i].bras; }
		const sans = VIDE.masse + charge, total = V.masse > 2000 ? V.masse : sans + (V.gauche + V.droite) * 6.7, carburant = Math.max(0, total - sans);
		const cgSans = pourcent(moment / sans), cg = pourcent((moment + carburant * BRAS_CARBURANT) / (sans + carburant));
		return { charge: charge, sans: sans, total: total, carburant: carburant, cgSans: cgSans, cg: cg };
	}

	const TOLERANCE_LIMITE = 0.05;      /* lb [E] : bruit du calcul du simulateur, sous ce que l'ecran montre */
	/* chaque limite a part : { total, sans : livres en trop, 0 si rien ; cg, cgSans : la phrase, "" si le centrage est bon }. ausol : la masse au parking admise est celle du roulage */
	function ecartsLimites(C, ausol) {
		const trop = (x, maxi) => x > maxi + TOLERANCE_LIMITE ? x - maxi : 0;
		/* au roulage la limite avant est la meme, decalee du carburant de roulage : 7430 a 7650 lb au lieu de 7394 a 7615 lb */
		const w = ausol && C.total > 7394 ? C.total - 35 : C.total;
		return {
			total: trop(C.total, ausol ? MASSES.roulage : MASSES.decollage), sans: trop(C.sans, MASSES.sansCarburant),
			cg: C.cg < interpoler(CENTRAGE_AVANT, w) ? (C.total > 7394 ? "Too heavy for this C.G." : "C.G. too far forward") : C.cg > interpoler(CENTRAGE_ARRIERE, w) ? "C.G. too far aft" : "",
			cgSans: C.cgSans < interpoler(CENTRAGE_AVANT, C.sans) ? "Zero fuel C.G. too far forward" : C.cgSans > interpoler(CENTRAGE_ARRIERE, C.sans) ? "Zero fuel C.G. too far aft" : ""
		};
	}
	/* liste des limites depassees ; vide = tout est bon */
	function limites(C, ausol) {
		const e = ecartsLimites(C, ausol);
		return [e.total ? "Overweight by " + masseHaut(e.total) : "", e.sans ? "Over max zero fuel weight by " + masseHaut(e.sans) : "", e.cg, e.cgSans].filter(t => t);
	}

	/* autonomie en heures ; negatif si le debit est trop faible pour etre calculee */
	function autonomie(V) { return V.debit > 8 ? (V.gauche + V.droite) / V.debit : -1; }

	/* ============================== 5. Performances du manuel ============================== */

	/* decrochage volets LDG : masse en lb, vitesse en KIAS [O 5.6.1] */
	const TABLE_DECROCHAGE_LDG = [[4850, 53], [5512, 57], [6579, 61], [7394, 65]];
	const PISTES = [["Hard, dry", 1], ["Hard grass", 1.07], ["Short grass", 1.1], ["Wet", 1.15], ["High grass", 1.25], ["Slippery", 1.3]];

	/* rotation : masse en lb, vitesse en KIAS. Graduations de la figure page 5.9.2 [O], relevees sur l'image, et masses des tableaux 5.9 ; entre deux graduations, a 1 kt pres */
	const TABLE_VR = [[4863, 73], [4998, 74], [5134, 75], [5271, 76], [5418, 77], [5512, 77], [5553, 78], [5696, 79], [5841, 80], [5987, 81], [6136, 82], [6289, 83], [6441, 84], [6579, 85], [6595, 85],
		[6751, 86], [6910, 87], [7068, 88], [7229, 89], [7394, 90], [7615, 90]];

	const isa = alt => 15 - 1.9812 * alt / 1000;

	/* vent : -10 % tous les 10 kt de face, +30 % tous les 10 kt d'arriere [O 5.9 et 5.14] */
	function correction(vent, piste) { return (vent >= 0 ? 1 - 0.01 * vent : 1 - 0.03 * vent) * PISTES[piste][1]; }

	function rang(liste, x) {
		let i = 0;
		while (i < liste.length - 2 && x > liste[i + 1]) { i++; }
		return { i: i, f: borner((x - liste[i]) / (liste[i + 1] - liste[i]), 0, 1) };
	}
	/* lignes : altitude ; colonnes : ecart de temperature */
	function plan(tab, a, t) {
		const b = tab[a.i], c = tab[a.i + 1], x = b[t.i] + (b[t.i + 1] - b[t.i]) * t.f, y = c[t.i] + (c[t.i + 1] - c[t.i]) * t.f;
		return x + (y - x) * a.f;
	}
	/* tableaux : liste triee par masse. Sous la plus petite valeur d'un tableau, on garde celle-ci, plus prudente, et garde le dit ; au-dela de la plus grande, on ne calcule pas.
	   maxi : nom de la limite de l'avion quand le tableau s'arrete la */
	function lireTableaux(tableaux, champs, lb, alt, ecartIsa, maxi) {
		const t0 = tableaux[0], der = tableaux[tableaux.length - 1];
		if (lb > der.lb + 0.5) { return { refus: (maxi ? "Above max " + maxi + " weight (" : "Weight above table limit (") + masse(der.lb) + ")" }; }
		if (alt > t0.alt[t0.alt.length - 1] + 0.5) { return { refus: "Altitude above table limit (" + milliers(t0.alt[t0.alt.length - 1]) + " ft)" }; }
		if (ecartIsa > t0.isa[t0.isa.length - 1] + 0.05) { return { refus: "Too hot for the table (ISA +" + t0.isa[t0.isa.length - 1] + " \u00b0C)" }; }
		const m = rang(tableaux.map(x => x.lb), lb), a = rang(t0.alt, alt), t = rang(t0.isa, ecartIsa), r = { garde: [] };
		if (lb < t0.lb - 0.5) { r.garde.push(masse(t0.lb)); }
		if (ecartIsa < t0.isa[0] - 0.05) { r.garde.push("ISA " + t0.isa[0]); }
		champs.forEach(c => { const x = plan(tableaux[m.i][c], a, t), y = plan(tableaux[m.i + 1][c], a, t); r[c] = x + (y - x) * m.f; });
		return r;
	}
	/* C : masse, alt, temp, vent, piste, separateur */
	function performances(C) {
		const e = C.temp - isa(C.alt), k = correction(C.vent, C.piste), D = MANUEL.decollage.filter(x => x.sep === C.separateur), A = MANUEL.atterrissage;
		const dec_ = lireTableaux(D, ["trq", "roulage", "d50"], C.masse, C.alt, e, "takeoff"), mon = lireTableaux(MANUEL.montee, ["vz"], C.masse, C.alt, e), att = lireTableaux(A, ["roulage", "d50"], C.masse, C.alt, e, "landing");
		const rem = lireTableaux(MANUEL.remise, ["vz"], C.masse, C.alt, e);
		if (!dec_.refus) {
			dec_.roulage *= k; dec_.d50 *= k;
			dec_.vr = Math.round(interpoler(TABLE_VR, C.masse));
			dec_.v50 = Math.round(interpoler(D.map(x => [x.lb, x.v50]), C.masse));
		}
		if (!mon.refus && C.separateur) { mon.refus = "No manual table with INERT SEP on"; }
		/* remise des gaz, train sorti et volets LDG : la vitesse change avec la masse [O 5.10.10] */
		if (!rem.refus) { rem.ias = Math.round(interpoler(MANUEL.remise.map(x => [x.lb, x.ias]), C.masse)); if (C.separateur) { rem.refus = "No manual table with INERT SEP on"; } }
		if (!att.refus) {
			att.roulage *= k; att.d50 *= k;
			att.vapp = Math.round(interpoler(A.map(x => [x.lb, x.vapp]), C.masse));
			att.vtoucher = Math.round(interpoler(A.map(x => [x.lb, x.vtoucher]), C.masse));
			att.vs = Math.round(interpoler(TABLE_DECROCHAGE_LDG, C.masse));
		}
		return { ecartIsa: e, decollage: dec_, montee: mon, remise: rem, atterrissage: att };
	}

	/* ============================== 6. Alarmes ============================== */

	/* messages du contrat : texte de l'avion par niveau (2 ambre, 3 rouge, 1 blanc) et sens en clair [O 3.3, 3A.3, 3A.12.22 et 4.4] */
	const MESSAGES = [
		{ cle: "casItt", t: { 3: "ITT", 2: "ITT HI" }, s: "Interturbine temperature too high" },
		{ cle: "casNg", t: { 3: "NG" }, s: "Ng above limit" },
		{ cle: "casProp", t: { 3: "PROP" }, s: "Propeller RPM too high" },
		{ cle: "casHuileP", t: { 3: "OIL PRESS" }, s: "Oil pressure out of limits" },
		{ cle: "casHuileT", t: { 3: "OIL TEMP" }, s: "Oil temperature out of limits" },
		{ cle: "casFadec", t: { 3: "FADEC FAIL", 2: "FADEC FAULT" }, s: "Engine control system fault" },
		{ cle: "casChip", t: { 2: "CHIP" }, s: "Metallic chips in the engine oil" },
		{ cle: "casFiltre", t: { 3: "FUEL CLOGGING", 2: "FUEL CLOGGING" }, s: "Fuel filter clogged, bypassed" },
		{ cle: "casProt", t: { 2: "ENG PROT ACTIVE" }, s: "FADEC is limiting engine power" },
		{ cle: "casExceed", t: { 2: "EXCEEDANCE" }, s: "Exceedance recorded" },
		{ cle: "casNp", t: { 2: "NP 2000 MAX" }, s: "Propeller commanded to 2,000 RPM" },
		{ cle: "casMism", t: { 2: "FEATHER MISMATCH" }, s: "Propeller not feathered" },
		{ cle: "casAbort", t: { 1: "ABORTING START" }, s: "Engine start aborted" },
		{ cle: "casSec", t: { 1: "FEATHER SECURED" }, s: "Propeller secured in feather" }
	];

	/* liste triee, la plus grave en premier : { n: niveau, t: texte, s: sens } */
	function alarmes(V) {
		const r = [], aj = (n, t, s) => r.push({ n: n, t: t, s: s });
		MESSAGES.forEach(m => { const n = Math.round(V[m.cle]); if (n > 0) { aj(n, m.t[n] || m.t[3] || m.t[2] || m.t[1], m.s); } });
		const ouvertes = V.p0 > 0.01 || V.p1 > 0.01 || V.p2 > 0.01 || V.p3 > 0.01, vol = V.sol < 0.5, tourne = V.feu > 0.5;
		if (ouvertes) { aj(vol || tourne ? 3 : 1, "DOOR OPEN", vol ? "A door is open in flight" : "A door or exit is open"); }
		if (V.capotG > 0.5 || V.capotD > 0.5) { aj(tourne ? 3 : 1, "COWL OPEN", "An engine cowl is open"); }
		if (V.cales > 0.5 && !vol) { aj(tourne ? 2 : 1, "CHOCKS IN PLACE", tourne ? "Remove before taxi" : "Wheels are chocked"); }
		if (V.parc > 0.5) { aj(tourne ? 2 : 1, "GPU CONNECTED", tourne ? "Disconnect before taxi" : "Airplane powered by the GPU"); }
		const total = V.gauche + V.droite, bas = Math.min(V.gauche, V.droite);
		if ((total > 0 || V.masse > 2000) && bas <= CARBURANT_BAS) { aj(2, "FUEL LOW", volume(CARBURANT_BAS) + " usable or less in a tank"); }
		if (Math.abs(V.gauche - V.droite) > ECART_MAX) { aj(2, "FUEL IMBALANCE", volume(Math.abs(V.gauche - V.droite)) + " between tanks"); }
		const charge = !vol && V.masse > 2000 ? limites(chargement(V), true) : [];
		if (charge.length) { aj(2, "LOADING LIMIT", charge[0]); }
		if (V.uHuile > 1.05) { aj(V.uHuile > 3 ? 2 : 1, "OIL LEVEL", "Add " + huile(V.uHuile)); }
		if (V.attente > 0.5 && !tourne) { aj(1, "STARTER", "Wait " + chrono(V.attente) + " before next start"); }
		/* entretien : bientot a faire en blanc, hors d'usage en ambre. 1 = huile et 7 = filtre ont leur propre message */
		PIECES.forEach(p => {
			const u = p.n > 1 && p.n !== 7 ? usureDe(p, V) : 0;
			if (u >= USURE_FAIRE) { aj(u >= 100 ? 2 : 1, "MAINTENANCE", p.nom.replace(/ {2}.*$/, "").replace(", 100 h", "") + (u < 100 ? " due soon" : p.n === 5 ? " dead: no start" : p.n === 4 && V.parc < 0.5 ? " dead: use GPU" : p.n === 8 || p.n === 10 ? " inspection overdue" : p.n === 9 ? " wash overdue" : " worn out")); }
		});
		return r.map((a, i) => { a.i = i; return a; }).sort((a, b) => b.n - a.n || a.i - b.i);
	}

	/* ============================== 7. Regles au sol ============================== */

	const moteurTourne = V => V.feu > 0.5 || V.np > 10;
	function refusSol(V) { return V.sol < 0.5 ? "Airplane in flight: command refused." : V.vsol > 0.5 ? "Airplane moving: stop first." : ""; }
	/* la meme raison en trois mots, a cote de boutons gris */
	const motSol = V => V.sol < 0.5 ? "Airplane in flight" : V.vsol > 0.5 ? "Airplane moving" : "";
	/* demarrage, ventilation apres une interruption, ventilation manuelle : le demarreur entraine le moteur */
	const demarreur = V => { const e = Math.round(V.fadec); return e === 3 || e === 7 || (e === 5 && V.ventil > 0.5); };
	function refusHelice(V) { return V.feu > 0.5 ? "Engine running: keep clear of the propeller." : demarreur(V) ? "Starter engaged: keep clear of the propeller." : V.np > 10 ? "Propeller still turning: wait for it to stop." : ""; }
	/* position de 0 a 1, que le jeu la donne de 0 a 1 ou de 0 a 100 */
	const part = x => borner(x > 1.001 ? x / 100 : x, 0, 1);

	/* tout ce qui s'ouvre ou se pose autour de l'avion : pos rend la position (0 a 1), refus la raison d'un refus avant d'ouvrir ou de fermer, agir envoie la commande */
	const porte = (nom, point) => ({
		nom: nom, ouvrir: "Open", fermer: "Close", mots: ["CLOSED", "OPEN"], pos: V => part(V["p" + point]), but: V => V["b" + point] > 50, ordre: (oui, l) => l.poser("b" + point, oui ? 100 : 0),
		refus: (V, oui) => oui ? refusSol(V) || refusHelice(V) : "",
		agir: oui => ecrire("INTERACTIVE POINT GOAL:" + point, "percent", oui ? 100 : 0)
	});
	const capot = (nom, cle, variable) => ({
		nom: nom, ouvrir: "Open", fermer: "Close", mots: ["CLOSED", "OPEN"], pos: V => part(V[cle + "Pos"]), but: V => V[cle] > 0.5, ordre: (oui, l) => l.poser(cle, oui ? 1 : 0),
		refus: (V, oui) => oui ? refusSol(V) || refusHelice(V) : cle === "capotG" && V.bouchon > 0.001 ? "Refit the oil cap first." : "",
		agir: oui => ecrire(PRE + variable, "number", oui ? 1 : 0)
	});
	const AU_SOL = {
		cabine: porte("Cabin door", 0),
		pilote: porte("Pilot door", 1),
		coffre: porte("FWD baggage door", 2),
		issue: porte("Emergency exit", 3),
		capotG: capot("Left engine cowl", "capotG", "CAPOT_GAUCHE_OUVERT"),
		capotD: capot("Right engine cowl", "capotD", "CAPOT_DROIT_OUVERT"),
		cales: {
			nom: "Wheel chocks", ouvrir: "Place", fermer: "Remove", mots: ["REMOVED", "IN PLACE"], pos: V => V.cales > 0.5 ? 1 : 0, ordre: (oui, l) => l.poser("cales", oui ? 1 : 0),
			refus: (V, oui) => V.sol < 0.5 ? "Airplane in flight: command refused." : oui ? refusSol(V) || refusHelice(V) : "",
			/* la variable seule : l'evenement COVER_SET ne marche qu'a pied, hors de l'avion */
			agir: oui => ecrire("COVER ON:0", "bool", oui ? 1 : 0)
		},
		parc: {
			nom: "Ground power unit", ouvrir: "Connect", fermer: "Disconnect", mots: ["NOT CONNECTED", "CONNECTED"], pos: V => 0.6 * part(V.gpuApproche) + 0.4 * part(V.gpuCable), but: V => V.gpuDemande > 0.5, ordre: (oui, l) => l.poser("gpuDemande", oui ? 1 : 0),
			refus: (V, oui) => !oui ? "" : refusSol(V) || refusHelice(V) || (V.p4 > 0.01 ? "A simulator GPU is already connected." : ""),
			agir: oui => { const x = oui ? 1 : 0; ecrire(PRE + "GPU_DEMANDE", "number", x); ecrire(PRE + "GPU_BRANCHER", "number", x); }
		},
		oxygene: {
			nom: "Oxygen service door", ouvrir: "Open", fermer: "Close", mots: ["CLOSED", "OPEN"], pos: V => part(V.oxygenePos), but: V => V.oxygene > 0.5, ordre: (oui, l) => l.poser("oxygene", oui ? 1 : 0),
			refus: (V, oui) => oui ? refusSol(V) || refusHelice(V) : "",
			agir: oui => ecrire(PRE + "TRAPPE_OXYGENE_OUVERTE", "number", oui ? 1 : 0)
		}
	};

	/* ============================== 8. Entretien ============================== */

	/* pieces suivies : travail du contrat, nom, lecture (0 a 100 %), detail */
	const PIECES = [
		{ n: 1, nom: "Engine oil", bouton: "Fill", cles: ["uHuile"], u: V => V.uHuile <= 1 ? 50 * V.uHuile : borner(50 + (V.uHuile - 1) * 17.5, 0, 100), d: V => V.uHuile < 0.05 ? "full" : "-" + huile(V.uHuile) },
		{ n: 2, nom: "Tires  N / L / R", bouton: "Replace", cles: ["uPneuN", "uPneuG", "uPneuD"] },
		{ n: 3, nom: "Brakes  L / R", bouton: "Replace", cles: ["uFreinG", "uFreinD"] },
		{ n: 4, nom: "Battery", bouton: "Replace", cles: ["uBatt"] },
		{ n: 5, nom: "Starter generator", bouton: "Replace", cles: ["uDemar"] },
		{ n: 6, nom: "Spark igniters", bouton: "Replace", cles: ["uBougies"] },
		{ n: 7, nom: "Fuel filter", bouton: "Replace", cles: ["uFiltre"] },
		{ n: 8, nom: "Hydraulics, 100 h", bouton: "Inspect", cles: ["uHydrau"], d: V => { const h = Math.round(100 - borner(V.uHydrau, 0, 100)); return h < 1 ? "due" : "in " + h + " h"; } },
		{ n: 9, nom: "Compressor", bouton: "Wash", cles: ["uCompr"] },
		{ n: 10, nom: "Hot section", bouton: "Inspect", cles: ["uChaud"] },
		{ n: 11, nom: "Blade leading edges", bouton: "Repair", cles: ["uHelice"] }
	];
	const TRAVAUX = {
		1: "Engine oil filled", 2: "Tires replaced", 3: "Brake pads replaced", 4: "Battery replaced", 5: "Starter generator replaced", 6: "Spark igniters replaced",
		7: "Fuel filter replaced", 8: "Hydraulic inspection done", 9: "Compressor washed", 10: "Hot section inspection done", 11: "Blade leading edges repaired",
		12: "Exceedances cleared", 13: "Airplane restored to new", 99: "Everything reset to zero"
	};
	const usureDe = (p, V) => p.u ? p.u(V) : Math.max.apply(null, p.cles.map(c => V[c]));
	const couleurUsure = u => u >= USURE_FAIRE ? "rouge" : u >= USURE_PREVOIR ? "ambre" : "vert";

	/* ============================== 9. Enregistreurs ============================== */

	/* heures de passage des quatre etapes du demarrage, lues sur les systemes de l'avion */
	class Demarrage {
		constructor() { this.t = [null, null, null, null]; this.actif = false; this.coupe = false; this.dernier = 0; }
		maj(V) {
			const e = Math.round(V.fadec);
			if (e === 3 && !this.actif) { this.actif = true; this.coupe = false; this.t = [0, null, null, null]; this.dernier = 0; }
			if (!this.actif) { return; }
			const t = V.demT > 0 ? V.demT : this.dernier;
			if (e === 3 || e === 4) {
				if (this.t[1] === null && V.feu > 0.5) { this.t[1] = t; }
				if (this.t[2] === null && V.feu > 0.5 && V.horsDrapeau > 0.5) { this.t[2] = t; }
				if (e === 4) { this.t[3] = t; this.actif = false; }
			} else { this.actif = false; this.coupe = true; }
			this.dernier = t;
		}
	}

	/* 60 dernieres secondes de vibration, deux points par seconde (le plus fort de la demi-seconde), et plage de resonance rencontree */
	class Vibrations {
		constructor() { this.pts = []; this.n = 0; this.fort = 0; this.cases = {}; this.version = 0; }
		maj(V) {
			this.fort = Math.max(this.fort, V.vib);
			if (V.regime > 100 && V.vibReson > 0.5) {
				const c = 25 * Math.round(V.regime / 25);
				if (!(this.cases[c] >= V.vibReson)) { this.cases[c] = V.vibReson; }
			}
			if (++this.n % 5 === 0) {
				this.pts.push(borner(this.fort, 0, 100));
				if (this.pts.length > 121) { this.pts.shift(); }
				this.fort = 0;
				this.version++;
			}
		}
		/* plage de regime ou la resonance a depasse la moitie de son maximum ; rien tant qu'elle est faible */
		plage() {
			let maxi = 0, a = 1e9, b = 0;
			for (const c in this.cases) { maxi = Math.max(maxi, this.cases[c]); }
			if (maxi < 5) { return null; }
			for (const c in this.cases) { if (this.cases[c] >= maxi / 2) { a = Math.min(a, Number(c)); b = Math.max(b, Number(c)); } }
			return { a: a - 25, b: b + 25 };
		}
	}

