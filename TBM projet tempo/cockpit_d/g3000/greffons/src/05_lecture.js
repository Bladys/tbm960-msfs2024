/* 05_lecture.js : lit le simulateur et les variables de l'avion, remplit l'objet m que toutes nos pages dessinent.
   Contrats : systemes/CONTRAT.md (moteur, FADEC, usure), comportements/A_LIRE.md (air, degivrage, oxygene, commandes).
   Une variable absente se lit 0. G.NUM (numeros des barres et des circuits) est ecrit par outils/assemble.py depuis systems.cfg. */
G.PRE = "L:1:TBM960_";
G.defauts = {};
G.lire = function (nom, unite) {
	try { const v = Number(SimVar.GetSimVarValue(nom, unite)); return isFinite(v) ? v : 0; }
	catch (e) { if (!G.defauts[nom]) { G.defauts[nom] = 1; console.error("TBM960, lecture de " + nom + " : " + e); } return 0; }
};
G.ecrire = function (nom, unite, v) {
	try { const p = SimVar.SetSimVarValue(nom, unite, v); if (p && p.catch) { p.catch(function () { }); } }
	catch (e) { if (!G.defauts[nom]) { G.defauts[nom] = 1; console.error("TBM960, ecriture de " + nom + " : " + e); } }
};
G.L = n => G.lire(G.PRE + n, "number");
G.ecrireL = (n, v) => G.ecrire(G.PRE + n, "number", v);
G.num = (genre, nom) => { const t = G.NUM && G.NUM[genre], n = t && t[nom]; if (!n && !G.defauts[nom]) { G.defauts[nom] = 1; console.error("TBM960, numero inconnu : " + genre + " " + nom); } return n || 0; };

/* suivi d'un seuil avec retour decale : vrai sous (ou sur) a, faux de l'autre cote de b */
G.Seuil = class { constructor(a, b) { this.a = a; this.b = b; this.v = false; } maj(x) { const bas = this.a < this.b; if (this.v ? (bas ? x > this.b : x < this.b) : (bas ? x < this.a : x > this.a)) { this.v = !this.v; } return this.v; } };

