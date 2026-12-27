// nombres : fonctions de 1_base.js lues telles quelles, cas limites puis tirages
const fs = require("fs"), s = fs.readFileSync("../ecran2/source/1_base.js", "utf8");
const deb = s.indexOf("/* nombres a l'anglaise"), fin = s.indexOf("/* ---- construction de la page");
const f = new Function("LITRES", "KILO", "METRE", s.slice(deb, fin) + "; return { milliers, dec, chrono, heures, compteur, masse, volume, distance, huile, U };")(3.785412, 0.45359237, 0.3048);
let faux = 0, n = 0; const v = (nom, ici, voulu) => { n++; if (ici !== voulu) { faux++; console.log("FAUX", nom, JSON.stringify(ici), "voulu", JSON.stringify(voulu)); } };
[[0, "0"], [999, "999"], [1000, "1,000"], [12340, "12,340"], [7007, "7,007"], [7070, "7,070"], [1234567, "1,234,567"], [1e6, "1,000,000"], [-1234.4, "-1,234"], [-0.3, "0"], [999.6, "1,000"], [-1000, "-1,000"], [123456, "123,456"], [Infinity, "Infinity"], [NaN, "NaN"]].forEach(c => v("milliers " + c[0], f.milliers(c[0]), c[1]));
[[1284.72, 1, "1,284.7"], [-0.04, 1, "0.0"], [0, 1, "0.0"], [104.6, 1, "104.6"], [-4.25, 1, "-4.3"], [88.4, 0, "88"], [-0.4, 0, "0"], [999.96, 1, "1,000.0"], [12345.678, 2, "12,345.68"], [-1500, 0, "-1,500"], [Infinity, 1, "Infinity"], [NaN, 1, "NaN"]].forEach(c => v("dec " + c[0], f.dec(c[0], c[1]), c[2]));
[[65, "1:05"], [1730, "28:50"], [0, "0:00"]].forEach(c => v("chrono " + c[0], f.chrono(c[0]), c[1]));
[[3.09, "3h05"], [0.5, "0h30"], [12, "12h00"], [-1, "- -"], [Infinity, "99h00"]].forEach(c => v("heures " + c[0], f.heures(c[0]), c[1]));
[[1284.72, "1,284.7 h"], [1284.79, "1,284.7 h"], [0, "0.0 h"], [37.4, "37.4 h"], [999.99, "999.9 h"], [12000, "12,000.0 h"]].forEach(c => v("compteur " + c[0], f.compteur(c[0]), c[1]));
v("masse", f.masse(7650), "7,650 lb"); v("volume", f.volume(292), "292 gal"); v("distance", f.distance(2383), "2,390 ft"); v("huile", f.huile(1.24), "1.2 qt"); f.U.code = 7;
v("masse kg", f.masse(7650), "3,470 kg"); v("volume L", f.volume(292), "1,105 L"); v("distance m", f.distance(2383), "730 m"); v("huile L", f.huile(1.24), "1.2 L");
const ancien = (x, k) => { const t = x.toFixed(k); return Number(t) === 0 ? (0).toFixed(k) : t; }; let ecarts = 0;
for (let i = 0; i < 200000; i++) { const x = (Math.random() - 0.5) * Math.pow(10, 1 + 6 * Math.random()), k = i % 4, d = f.dec(x, k), m = f.milliers(x); if (d.replace(/,/g, "") !== ancien(x, k) || !/^-?\d{1,3}(,\d{3})*(\.\d+)?$/.test(d) || !/^-?\d{1,3}(,\d{3})*$/.test(m) || Number(m.replace(/,/g, "")) !== (Math.abs(Math.round(x)) * (x < 0 ? -1 : 1) || 0)) { ecarts++; if (ecarts < 5) { console.log("ecart", x, k, d, m); } } }
console.log(n + " cas ecrits a la main, " + faux + " faux ; 200000 tirages, " + ecarts + " ecarts");
