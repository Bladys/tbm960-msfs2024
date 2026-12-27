/* Faux simulateur : le strict necessaire pour faire tourner TBM960_Ecran.js hors du jeu.
   Les noms, unites et sens sont ceux de la documentation MSFS 2024 ; un nom ou une unite inconnus font une erreur. */
"use strict";

/* [D] KOHLSMAN SETTING MB rend la valeur standard tant que KOHLSMAN SETTING STD est vrai */
function calageEffectif(e) { return e.calageStd ? 1013.25 : e.calageMb; }
const FAUX = { etat: null, lectures: 0, evenements: [], instrument: null };

/* nom de la variable -> [unites acceptees, fonction de l'etat du vol] */
const D2R = Math.PI / 180;
const VARIABLES = {
	"PLANE PITCH DEGREES": ["degrees", e => -e.tangage],
	"PLANE BANK DEGREES": ["degrees", e => -e.roulis],
	"AIRSPEED INDICATED": ["knots", e => e.ias],
	"AIRSPEED TRUE": ["knots", e => e.tas],
	"INDICATED ALTITUDE:1": ["feet", e => e.altitude + (calageEffectif(e) - e.qnh) * 27.3],
	"VERTICAL SPEED": ["feet per minute", e => e.vs],
	"PRESSURE ALTITUDE": ["feet", e => e.altitude],
	"PLANE HEADING DEGREES MAGNETIC": ["degrees", e => e.cap],
	"GPS GROUND MAGNETIC TRACK": ["degrees", e => e.route],
	"GROUND VELOCITY": ["knots", e => e.vsol],
	"MAGVAR": ["degrees", e => e.declinaison],
	"AMBIENT WIND VELOCITY": ["knots", e => e.vent],
	"AMBIENT WIND DIRECTION": ["degrees", e => e.ventDe],
	"AMBIENT TEMPERATURE": ["celsius", e => e.air],
	"SEA LEVEL PRESSURE": ["millibars", e => e.qnh],
	"PLANE ALT ABOVE GROUND MINUS CG": ["feet", e => e.hauteur],
	"TURN COORDINATOR BALL": ["number", e => e.bille],
	"G FORCE": ["gforce", e => e.g],
	"SIM ON GROUND": ["bool", e => e.auSol],
	"TOTAL WEIGHT": ["pounds", e => e.masse],
	"STALL WARNING": ["bool", e => e.decrochage],
	"KOHLSMAN SETTING MB:1": ["millibars", calageEffectif],
	"KOHLSMAN SETTING HG:1": ["inches of mercury", e => calageEffectif(e) / 33.8639],
	"KOHLSMAN SETTING STD:1": ["bool", e => e.calageStd],
	"TURB ENG MAX TORQUE PERCENT:1": ["percent", e => e.couple],
	"ENG TORQUE:1": ["foot pounds", e => e.couple * 24.42],
	"TURB ENG ITT:1": ["celsius", e => e.itt],
	"TURB ENG N1:1": ["percent", e => e.ng],
	"PROP RPM:1": ["rpm", e => e.np],
	"ENG FUEL FLOW GPH:1": ["gallons per hour", e => e.debit],
	"GENERAL ENG OIL PRESSURE:1": ["psi", e => e.huileP],
	"GENERAL ENG OIL TEMPERATURE:1": ["celsius", e => e.huileT],
	"GENERAL ENG COMBUSTION:1": ["bool", e => e.combustion],
	"GENERAL ENG STARTER:1": ["bool", e => e.demarreur],
	"TURB ENG IS IGNITING:1": ["bool", e => e.allumage],
	"GENERAL ENG THROTTLE LEVER POSITION:1": ["percent", e => e.manette],
	"FUELSYSTEM TANK QUANTITY:1": ["gallons", e => e.gauche],
	"FUELSYSTEM TANK QUANTITY:2": ["gallons", e => e.droite],
	"FUELSYSTEM VALVE SWITCH:1": ["bool", e => e.robinet],
	"FUELSYSTEM PUMP ACTIVE:1": ["bool", e => e.pompe],
	"FUELSYSTEM JUNCTION SETTING:1": ["number", e => e.selecteur],
	"FLAPS HANDLE INDEX": ["number", e => e.voletsIndex],
	"TRAILING EDGE FLAPS LEFT ANGLE": ["degrees", e => e.voletsAngle],
	"GEAR CENTER POSITION": ["percent over 100", e => e.trainAv],
	"GEAR LEFT POSITION": ["percent over 100", e => e.trainG],
	"GEAR RIGHT POSITION": ["percent over 100", e => e.trainD],
	"GEAR HANDLE POSITION": ["percent over 100", e => e.trainLevier],
	"GEAR CENTER STEER ANGLE PCT": ["percent over 100", e => e.roueAv],
	"ELEVATOR TRIM PCT EX2": ["percent", e => e.trimTangage],
	"AILERON TRIM PCT": ["percent", e => e.trimRoulis],
	"RUDDER TRIM PCT": ["percent", e => e.trimLacet],
	"BRAKE PARKING POSITION": ["bool", e => e.freinParc],
	"BRAKE LEFT POSITION EX1": ["percent", e => e.freinG],
	"BRAKE RIGHT POSITION EX1": ["percent", e => e.freinD],
	"ELECTRICAL BATTERY VOLTAGE:1": ["volts", e => e.battV],
	"ELECTRICAL BATTERY LOAD:1": ["amperes", e => e.battA],
	"ELECTRICAL BUS VOLTAGE:1": ["volts", e => e.busV],
	"ELECTRICAL GENERATOR VOLTAGE:1": ["volts", e => e.geneV],
	"ELECTRICAL GENERATOR AMPS:1": ["amperes", e => e.geneA],
	"ELECTRICAL GENERATOR ACTIVE:1": ["bool", e => e.geneOk],
	"ELECTRICAL GENERATOR SWITCH:1": ["bool", e => e.geneInter],
	"ELECTRICAL MASTER BATTERY:1": ["bool", e => e.battOk],
	"EXTERNAL POWER ON:1": ["bool", e => e.parcOk],
	"CIRCUIT AVIONICS ON:1": ["bool", e => e.battOk || e.parcOk ? 1 : 0],
	"INTERACTIVE POINT OPEN EX1:0": ["percent over 100", e => e.porteCabine],
	"INTERACTIVE POINT OPEN EX1:1": ["percent over 100", e => e.portePilote],
	"INTERACTIVE POINT OPEN EX1:2": ["percent over 100", e => e.coffre],
	"INTERACTIVE POINT OPEN EX1:3": ["percent over 100", e => e.issue],
	"INTERACTIVE POINT OPEN EX1:4": ["percent over 100", e => e.prise],
	"ENG ANTI ICE:1": ["bool", e => e.separateur],
	"PITOT HEAT": ["bool", e => e.pitot],
	"LIGHT NAV": ["bool", e => e.feuxNav],
	"LIGHT STROBE": ["bool", e => e.eclats],
	"LIGHT LANDING": ["bool", e => e.phares],
	"LIGHT TAXI": ["bool", e => e.phareRoulage]
};