/* ENGINE AIRFRAME 1 : huile, couple, helice ; ENGINE AIRFRAME 2 : Ng, debit, ITT ; FUEL GAGE 1 et 2 : jauge gauche, jauge droite */
G.MESURES = ["cMesures1", "cMesures2", "cJauge1", "cJauge2"];
G.Lecture = class {
	/* role : "MFD" ou "PFD" (tout), "GTC" (pages tactiles seulement) */
	constructor(role) {
		const m = this.m = { cas: [], casDepuis: 0, lfe: null, lfeNom: "", lfeDest: null, repere: null, vBus: [0, 0, 0, 0, 0], portes: [0, 0, 0, 0, 0], usure: {}, comRx1: 0, comRx2: 0, comTx1: 0, comTx2: 0 };
		this.v = {}; this.T = [{ p: 0, L: [], i: 0, r: 0 }, { p: 0.2, L: [], i: 0, r: 0 }, { p: 1, L: [], i: 0, r: 0 }]; this.fms = null; this.gpsVu = 0;
		const tout = role !== "GTC", a = (g, c, n, u, f) => { this.T[g].L.push([c, n, u || "number", f || 1]); this.v[c] = 0; }, L = (g, c, n) => a(g, c, G.PRE + n), e = (genre, nom) => ":" + G.num(genre, nom);
		/* moteur : valeurs du FADEC de l'avion ; celles du jeu ne servent que si nos systemes ne tournent pas (SYS_T1 = 0) */
		L(1, "sys", "SYS_T1"); L(1, "etat", "FADEC_ETAT"); L(0, "ng", "NG_PCT"); L(0, "itt", "ITT_C"); L(1, "ventilT", "VENTIL_T"); L(1, "demAttente", "DEM_ATTENTE"); L(1, "ventilManuelle", "VENTIL_MANUELLE"); L(1, "modeMoteur", "ENGINE_MODE");
		a(1, "manette", "GENERAL ENG THROTTLE LEVER POSITION:1", "percent"); a(1, "feu", "GENERAL ENG COMBUSTION:1", "bool"); a(1, "allumage", "TURB ENG IS IGNITING:1", "bool"); a(1, "starter", "GENERAL ENG STARTER:1", "bool"); a(1, "jNg", "TURB ENG N1:1", "percent");
		L(1, "selecteur", "SELECTEUR"); a(1, "pompe", "FUELSYSTEM PUMP ACTIVE:1", "bool"); a(1, "fuelPsi", "GENERAL ENG FUEL PRESSURE:1", "psi"); L(1, "lfeV", "LFE"); L(1, "lfeSource", "LFE_SOURCE"); L(1, "lfeSaisie", "LFE_SAISIE"); L(1, "cabAlt", "CAB_ALT"); L(1, "cabTaux", "CAB_VZ"); L(1, "cabDiff", "CAB_DP");
		if (!tout) {
			[["hCell", "U_H_CELL"], ["hMot", "U_H_MOT"], ["departs", "U_DEPARTS"], ["atter", "U_ATTER"], ["durs", "U_DURS"], ["huile", "U_HUILE"], ["xItt", "DEP_ITT_S"], ["xNg", "DEP_NG_S"], ["xTrq", "DEP_TRQ_S"], ["xNp", "DEP_NP_S"], ["pneuN", "U_PNEU_N"], ["pneuG", "U_PNEU_G"], ["pneuD", "U_PNEU_D"], ["freinG", "U_FREIN_G"], ["freinD", "U_FREIN_D"], ["batt", "U_BATT"], ["demar", "U_DEMAR"], ["bougies", "U_BOUGIES"], ["filtre", "U_FILTRE"], ["chaud", "U_CHAUD"], ["compr", "U_COMPR"], ["helice", "U_HELICE"]].forEach(q => L(2, "u_" + q[0], q[1]));
		} else {
			L(0, "trq", "TRQ_PCT"); L(0, "np", "NP_TR"); a(0, "jTrq", "ENG TORQUE:1", "foot pounds", 1 / 24.42); a(0, "jNp", "PROP RPM:1", "rpm"); L(1, "oilP", "HUILE_PSI"); L(1, "oilC", "HUILE_C"); a(1, "jOilP", "GENERAL ENG OIL PRESSURE:1", "psi"); a(1, "jOilC", "GENERAL ENG OIL TEMPERATURE:1", "celsius"); L(1, "demT", "DEM_T"); L(1, "trqMax", "TRQ_DISPO"); a(1, "gph", "L:1:TBM960_DEBIT_GPH", "number");
			a(1, "com1", "COM ACTIVE FREQUENCY:1", "MHz"); a(1, "com1s", "COM STANDBY FREQUENCY:1", "MHz"); a(1, "com2", "COM ACTIVE FREQUENCY:2", "MHz"); a(1, "com2s", "COM STANDBY FREQUENCY:2", "MHz"); a(1, "emet2", "COM TRANSMIT:2", "bool");
			/* QUANTITY ne compte deja pas l'inutilisable (documentation du jeu : TOTAL QUANTITY est celle qui le compte) */
			a(1, "carbG", "FUELSYSTEM TANK QUANTITY:1", "gallons"); a(1, "carbD", "FUELSYSTEM TANK QUANTITY:2", "gallons"); L(1, "auxBp", "AUX_BP"); L(1, "selMan", "FUEL_MAN"); a(2, "masse", "TOTAL WEIGHT", "pounds", 0.45359237); a(2, "utilise", "GENERAL ENG FUEL USED SINCE START:1", "pounds", 1 / 6.7);
			/* electricite */
			L(1, "genSel", "GENERATRICE"); L(1, "source", "SOURCE"); L(1, "barre", "BARRE"); L(1, "essTie", "ESS_TIE"); a(1, "g1i", "ELECTRICAL GENERATOR SWITCH:1", "bool"); a(1, "g1a", "ELECTRICAL GENERATOR ACTIVE:1", "bool"); a(1, "g1A", "ELECTRICAL GENERATOR AMPS:1", "amperes"); a(1, "g2i", "ELECTRICAL GENERATOR SWITCH:2", "bool"); a(1, "g2a", "ELECTRICAL GENERATOR ACTIVE:2", "bool"); a(1, "g2A", "ELECTRICAL GENERATOR AMPS:2", "amperes");
			a(1, "batOn", "ELECTRICAL MASTER BATTERY:1", "bool"); a(1, "batV", "ELECTRICAL BATTERY VOLTAGE:1", "volts"); a(1, "batA", "ELECTRICAL BATTERY LOAD:1", "amperes"); a(1, "gpuOn", "EXTERNAL POWER ON:1", "bool"); a(1, "gpuPrise", "EXTERNAL POWER AVAILABLE:1", "bool"); L(1, "gpuCable", "GPU_CABLE");
			["BusPrincipal", "ESS_BUS_1", "ESS_BUS_2", "BATT_BUS", "BUS_1", "BUS_2", "BUS_3", "BUS_4", "BUS_5"].forEach(n => a(1, "V_" + n, "ELECTRICAL BUS VOLTAGE" + e("bus", n), "volts"));
			/* cellule */
			for (let i = 0; i < 5; i++) { a(1, "porte" + i, "INTERACTIVE POINT OPEN EX1:" + i, "percent over 100"); }
			a(1, "volets", "TRAILING EDGE FLAPS LEFT ANGLE", "degrees"); a(1, "trimP", "ELEVATOR TRIM PCT EX2", "percent"); a(1, "trimD", "RUDDER TRIM PCT", "percent"); a(1, "trimG", "AILERON TRIM PCT", "percent"); a(1, "sol", "SIM ON GROUND", "bool"); a(1, "parc", "BRAKE PARKING POSITION", "bool"); a(1, "trainL", "GEAR HANDLE POSITION", "percent over 100");
			a(1, "train0", "GEAR CENTER POSITION", "percent over 100"); a(1, "train1", "GEAR LEFT POSITION", "percent over 100"); a(1, "train2", "GEAR RIGHT POSITION", "percent over 100"); a(1, "ap", "AUTOPILOT MASTER", "bool"); a(1, "yd", "AUTOPILOT YAW DAMPER", "bool"); a(1, "alt", "PRESSURE ALTITUDE", "feet"); a(1, "ias", "AIRSPEED INDICATED", "knots");
			/* air, degivrage, oxygene : variables de la zone comportements, copiees sous le nom que lisent les pages */
			[["cpcs", "CPCS"], ["bleed", "BLEED"], ["bleedAir", "BLEED_AIR"], ["dump", "DUMP"], ["ramAir", "RAM_AIR"], ["fan", "FAN"], ["cabineCtrl", "CABINE_CTRL"], ["desembuage", "DESEMBUAGE"], ["cabTemp", "CAB_TEMP"], ["tempVoulue", "TEMP_VOULUE"], ["degivMan", "DEGIV_MAN"], ["sep", "SEPARATEUR"], ["sepPos", "SEPARATEUR_POS"], ["boudins", "BOUDINS"], ["boudinsT", "BOUDINS_T"], ["helDegiv", "HELICE_DEGIV"], ["helDegivT", "HELICE_DEGIV_T"], ["pareBrise", "PAREBRISE"], ["pareBriseT", "PAREBRISE_T"], ["oxy", "OXY_PSI"], ["oxygene", "OXYGENE"], ["oxyPass", "OXY_PASSAGERS"], ["masques", "MASQUES_SORTIS"],
				["casPressu", "CAS_PRESSU_OFF"], ["casCabAlt", "CAS_CAB_ALT"], ["casCabDp", "CAS_CAB_DP"], ["casSecours", "CAS_PRESSU_BACKUP"], ["casEcs", "CAS_ECS"], ["casOxy", "CAS_USE_OXY"], ["casGivre", "CAS_GIVRE"], ["casGivrePanne", "CAS_GIVRE_PANNE"], ["casSep", "CAS_SEPARATEUR"], ["casBoudins", "CAS_BOUDINS"], ["casHelice", "CAS_HELICE_DEGIV"], ["casHeliceSol", "CAS_HELICE_SOL"], ["casPitotFroid", "CAS_PITOT_FROID"], ["casPitotChaud", "CAS_PITOT_CHAUD"], ["casPalette", "CAS_PALETTE_FROIDE"], ["casPaletteChaude", "CAS_PALETTE_CHAUDE"], ["casVide", "CAS_VIDE"], ["casHomesafe", "CAS_HOMESAFE"],
				["casItt", "CAS_ITT"], ["casNg", "CAS_NG"], ["casProp", "CAS_PROP"], ["casHuileP", "CAS_HUILE_P"], ["casHuileT", "CAS_HUILE_T"], ["casExceed", "CAS_EXCEED"], ["casEngprot", "CAS_ENGPROT"], ["casAbort", "CAS_ABORT"], ["casDrapeau", "CAS_FEATHER_MISM"], ["casDrapeauOk", "CAS_FEATHER_SEC"], ["casNp2000", "CAS_NP2000"], ["casFadec", "CAS_FADEC"], ["casChip", "CAS_CHIP"], ["casFiltre", "CAS_FILTRE"], ["casTrain", "ALARME_TRAIN"], ["casO2", "CAS_O2_CYL"]].forEach(q => L(1, q[0], q[1]));
			[["cPitotG", "Circuit_PITOT_L"], ["cPitotD", "Circuit_PITOT_R_STALL"], ["cMesures1", "Circuit_ENGINE_AIRFRAME_1"], ["cMesures2", "Circuit_ENGINE_AIRFRAME_2"], ["cJauge1", "Circuit_FUEL_GAGE_1"], ["cJauge2", "Circuit_FUEL_GAGE_2"], ["cRadar", "Circuit_WXR"], ["cTrafic", "Circuit_TAS"], ["cXpdr1", "Circuit_XPDR_1"], ["cXpdr2", "Circuit_XPDR_2"], ["cVoletsSig", "Circuit_FLAPS_SIG"], ["cAoa", "Circuit_AOA"], ["cAhrs1", "Circuit_AHRS_1"], ["cAhrs2", "Circuit_AHRS_2"], ["cAdc1", "Circuit_ADC_1"], ["cAdc2", "Circuit_ADC_2"], ["cApCtrl", "Circuit_AP_CTRL"], ["cApServos", "Circuit_AP_SERVOS"], ["cAudio", "Circuit_AUDIO"]].forEach(q => a(1, q[0], "CIRCUIT ON" + e("circuit", q[1]), "bool"));
			a(1, "pitotSel", "PITOT HEAT SWITCH:1", "bool");
		}
		this.tout = tout; this.dt = 0; this.durMes = G.MESURES.map(() => new G.Duree()); this.vuMes = [false, false, false, false]; this.p3 = new G.Seuil(80, 83); this.psi = new G.Seuil(10, 12); this.lireTout();
	}
	un(d) { this.v[d[0]] = G.lire(d[1], d[2]) * d[3]; }
	lireTout() { this.T.forEach(t => t.L.forEach(d => this.un(d))); this.calcule(); }
	/* groupes lents lus par tranches egales a chaque image */
	maj(dt) {
		this.dt = dt; this.T.forEach(t => {
			const n = t.L.length; if (!n) { return; } if (!t.p) { t.L.forEach(d => this.un(d)); return; }
			t.r += n * dt / t.p; let k = Math.min(n, Math.floor(t.r)); t.r -= Math.floor(t.r); while (k-- > 0) { this.un(t.L[t.i]); t.i = (t.i + 1) % n; }
		}); this.calcule(); return this.m;
	}
	calcule() {
		const v = this.v, m = this.m, sys = v.sys > 0; let k;
		for (k in v) { if (k[1] !== "_") { m[k] = v[k]; } else if (k[0] === "u") { m.usure[k.slice(2)] = v[k]; } }
		m.ng = sys ? v.ng : v.jNg; m.itt = v.itt; m.etat = sys ? v.etat : v.feu ? 4 : v.starter ? 3 : 2;
		m.reservoir = v.selecteur > 1.5 ? 0 : v.selecteur > 0.5 ? 2 : 1; m.manetteRalenti = Math.abs(v.manette) < 2 ? 1 : 0; m.casFuelP = this.psi.maj(v.fuelPsi) ? 3 : 0;
		/* terrain d'arrivee : valeur retenue par la pressurisation, nom donne par le plan de vol */
		const f = this.fms; m.lfeDest = f ? f.alt : null; m.lfeSource = Math.round(v.lfeSource); m.lfe = Math.round(v.lfeV); m.lfeNom = m.lfeSource === 1 && f ? f.nom : "";
		if (!this.tout) { return; }
		m.trq = Math.max(0, sys ? v.trq : v.jTrq); m.np = sys ? v.np : v.jNp; m.oilP = sys ? v.oilP : v.jOilP; m.oilC = sys ? v.oilC : v.jOilC; m.trqMax = v.trqMax > 5 ? v.trqMax : 100; m.comActif = v.emet2 ? 2 : 1;
		m.pompeMode = v.auxBp > 1.5 ? "AUTO" : v.auxBp > 0.5 ? "ON" : "OFF"; m.selMode = m.reservoir === 0 ? "" : v.selMan ? "MAN" : "AUTO"; m.gwKg = v.masse; m.fuelUsed = v.utilise;
		/* mesures perdues, un bit par disjoncteur (p799, p800). On n'y croit que si ce circuit a deja ete vu en marche, ou si un voisin de la meme barre repond : un mauvais numero de circuit ne doit pas barrer la bande */
		const sain = v.cAdc1 > 0 || G.MESURES.some(n => v[n] > 0); m.sansMesure = 0;
		for (k = 0; k < 4; k++) { const on = v[G.MESURES[k]] > 0; if (on) { this.vuMes[k] = true; } if (this.durMes[k].maj(!on && (sain || this.vuMes[k]), this.dt) > 1.2) { m.sansMesure |= 1 << k; } }
		/* boite audio : on ne la dit en panne que si elle a deja marche */
		if (v.cAudio > 0) { this.vuAudio = true; } m.sansAudio = this.vuAudio && !(v.cAudio > 0) ? 1 : 0;
		/* electricite : l'etat « active » du jeu reste a 1 interrupteur coupe, il se lit donc avec l'interrupteur */
		m.genPri = v.g1i && v.g1a && v.jNg > 40 ? 1 : 0; m.genSec = v.g2i && v.g2a && v.jNg > 40 ? 1 : 0; m.genA = m.genPri ? Math.max(0, v.g1A) : m.genSec ? Math.max(0, v.g2A) : 0; m.genSel = Math.round(v.genSel);
		m.vMain = v.V_BusPrincipal; m.vEss1 = v.V_ESS_BUS_1; m.vEss2 = v.V_ESS_BUS_2; m.vBattBus = v.V_BATT_BUS; for (k = 0; k < 5; k++) { m.vBus[k] = v["V_BUS_" + (k + 1)]; m.portes[k] = v["porte" + k]; }
		/* tension aux bornes : batterie reliee, c'est celle de la barre, 28 V quand la generatrice debite (p231, p315). La valeur du jeu est celle de la batterie seule, 24,9 V [lu dans le jeu] */
		m.vBatt = m.battV = v.batOn && m.vMain > 1 ? m.vMain : v.batV > 1 ? v.batV : 0; m.essV = m.vEss1; m.battA = v.batA; m.coupure = v.barre > 0.5 ? 0 : 1; m.gpuPrise = v.gpuPrise && v.gpuCable < 1 ? 1 : v.gpuCable > 0 ? 1 : 0;
		/* prelevement d'air : P3 quand l'etage intermediaire ne suffit pas, donc a bas regime (principe p828 ; seuil de Ng [E]) */
		m.p3 = m.etat === 4 && v.bleedAir && this.p3.maj(m.ng) ? 1 : 0; m.p25 = 0;
		m.pitotG = v.cPitotG; m.pitotD = v.cPitotD; m.palette = v.cPitotD; m.trainFaux = Math.max(Math.abs(v.train0 - v.trainL), Math.abs(v.train1 - v.trainL), Math.abs(v.train2 - v.trainL)) > 0.01 ? 1 : 0;
	}
	/* l'ecran central tient la destination du plan de vol a jour pour la pressurisation ; la saisie a la main garde la priorite */
	ecritLfe() {
		const f = this.fms, s = Math.round(this.v.lfeSource); if (s === 2) { return; }
		if (f && (s !== 1 || Math.abs(this.v.lfeSaisie - f.alt) > 0.5)) { G.ecrireL("LFE_SAISIE", f.alt); G.ecrireL("LFE_SOURCE", 1); this.v.lfeSaisie = f.alt; this.v.lfeSource = 1; }
		if (!f && s === 1) { G.ecrireL("LFE_SOURCE", 0); this.v.lfeSource = 0; }
	}
};
