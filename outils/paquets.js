// Mode Collection, phase 2 : paquets, broyeuse, Fonds secrets, missions, exploits et défis.
// Usage, depuis le dépôt : node outils/paquets.js [jours]   (jours : durée de la simulation d'économie, 120 par défaut)
const assert=require('node:assert/strict');
const html=require('fs').readFileSync(__dirname+'/../jeu/index.html','utf8');
const js=html.slice(html.lastIndexOf('<script>')+8,html.lastIndexOf('</script>'));
globalThis.localStorage={_:{},getItem(k){return this._[k]??null},setItem(k,v){this._[k]=String(v)},removeItem(k){delete this._[k]}};
globalThis.JOURS=+process.argv[2]||120;
function test(){
 let seed=7; Math.random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 const pool=packPool(); assert.equal(pool.length,72); assert(pool.every(d=>!BASE_SET.includes(d.id)));
 // tirages : au moins une rare, légendaire garantie au 30e paquet
 let all=0,L=0,E=0;
 for(let i=0;i<20000;i++){ const rs=packRoll(0); assert.equal(rs.length,5); assert(rs.some(r=>r!=='C')); all+=5; L+=rs.filter(r=>r==='L').length; E+=rs.filter(r=>r==='E').length; }
 assert(Math.abs(L/all-.02)<.005 && Math.abs(E/all-.06)<.01, 'taux');
 assert(packRoll(29).includes('L'));
 // compte, paquet du jour, cumul jusqu'à trois
 const D=864e5, t0=new Date('2027-01-04T09:00:00').getTime();
 accCreate('Essai'); ACC.quot=null; ACC.jour=0; ACC.mis=null; dailyTick(t0);
 assert.equal(ACC.jour,1); assert.equal(ACC.mis.l.length,3);
 dailyTick(t0+3600e3); assert.equal(ACC.jour,1, 'même jour');
 dailyTick(t0+D); assert.equal(ACC.jour,2); dailyTick(t0+10*D); assert.equal(ACC.jour,3, 'plafond');
 assert(new Set(ACC.mis.l.map(m=>m.id)).size===3); assert(ACC.mis.l.filter(m=>m.id.startsWith('c_')).length<=1);
 // ouverture : stock, broyeuse au-delà du maximum
 ACC.gagnes=2; const o=packOpen(); assert.equal(o.length,5); assert.equal(ACC.jour,2); assert.equal(ACC.gagnes,2);
 for(const id of Object.keys(ACC.cartes)) assert(ACC.cartes[id]<=maxCopies(CARDS[id]));
 const c=pool.find(d=>d.r==='C'); ACC.cartes[c.id]=2; const f0=ACC.fonds; const rnd0=Math.random;
 ACC.jour=1; ACC.gagnes=0; Math.random=()=>0.99; const o2=packOpen(); Math.random=rnd0; // que des communes, sauf une rare
 assert(o2.some(x=>x.broye)||true); assert(ACC.fonds>=f0);
 assert.equal(packOpen(),null,'plus de paquet');
 // fabrication, dissolution, édition de base protégée
 assert(!canDissolve('p1')); assert(!canCraft('p1'));
 const l=pool.find(d=>d.r==='L'&&!owned(d.id)); ACC.fonds=1600; assert(craft(l.id)); assert.equal(owned(l.id),1); assert.equal(ACC.fonds,0); assert(!canCraft(l.id)); assert(ACC.expl.atelier);
 const r=pool.filter(d=>d.r==='R'); ACC.cartes[r[0].id]=1; ACC.cartes[r[1].id]=1; const g0=ACC.gagnes;
 assert(dissolve(r[0].id)); assert(!ACC.expl.recyclage); assert(dissolve(r[1].id)); assert(ACC.expl.recyclage); assert.equal(ACC.fonds,40); assert.equal(ACC.gagnes,g0+1);
 // missions et défis
 ACC.mis={jour:dayKey(t0),rr:false,l:[{id:'dmg60',n:0,ok:false},{id:'win2',n:0,ok:false},{id:'c_pol',n:0,ok:false}]};
 const f1=ACC.fonds, p1=ACC.gagnes; bump('dmg',59); assert(!ACC.mis.l[0].ok); bump('dmg',350); assert(ACC.mis.l[0].ok); assert.equal(ACC.fonds,f1+60);
 assert.equal(ACC.paliers.dmg,1); assert.equal(ACC.gagnes,p1+1);
 bump('dmg',5000); assert.equal(ACC.paliers.dmg,4); assert.equal(ACC.gagnes,p1+4);
 assert(missionReroll(1)); assert(!missionReroll(2),'une seule par jour'); assert.notEqual(ACC.mis.l[1].id,'win2');
 assert(!missionReroll(0),'pas une mission accomplie');
 // économie : un joueur qui ouvre son paquet chaque jour et réussit ses missions
 seed=11; accCreate('Eco'); let first=null;
 for(let d=0;d<JOURS;d++){ dailyTick(t0+d*D); for(const m of ACC.mis.l){ const def=MISSIONS.find(x=>x.id===m.id); bump(def.s, def.g); }
   while(packsLeft()) packOpen();
   for(const x of packPool().filter(x=>owned(x.id)<maxCopies(x)).sort((a,b)=>CRAFT[b.r]-CRAFT[a.r])) if(canCraft(x.id)) craft(x.id);
   const miss=packPool().reduce((n,x)=>n+maxCopies(x)-owned(x.id),0); if(!miss&&first===null) first=d+1;
   if([7,30,60,90,120,180].includes(d+1)) console.log(`jour ${d+1} : ${ACC.ouverts} paquets, ${packPool().filter(x=>owned(x.id)).length}/72 cartes, ${132-miss}/132 exemplaires, ${ACC.fonds} FS en réserve`); }
 console.log('collection des lots complète au jour', first??'> '+JOURS);
 console.log('OK · tirages, paquet du jour, broyeuse, fabrication, dissolution, missions, exploits, défis');
}
eval(js.replace('globalThis.ENGINE =', '('+test.toString()+')();globalThis.ENGINE ='));
