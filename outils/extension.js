const assert=require('node:assert/strict');
const html=require('fs').readFileSync(__dirname+'/../jeu/index.html','utf8');
const js=html.slice(html.lastIndexOf('<script>')+8,html.lastIndexOf('</script>'));
const cards=require('./lots-03-06.json'), all=require('../donnees/cartes.json');
function test(){
 const keys=Object.keys(CASTES).filter(k=>k!=='neu');
 assert.equal(Object.keys(CARDS).length,155);assert.equal(all.filter(c=>!c.jeton).length,150);
 for(const d of all){
  assert.equal(CARDS[d.id].n,d.nom);
  assert(require('fs').existsSync(__dirname+'/../jeu/'+d.illustration),d.id);
 }
 const union=new Set();
 for(const a of keys)for(const b of keys)for(let i=0;i<100;i++){
  const mono=a===b,ks=mono?[a]:[a,b],d=buildDeck(ks);
  assert.equal(d.length,40);assert.equal(new Set(d).size,mono?30:40);
  if(!mono)assert(d.includes('b1')&&d.includes('b2')&&d.some(id=>Array.isArray(CARDS[id].c)));
  for(const id of d){
   const c=CARDS[id];assert(!c.tok);union.add(id);
   assert(c.c==='neu'||castesOf(c).every(k=>ks.includes(k)));
   assert(d.filter(x=>x===id).length<=(c.r==='L'?1:2));
  }
 }
 assert.equal(union.size,150);
 let p,q;
 function reset(ks=['pol']){
  p=mkP(0,'A',ks,false);q=mkP(1,'B',['art'],false);G={p:[p,q],log:[],cur:0,turn:1};p.mana=15;
 }
 function put(id,t){const c=card(id);p.hand.push(c);assert(canPlay(p,c),id);play(p,c,t)}
 for(const d of cards){
  for(const count of [0,2,6]){
   reset(d.caste==='neu'?['med','jur']:[d.caste].flat());
   for(let i=0;i<count;i++){summon(p,i?'i12':'t_cons');summon(q,'j12')}
   const c=CARDS[d.id],t=targets(p,c.tg,c.flt)[0];
   if(c.t==='s'&&c.tg&&!t)continue;
   put(d.id,t);
   endTurnCore();endTurnCore();
   for(const m of p.board)if(m.id===d.id)kill(m);
   deaths();
   for(const h of [p,q])assert(h.hand.length<=10&&h.board.length<=7&&Number.isFinite(h.hp));
  }
 }
 for(const i of [4,5,10,11]){
  reset();G.turn=i;startTurn(p);assert.equal(p.hand.length,2);
 }
 reset();G.turn=4;p.hand=Array.from({length:9},()=>card('n1'));startTurn(p);assert.equal(p.deck.length,39);
 reset();G.turn=4;p.deck=[card('p1')];startTurn(p);assert.equal(p.fat,0);
 reset();put('pL3');assert.equal(p.board.filter(canAtk).length,2);
 reset();put('i12');put('i13');assert.equal(p.board[0].atk,3);
 reset();put('x24');assert(buzz(p));assert.equal(p.board[0].hp,3);
 reset();put('fL4');assert.deepEqual(p.hand.map(c=>c.mod),[-2,-2]);
 reset();put('aL4');assert.deepEqual(p.board.map(c=>c.id),['aL4','t_muse','t_inst']);
 reset(['aff','jur']);put('n13');assert.equal(p.hand.length,2);
 reset();summon(q,'n8');summon(p,'t_cons');put('n19');assert.equal(p.board.length,0);assert.equal(q.board[0].atk,2);
 console.log('OK · 3 600 decks, 150 cartes accessibles, 54 nouvelles cartes, pioche et effets');
}
eval(js.replace('globalThis.ENGINE =', '('+test.toString()+')();globalThis.ENGINE ='));
