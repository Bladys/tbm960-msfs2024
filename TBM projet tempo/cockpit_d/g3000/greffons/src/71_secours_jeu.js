/* 71_secours_jeu.js : pages a part, hors du G3000. ?page=md302 (1 280 x 480) ou ?page=horametre (512 x 125) */
class Tbm960Secours extends BaseInstrument {
	constructor() { super(); this.p = null; this.t0 = undefined; this.lum = 1; this.av = 0; this.depuis = 0; this.menu = 0; this.cal0 = 0; this.pas = 0; }
	get templateID() { return "TBM960_SECOURS"; }
	get isInteractive() { return false; }
	connectedCallback() {
		super.connectedCallback(); G.style(G.ADRESSE.replace(/Secours\/$/i, "")); /* memes caracteres que les pages du G3000 ; le jeu met cette adresse en minuscules */ const u = String(this.getAttribute("url") || this.getAttribute("Url") || window.location.search || ""), r = this.querySelector("#Secours");
		this.heures = /page=horametre/i.test(u); this.p = this.heures ? new G.Horametre(r) : new G.Md302(r);
	}
	Update() { super.Update(); try { this.un(); } catch (e) { const m = String(e); if (!G.defauts[m]) { G.defauts[m] = 1; console.error("TBM960_Secours : " + m + "\n" + (e.stack || "")); } } }
	un() {
		/* battement lu par la page Display Status des ecrans tactiles */
		if (!this.heures) { const k = Math.floor(performance.now() / 2000); if (k !== this.vie) { this.vie = k; G.ecrireL("SEC_VIE", k % 10000 + 1); G.ecrireL("SEC_VERSION", parseInt(String(G.VERSION).slice(-4), 16) || 0); G.ecrireL("SEC_DEFAUTS", Object.keys(G.defauts).length); } }
		if (!this.p) { return; } const t = performance.now(), dt = this.t0 === undefined ? 0 : G.borner((t - this.t0) / 1000, 0, 0.5); this.t0 = t;
		if (this.heures) { this.p.maj(G.L("HORAMETRE"), G.L("HORAMETRE_ECRAN") > 0.5); return; }
		const sec = G.lire("CIRCUIT ON:" + G.num("circuit", "Circuit_STBY_INSTR"), "bool") > 0.5, on = sec || G.L("MD302") > 0.5; /* sur le courant de bord, il est toujours allume (p151) */ this.depuis = on ? this.depuis + dt : 0; if (!on) { this.p.maj({ marche: 0, lum: 0 }); return; }
		/* accueil 5 s puis essai 3 s, comme le vrai a la mise en route ; en vol, il est deja en service quand le vol commence */
		const s = this.depuis > 8 || (this.depuis < 1 && G.lire("SIM ON GROUND", "bool") < 0.5) ? 3 : this.depuis > 5 ? 2 : 1; if (s === 3 && this.depuis < 8) { this.depuis = 9; }
		let cal = G.L("MD302_CALAGE"); if (cal < 700) { cal = 1013.25; G.ecrireL("MD302_CALAGE", cal); }
		/* un cran de molette vaut 1 hPa ou 0,01 pouce, selon l'unite montree */
		const hpa = G.L("MD302_HPA") > 0.5, pas = hpa ? 1 : 0.338639; if (pas !== this.pas) { this.pas = pas; G.ecrireL("MD302_PAS", pas); }
		/* menu ouvert : la molette regle la luminosite, le calage ne bouge pas ; fermeture apres 10 s sans y toucher */
		const m = G.L("MD302_MENU") > 0.5; if (m && !this.menu) { this.cal0 = cal; this.av = 0; } this.menu = m; if (m) { this.av += dt; if (cal !== this.cal0) { this.lum = G.borner(this.lum + (cal > this.cal0 ? 0.05 : -0.05), 0.1, 1); this.av = 0; G.ecrireL("MD302_CALAGE", this.cal0); cal = this.cal0; } if (this.av > 10) { G.ecrireL("MD302_MENU", 0); } }
		let ias = G.lire("AIRSPEED INDICATED", "knots"), alt = G.lire("PRESSURE ALTITUDE", "feet"); if (G.L("STATIQUE_SECOURS") > 0.5) { const q = G.statiqueSecours(ias, alt, G.lire("TRAILING EDGE FLAPS LEFT ANGLE", "degrees")); ias = q.ias; alt = q.altP; }
		this.p.maj({ marche: s, roulis: G.lire("PLANE BANK DEGREES", "degrees"), tangage: G.lire("PLANE PITCH DEGREES", "degrees"), cap: G.lire("PLANE HEADING DEGREES MAGNETIC", "degrees"), bille: G.lire("TURN COORDINATOR BALL", "position 128") / 127, ias: ias, alt: G.altCalee(alt, cal), vz: G.lire("VERTICAL SPEED", "feet per minute"), calage: cal, pouces: !hpa, pile: sec ? null : 60 - G.L("MD302_PILE") / 60, lum: this.lum, reglage: m });
	}
}
registerInstrument("tbm960-secours", Tbm960Secours);
