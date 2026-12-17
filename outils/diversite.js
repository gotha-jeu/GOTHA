const fs=require('fs'), assert=require('node:assert/strict');
const html=fs.readFileSync(__dirname+'/../jeu/index.html','utf8');
const src=html.slice(html.lastIndexOf('<script>')+8,html.lastIndexOf('</script>'));
globalThis.BOTH_AI=true;
async function run(mode){
 let seed=381704;
 Math.random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 let js=src.replace(/const sleep = ms => .*/,'const sleep=async()=>{};').replace('function play(p, c, t){',"function play(p, c, t){if(!c.d.tok)(p.used??=new Set()).add(c.id);").replace('p.hand.push(c); last = c;', '(p.seen??=new Set()).add(c.id);p.hand.push(c); last = c;').replace('p.hand.push(p.deck.splice(i, 1)[0])','(p.seen??=new Set()).add(p.deck[i].id);p.hand.push(p.deck.splice(i, 1)[0])').replace('log(`${c.d.n} part à la broyeuse','p.burn=(p.burn||0)+1;log(`${c.d.n} part à la broyeuse');
 js=js.replace('c.mod--;p.hand.push(c);','c.mod--; (p.seen??=new Set()).add(c.id);p.hand.push(c);');
 if(mode==='lot02')js=js.slice(0,js.indexOf('M("p12"'))+js.slice(js.indexOf('/* ---------- ILLUSTRATIONS'));
 if(mode==='lot02')js=js.slice(0,js.indexOf('function buildDeck'))+fs.readFileSync(__dirname+'/ancien-deck.txt','utf8')+js.slice(js.indexOf('function mkP'));
 if(mode==='lot02'||mode==='simple')js=js.replace(/if \(Math.ceil\(G.turn\/2\)%3===0 .*draw\(p\);/,'');
 if(mode==='double')js=js.replace('Math.ceil(G.turn/2)%3','Math.ceil(G.turn/2)%2');
 eval(js);
 const E=globalThis.ENGINE,K=Object.keys(E.CASTES).filter(k=>k!=='neu'),D=K.flatMap((k,i)=>[[k],...K.filter(l=>l!==k).map(l=>[k,l])]);
 let n=0,turn=0,seen=0,played=0,burn=0,mono=0,hyb=0,by={},all=new Set();
 for(let r=0;r<2;r++)for(const a of D)for(const b of D){
  const g=await new Promise(res=>{globalThis.ONEND=res;E.newGame(a,b)});
  n++;turn+=g.turn;
  for(const p of g.p){played+=p.used?.size||0;seen+=p.seen?.size||0;burn+=p.burn||0;
    for(const id of p.used||[])all.add(id);
    if(p===g.winner){if(p.castes.length===1)mono++;else hyb++;by[p.castes[0]]=(by[p.castes[0]]||0)+1;}
  }
 }
 const avg=x=>+(x/(2*n)).toFixed(3);
 console.log(JSON.stringify({mode,n,turns:avg(turn),distinctDraws:avg(seen),distinctPlayed:avg(played),burn:avg(burn),coverage:all.size,monoWins:mono,hybridWins:hyb,winsByPrimary:by}));
}
(async()=>{for(const m of ['lot02','simple','bonus','double'])await run(m)})();
