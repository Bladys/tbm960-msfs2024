const ID=+(process.argv[2]||30);
const fs=require('fs'),path=require('path');
const S=path.join(__dirname,'..','ecran_k6','source');
const src=fs.readFileSync(path.join(__dirname,'3e_corrige.js'),'utf8');
const calc=fs.readFileSync(path.join(S,'2_calculs.js'),'utf8');
const pieces=calc.match(/const PIECES = \[[\s\S]*?\n\t\];/)[0];
const u1=calc.match(/const usureDe =.*\n/)[0], u2=calc.match(/const couleurUsure =.*\n/)[0];
const env=`const PRE="L:1:TBM960_",LECTURES={},USURE_PREVOIR=60,USURE_FAIRE=85,borner=(x,a,b)=>Math.min(b,Math.max(a,x)),connu=x=>typeof x==="number"&&isFinite(x),interpoler=()=>0,huile=q=>q.toFixed(1)+" qt",dec=(x,n)=>x.toFixed(n),PageMoteur={};`;
const M=new Function(env+pieces+u1+u2+src+';return {etatMoteur,chargeBatterie,PageMoteurVif,tensionBatterie,calagePales,motCalage};')();
console.log('--- etat moteur');
const base={uHuile:0,uDemar:0,uBougies:0,uFiltre:0,uCompr:0,uChaud:0};
for(const [n,v] of [['neuf',{}],['une piece 100',{uChaud:100}],['une piece 60',{uCompr:60}],['une piece 84.9',{uChaud:84.9}],['une piece 86',{uChaud:86}],['tout 59',{uDemar:59,uBougies:59,uFiltre:59,uCompr:59,uChaud:59,uHuile:1.515}],['huile 3 qt',{uHuile:3}],['tout 100',{uHuile:9,uDemar:100,uBougies:100,uFiltre:100,uCompr:100,uChaud:100}]]){const E=M.etatMoteur(Object.assign({},base,v));console.log(n,'->',Math.round(E.valeur)+'%',E.couleur,'pire',E.usure.toFixed(1));}
console.log('--- charge [cap, level, volts]');
for(const [n,c,l,v] of [['pleine',1,100,24],['moitie',0.5,50,24],['A PLAT, ne fournit plus (v2+: volts 0)',0,0,0],['simvars non servies (rendent 0), tension lue',0,0,24.5],['cap seule non servie',0,64,24],['cap rendue en % : 1 %',1,0,24]]) console.log(n,'->',M.chargeBatterie({batCharge:c,batNiveau:l,batVolts:v}));
console.log('--- etat batterie : charge au groupe puis debit '+ID+' A');
const P=M.PageMoteurVif.prototype;
const champ=()=>({t:'',c:'',mettre(t,c){this.t=t;this.c=c;},maj(){}});
const o={T:{horloge:0},releves:Array(9).fill(NaN),rang:0,releveT:-1e9,gen:false,charge:champ(),pile:champ(),volts:champ(),amps:champ(),batEtat:champ(),sante:champ(),tendance:P.tendance};
let q=0.6;
for(let s=0;s<=26;s++){
  const gpu=s<15; q+= (gpu?10:-ID)/3600/42;
  o.T.horloge=s*1000;
  P.majBatterie.call(o,{batCharge:q,batNiveau:q*100,batVolts:gpu?0:24,batInter:1,barreVolts:gpu?28:24,batAmps:gpu?0:ID,parc:gpu?1:0,usure:1,uBatt:0});
  if(s>=9) console.log('t='+s+'s',gpu?'GPU branche':'GPU RETIRE, debit '+ID+' A','| affiche :',o.batEtat.t,o.amps.t);
}
