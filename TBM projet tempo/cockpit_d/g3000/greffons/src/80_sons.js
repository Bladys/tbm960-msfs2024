/* 80_sons.js : les alertes sonores du G3000 jouees par nos fichiers wav, dans l'ecran central (c'est lui qui porte le service des sons de la base).
   La base demande chaque son par son nom avec PLAY_INSTRUMENT_SOUND, mais sound.xml n'accepte pour des wav que des noms de places imposes
   (documentation du SDK 2024). On ecrit donc le numero du son dans L:1:TBM960_VOIX, que sound.xml attend, puis on annonce la fin du son comme le
   ferait le jeu : les files, les priorites et les repetitions restent celles de la base. Un nom que nous n'avons pas suit son chemin habituel.
   Boite audio sans courant : rien ne sonne, mais les suites avancent. */
G.Sons = class {
	constructor() { this.file = []; this.nom = ""; this.n = 0; this.t = 0; this.inst = null; G.ecrireL("VOIX", 0); }
	branche() {
		if (typeof Coherent === "undefined" || Coherent.tbm960) { return this; }
		const vrai = Coherent.call, moi = this;
		Coherent.call = function (quoi, nom) { if (quoi === "PLAY_INSTRUMENT_SOUND" && G.SONS[nom]) { moi.file.push(nom); return Promise.resolve(); } return vrai.apply(Coherent, arguments); };
		Coherent.tbm960 = true; return this;
	}
	voix(n) { if (n !== this.n) { this.n = n; G.ecrireL("VOIX", n); } }
	fin(nom) {
		if (!this.inst) { this.inst = document.querySelector("wtg3000-mfd") || Array.from(document.querySelectorAll("*")).find(e => typeof e.onSoundEnd === "function") || null; }
		if (this.inst && this.inst.onSoundEnd && typeof Name_Z !== "undefined") { this.inst.onSoundEnd(new Name_Z(nom)); }
	}
	/* chaque wav finit par 0,2 s de silence : le numero repasse a 0 pendant ce temps, sinon deux fois le meme son n'en feraient qu'un */
	maj(dt, muet) {
		if (muet) { this.voix(0); }
		if (this.nom) {
			this.t -= dt; if (this.t <= 0.15) { this.voix(0); }
			if (this.t > 0) { return; }
			const f = this.nom; this.nom = ""; this.fin(f); return;
		}
		if (this.file.length) { this.nom = this.file.shift(); this.t = G.SONS[this.nom][1]; this.voix(muet ? 0 : G.SONS[this.nom][0]); }
	}
};
