const { monter } = require("../ecran2/essai/faux_page.js"), f = process.argv[2];
(async () => {
	for (let p = 1; p <= 9; p++) { const t0 = Date.now(), E = await monter({ page: p, fichier: f }); await E.avancer(3000); console.log(p, E.textes().length, Date.now() - t0, "ms", E.FAUX.erreurs, E.textes().slice(0, 14).join(" | ").slice(0, 260)); }
	const E = await monter({ fichier: f }); await E.importer(); console.log(E.message(), "/", E.textes().join(" | ").slice(0, 900)); console.log(E.FAUX.erreurs, E.ecrits());
})().catch(e => console.log(e));