const SimVar = {
	GetSimVarValue(nom, unite) {
		FAUX.lectures++;
		const v = VARIABLES[String(nom).toUpperCase()];
		if (!v) { console.error("faux simulateur : variable inconnue " + nom); return 0; }
		if (v[0] !== String(unite).toLowerCase()) { console.error("faux simulateur : unite " + unite + " au lieu de " + v[0] + " pour " + nom); return 0; }
		return v[1](FAUX.etat);
	},
	/* calage : evenements usuels, effets d'apres la page "aircraft instrumentation events" */
	SetSimVarValue(nom, unite, valeur) {
		const e = FAUX.etat, k = String(nom).toUpperCase(), std = !!e.calageStd;
		FAUX.evenements.push(k + " " + valeur);
		BANC.calageTouche = true;
		/* un cran par unite de valeur, comme le gabarit INSTRUMENT_Altimeter du kit ; std=0 dans l'adresse : l'evenement ne leve pas le drapeau */
		if (k === "K:KOHLSMAN_INC") { BANC.calage(e.calageMb + valeur, std); }
		else if (k === "K:KOHLSMAN_DEC") { BANC.calage(e.calageMb - valeur, std); }
		else if (k === "K:BAROMETRIC_STD_PRESSURE") { if (PARAM.get("std") === "0") { BANC.calage(1013.25, false); } else { BANC.calage(e.calageMb, true); } }
		else if (k === "K:BAROMETRIC") { BANC.calage(e.altitude > 18000 ? 1013.25 : e.qnh, std); }
		else if (k === "KOHLSMAN SETTING STD:1") { BANC.calage(e.calageMb, !!valeur); }
		else { console.error("faux simulateur : evenement inconnu " + nom); }
		return Promise.resolve();
	}
};

class TemplateElement extends HTMLElement {
	connectedCallback() {
		const g = document.getElementById(this.templateID);
		if (!g) { throw new Error("gabarit absent : " + this.templateID); }
		this.innerHTML = g.innerHTML;
	}
}

/* meme ordre d'appel que dans le jeu : connexion, Init a la premiere image, puis Update */
class BaseInstrument extends TemplateElement {
	constructor() { super(); this.pret = false; }
	connectedCallback() { super.connectedCallback(); this.electricity = this.querySelector("#Electricity"); }
	Init() { if (PARAM.get("regle")) { this.electricalLogic = {}; } }
	Update() {
		const e = FAUX.etat;
		/* socle=off : regle par defaut du jeu inadaptee a l'avion ; regle=off ou on : balise Electric dans panel.xml */
		const courant = PARAM.get("regle") || PARAM.get("socle") || (e.battOk || e.parcOk ? "on" : "off");
		if (this.electricity && this.electricity.getAttribute("state") !== courant) { this.electricity.setAttribute("state", courant); }
	}
	doUpdate() { if (!this.pret) { this.pret = true; this.Init(); } this.Update(); }
	onInteractionEvent() { }
}

function registerInstrument(nom, classe) { customElements.define(nom, classe); FAUX.instrument = nom; }
