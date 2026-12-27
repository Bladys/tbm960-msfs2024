	/* ============================== 4. Avion : masse et centrage ============================== */

	/* silhouette vue de dessus, relevee sur notre modele 3D, en centimetres : x vers la droite, y vers l'arriere */
	const SILHOUETTE = /*SILHOUETTE*/null;

	/* tableaux du manuel, section 5 [O] : releves par outils/extrait_manuel.py */
	const MANUEL = /*MANUEL*/null;

	/* postes de chargement : numero du simulateur, nom, bras en pouces [O 6.4], masse maximale [O 2.5 pour les soutes, E pour les sieges] */
	const POSTES = [
		{ n: 1, nom: "Pilote", bras: 178.5, max: 300 }, { n: 2, nom: "Copilote", bras: 178.5, max: 300 },
		{ n: 3, nom: "Mil. gauche", bras: 224.8, max: 300 }, { n: 4, nom: "Mil. droit", bras: 224.8, max: 300 },
		{ n: 5, nom: "Arr. gauche", bras: 267.1, max: 300 }, { n: 6, nom: "Arr. droit", bras: 267.1, max: 300 },
		{ n: 7, nom: "Soute arri\u00e8re", bras: 303.0, max: 220 }, { n: 8, nom: "Coffre avant", bras: 128.0, max: 110 }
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

	/* liste des limites depassees ; vide = tout est bon. ausol : la masse au parking admise est celle du roulage */
	function limites(C, ausol) {
		const r = [], maxi = ausol ? MASSES.roulage : MASSES.decollage;
		if (C.total > maxi) { r.push("Trop lourd de " + masse(C.total - maxi)); }
		if (C.sans > MASSES.sansCarburant) { r.push("Sans carburant : trop lourd de " + masse(C.sans - MASSES.sansCarburant)); }
		/* au roulage la limite avant est la meme, decalee du carburant de roulage : 7430 a 7650 lb au lieu de 7394 a 7615 lb */
		const w = ausol && C.total > 7394 ? C.total - 35 : C.total;
		if (C.cg < interpoler(CENTRAGE_AVANT, w)) { r.push(C.total > 7394 ? "Trop lourd pour ce centrage" : "Centrage trop avant"); }
		if (C.cg > interpoler(CENTRAGE_ARRIERE, w)) { r.push("Centrage trop arri\u00e8re"); }
		if (r.length === 0) {
			if (C.cgSans < interpoler(CENTRAGE_AVANT, C.sans)) { r.push("R\u00e9servoirs vides : centrage trop avant"); }
			if (C.cgSans > interpoler(CENTRAGE_ARRIERE, C.sans)) { r.push("R\u00e9servoirs vides : centrage trop arri\u00e8re"); }
		}
		return r;
	}

	/* autonomie en heures ; negatif si le debit est trop faible pour etre calculee */
	function autonomie(V) { return V.debit > 8 ? (V.gauche + V.droite) / V.debit : -1; }

	/* ============================== 5. Performances du manuel ============================== */

	/* decrochage volets LDG : masse en lb, vitesse en KIAS [O 5.6.1] */
	const TABLE_DECROCHAGE_LDG = [[4850, 53], [5512, 57], [6579, 61], [7394, 65]];
	const PISTES = [["Dure et s\u00e8che", 1], ["Herbe dure", 1.07], ["Herbe courte", 1.1], ["Dure, mouill\u00e9e", 1.15], ["Herbe haute", 1.25], ["Glissante", 1.3]];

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
	/* tableaux : liste triee par masse. Sous la plus petite valeur d'un tableau, on garde celle-ci, plus prudente ; au-dela de la plus grande, on ne calcule pas */
	function lireTableaux(tableaux, champs, lb, alt, ecartIsa) {
		const t0 = tableaux[0], der = tableaux[tableaux.length - 1];
		if (lb > der.lb + 0.5) { return { refus: "Masse au-dessus du tableau (" + masse(der.lb) + ")" }; }
		if (alt > t0.alt[t0.alt.length - 1] + 0.5) { return { refus: "Altitude au-dessus du tableau (" + milliers(t0.alt[t0.alt.length - 1]) + " ft)" }; }
		if (ecartIsa > t0.isa[t0.isa.length - 1] + 0.05) { return { refus: "Trop chaud pour le tableau (ISA +" + t0.isa[t0.isa.length - 1] + " \u00b0C)" }; }
		const m = rang(tableaux.map(x => x.lb), lb), a = rang(t0.alt, alt), t = rang(t0.isa, ecartIsa), r = {};
		champs.forEach(c => { const x = plan(tableaux[m.i][c], a, t), y = plan(tableaux[m.i + 1][c], a, t); r[c] = x + (y - x) * m.f; });
		return r;
	}
	/* C : masse, alt, temp, vent, piste, separateur */
	function performances(C) {
		const e = C.temp - isa(C.alt), k = correction(C.vent, C.piste), D = MANUEL.decollage.filter(x => x.sep === C.separateur), A = MANUEL.atterrissage;
		const dec_ = lireTableaux(D, ["trq", "roulage", "d50"], C.masse, C.alt, e), mon = lireTableaux(MANUEL.montee, ["vz"], C.masse, C.alt, e), att = lireTableaux(A, ["roulage", "d50"], C.masse, C.alt, e);
		if (!dec_.refus) {
			dec_.roulage *= k; dec_.d50 *= k;
			dec_.vr = Math.round(interpoler(D.map(x => [x.lb, x.vr]), C.masse));
			dec_.v50 = Math.round(interpoler(D.map(x => [x.lb, x.v50]), C.masse));
		}
		if (!mon.refus && C.separateur) { mon.refus = "Pas de tableau avec le s\u00e9parateur d'inertie"; }
		if (!att.refus) {
			att.roulage *= k; att.d50 *= k;
			att.vapp = Math.round(interpoler(A.map(x => [x.lb, x.vapp]), C.masse));
			att.vtoucher = Math.round(interpoler(A.map(x => [x.lb, x.vtoucher]), C.masse));
			att.vs = Math.round(interpoler(TABLE_DECROCHAGE_LDG, C.masse));
		}
		return { ecartIsa: e, decollage: dec_, montee: mon, atterrissage: att };
	}

	/* ============================== 6. Alarmes ============================== */

	/* messages du contrat : texte de l'avion par niveau (2 ambre, 3 rouge, 1 blanc) et sens en francais [O 3.12] */
	const MESSAGES = [
		{ cle: "casItt", t: { 3: "ITT", 2: "ITT HI" }, s: "Temp\u00e9rature de turbine trop haute" },
		{ cle: "casNg", t: { 3: "NG" }, s: "Ng au-dessus de la limite" },
		{ cle: "casProp", t: { 3: "PROP" }, s: "R\u00e9gime d'h\u00e9lice trop haut" },
		{ cle: "casHuileP", t: { 3: "OIL PRESS" }, s: "Pression d'huile hors limites" },
		{ cle: "casHuileT", t: { 3: "OIL TEMP" }, s: "Temp\u00e9rature d'huile hors limites" },
		{ cle: "casFadec", t: { 3: "FADEC FAIL", 2: "FADEC FAULT" }, s: "D\u00e9faut de la r\u00e9gulation moteur" },
		{ cle: "casChip", t: { 2: "CHIP" }, s: "Limaille dans l'huile" },
		{ cle: "casProt", t: { 2: "ENG PROT ACTIVE" }, s: "Protection moteur en action" },
		{ cle: "casExceed", t: { 2: "EXCEEDANCE" }, s: "D\u00e9passement enregistr\u00e9" },
		{ cle: "casNp", t: { 2: "NP 2000 MAX" }, s: "H\u00e9lice command\u00e9e \u00e0 2 000 tr/min" },
		{ cle: "casMism", t: { 2: "FEATHER MISMATCH" }, s: "H\u00e9lice pas en drapeau" },
		{ cle: "casAbort", t: { 1: "ABORTING START" }, s: "D\u00e9marrage interrompu" },
		{ cle: "casSec", t: { 1: "FEATHER SECURED" }, s: "H\u00e9lice tenue en drapeau" }
	];

	/* liste triee, la plus grave en premier : { n: niveau, t: texte, s: sens } */
	function alarmes(V) {
		const r = [], aj = (n, t, s) => r.push({ n: n, t: t, s: s });
		MESSAGES.forEach(m => { const n = Math.round(V[m.cle]); if (n > 0) { aj(n, m.t[n] || m.t[3] || m.t[2] || m.t[1], m.s); } });
		const ouvertes = V.p0 > 0.01 || V.p1 > 0.01 || V.p2 > 0.01 || V.p3 > 0.01, vol = V.sol < 0.5, tourne = V.feu > 0.5;
		if (ouvertes) { aj(vol || tourne ? 3 : 1, "PORTE OUVERTE", vol ? "Une porte est ouverte en vol" : "Une porte ou un coffre est ouvert"); }
		if (V.capotG > 0.5 || V.capotD > 0.5) { aj(tourne ? 3 : 1, "CAPOT OUVERT", "Un capot moteur est ouvert"); }
		if (V.cales > 0.5 && !vol) { aj(tourne ? 2 : 1, "CALES POS\u00c9ES", tourne ? "\u00c0 retirer avant de rouler" : "Cales devant les roues"); }
		if (V.parc > 0.5) { aj(tourne ? 2 : 1, "GROUPE DE PARC", tourne ? "\u00c0 d\u00e9brancher avant de rouler" : "Avion aliment\u00e9 par le groupe"); }
		const total = V.gauche + V.droite, bas = Math.min(V.gauche, V.droite);
		if (total > 0 && bas < 9) { aj(2, "CARBURANT BAS", "Moins de " + volume(9) + " dans un r\u00e9servoir"); }
		if (Math.abs(V.gauche - V.droite) > ECART_MAX) { aj(2, "\u00c9CART CARBURANT", volume(Math.abs(V.gauche - V.droite)) + " entre les r\u00e9servoirs"); }
		if (V.uHuile > 1.05) { aj(V.uHuile > 3 ? 2 : 1, "NIVEAU D'HUILE", "Compl\u00e9ter de " + huile(V.uHuile)); }
		if (V.attente > 0.5 && !tourne) { aj(1, "D\u00c9MARREUR", "Attendre " + chrono(V.attente) + " avant un essai"); }
		return r.map((a, i) => { a.i = i; return a; }).sort((a, b) => b.n - a.n || a.i - b.i);
	}

	/* ============================== 7. Regles au sol ============================== */

	const moteurTourne = V => V.feu > 0.5 || V.np > 10;
	function refusSol(V) { return V.sol < 0.5 ? "Avion en vol : commande refus\u00e9e." : V.vsol > 0.5 ? "Avion en mouvement : arr\u00eatez-vous d'abord." : ""; }
	/* demarrage, ventilation apres une interruption, ventilation manuelle : le demarreur entraine le moteur */
	const demarreur = V => { const e = Math.round(V.fadec); return e === 3 || e === 7 || (e === 5 && V.ventil > 0.5); };
	function refusHelice(V) { return V.feu > 0.5 ? "Moteur en marche : personne ne s'approche de l'h\u00e9lice." : demarreur(V) ? "Le d\u00e9marreur tourne : personne ne s'approche de l'h\u00e9lice." : V.np > 10 ? "L'h\u00e9lice tourne encore : attendez son arr\u00eat." : ""; }
	/* position de 0 a 1, que le jeu la donne de 0 a 1 ou de 0 a 100 */
	const part = x => borner(x > 1.001 ? x / 100 : x, 0, 1);

	/* tout ce qui s'ouvre ou se pose autour de l'avion : pos rend la position (0 a 1), refus la raison d'un refus avant d'ouvrir ou de fermer, agir envoie la commande */
	const porte = (nom, point, mots) => ({
		nom: nom, ouvrir: "Ouvrir", fermer: "Fermer", mots: mots || ["FERM\u00c9E", "OUVERTE"], pos: V => part(V["p" + point]), but: V => V["b" + point] > 50, ordre: (oui, l) => l.poser("b" + point, oui ? 100 : 0),
		refus: (V, oui) => oui ? refusSol(V) || refusHelice(V) : "",
		agir: oui => ecrire("INTERACTIVE POINT GOAL:" + point, "percent", oui ? 100 : 0)
	});
	const capot = (nom, cle, variable) => ({
		nom: nom, ouvrir: "Ouvrir", fermer: "Fermer", mots: ["FERM\u00c9", "OUVERT"], pos: V => part(V[cle + "Pos"]), but: V => V[cle] > 0.5, ordre: (oui, l) => l.poser(cle, oui ? 1 : 0),
		refus: (V, oui) => oui ? refusSol(V) || refusHelice(V) : cle === "capotG" && V.bouchon > 0.001 ? "Remettez d'abord le bouchon d'huile." : "",
		agir: oui => ecrire(PRE + variable, "number", oui ? 1 : 0)
	});
	const AU_SOL = {
		cabine: porte("Porte de cabine", 0),
		pilote: porte("Porte pilote", 1),
		coffre: porte("Coffre avant", 2, ["FERM\u00c9", "OUVERT"]),
		issue: porte("Issue de secours", 3),
		capotG: capot("Capot gauche", "capotG", "CAPOT_GAUCHE_OUVERT"),
		capotD: capot("Capot droit", "capotD", "CAPOT_DROIT_OUVERT"),
		cales: {
			nom: "Cales de roue", ouvrir: "Poser", fermer: "Retirer", mots: ["RETIR\u00c9ES", "POS\u00c9ES"], pos: V => V.cales > 0.5 ? 1 : 0, ordre: (oui, l) => l.poser("cales", oui ? 1 : 0),
			refus: (V, oui) => V.sol < 0.5 ? "Avion en vol : commande refus\u00e9e." : oui ? refusSol(V) || refusHelice(V) : "",
			/* la variable seule : l'evenement COVER_SET ne marche qu'a pied, hors de l'avion */
			agir: oui => ecrire("COVER ON:0", "bool", oui ? 1 : 0)
		},
		parc: {
			nom: "Groupe de parc", ouvrir: "Appeler", fermer: "Renvoyer", mots: ["ABSENT", "BRANCH\u00c9"], pos: V => 0.6 * part(V.gpuApproche) + 0.4 * part(V.gpuCable), but: V => V.gpuDemande > 0.5, ordre: (oui, l) => l.poser("gpuDemande", oui ? 1 : 0),
			refus: (V, oui) => !oui ? "" : refusSol(V) || refusHelice(V) || (V.p4 > 0.01 ? "Un groupe du simulateur est d\u00e9j\u00e0 branch\u00e9." : ""),
			agir: oui => { const x = oui ? 1 : 0; ecrire(PRE + "GPU_DEMANDE", "number", x); ecrire(PRE + "GPU_BRANCHER", "number", x); }
		},
		oxygene: {
			nom: "Trappe d'oxyg\u00e8ne", ouvrir: "Ouvrir", fermer: "Fermer", mots: ["FERM\u00c9E", "OUVERTE"], pos: V => part(V.oxygenePos), but: V => V.oxygene > 0.5, ordre: (oui, l) => l.poser("oxygene", oui ? 1 : 0),
			refus: (V, oui) => oui ? refusSol(V) || refusHelice(V) : "",
			agir: oui => ecrire(PRE + "TRAPPE_OXYGENE_OUVERTE", "number", oui ? 1 : 0)
		}
	};

	/* ============================== 8. Entretien ============================== */

	/* pieces suivies : travail du contrat, nom, lecture (0 a 100 %), detail */
	const PIECES = [
		{ n: 1, nom: "Huile moteur", bouton: "Remplir", cles: ["uHuile"], u: V => V.uHuile <= 1 ? 50 * V.uHuile : borner(50 + (V.uHuile - 1) * 17.5, 0, 100), d: V => V.uHuile < 0.05 ? "plein" : "- " + huile(V.uHuile) },
		{ n: 2, nom: "Pneus  N / G / D", bouton: "Changer", cles: ["uPneuN", "uPneuG", "uPneuD"] },
		{ n: 3, nom: "Freins  G / D", bouton: "Changer", cles: ["uFreinG", "uFreinD"] },
		{ n: 4, nom: "Batterie", bouton: "Changer", cles: ["uBatt"] },
		{ n: 5, nom: "D\u00e9marreur-g\u00e9n\u00e9ratrice", bouton: "Changer", cles: ["uDemar"] },
		{ n: 6, nom: "Bougies d'allumage", bouton: "Changer", cles: ["uBougies"] },
		{ n: 7, nom: "Filtre \u00e0 carburant", bouton: "Changer", cles: ["uFiltre"] },
		{ n: 8, nom: "Hydraulique, 100 h", bouton: "Visiter", cles: ["uHydrau"], d: V => { const h = Math.round(100 - borner(V.uHydrau, 0, 100)); return h < 1 ? "\u00e0 faire" : "dans " + h + " h"; } },
		{ n: 9, nom: "Compresseur", bouton: "Laver", cles: ["uCompr"] },
		{ n: 10, nom: "Partie chaude", bouton: "Visiter", cles: ["uChaud"] },
		{ n: 11, nom: "Bords d'attaque des pales", bouton: "R\u00e9parer", cles: ["uHelice"] }
	];
	const TRAVAUX = {
		1: "Plein d'huile fait", 2: "Pneus remplac\u00e9s", 3: "Garnitures de frein remplac\u00e9es", 4: "Batterie remplac\u00e9e", 5: "D\u00e9marreur-g\u00e9n\u00e9ratrice remplac\u00e9", 6: "Bougies remplac\u00e9es",
		7: "Filtre \u00e0 carburant remplac\u00e9", 8: "Visite hydraulique faite", 9: "Compresseur lav\u00e9", 10: "Visite de la partie chaude faite", 11: "Bords d'attaque r\u00e9par\u00e9s",
		12: "D\u00e9passements effac\u00e9s", 13: "Avion remis \u00e0 neuf", 99: "Tout est remis \u00e0 z\u00e9ro"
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

