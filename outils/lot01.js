const assert=require('node:assert/strict');
const html=require('fs').readFileSync(__dirname+'/../jeu/index.html','utf8');
const js=html.slice(html.lastIndexOf('<script>')+8,html.lastIndexOf('</script>'));
function test(){
 const keys=['pol','ing','art','med','aff','jur'];
 for(const [i,k] of keys.entries())for(const l of keys.slice(i))assert.equal(buildDeck(k===l?[k]:[k,l]).length,40);
 let p,q;
 function reset(){p=mkP(0,'A',['pol'],false);q=mkP(1,'B',['art'],false);G={p:[p,q],log:[],cur:0,turn:1};p.mana=15;}
 function put(id,t){const c=card(id);p.hand.push(c);play(p,c,t)}
 reset();let m=summon(p,'p1');put('p9');assert.equal(atk(m),2);
 reset();m=summon(p,'p1');summon(q,'a1');summon(q,'a2');put('p9');assert.equal(atk(m),1);
 reset();p.deck=['p1','p2','p7'].map(card);put('f9');assert.equal(p.hand[0].id,'p2');assert.equal(cost(p,p.hand[0]),1);assert.equal(p.deck.pop().id,'p7');
 reset();m=summon(q,'a1');put('j9',m);assert.equal(m.frozen,1);assert(p.board[0].kw.has('shield'));
 for(const buzzOn of [false,true]){reset();p.scandal=buzzOn;put('m9');assert.equal(p.hand.length,buzzOn?2:1);assert(p.hand.every(c=>c.id==='n0'))}
 reset();m=summon(p,'p1');put('i9',m);assert.equal(m.hp,4);put('i1');assert.equal(p.board[1].atk,3);assert.equal(p.board[1].hp,4);
 reset();put('a9');p.board[0].hp=0;deaths();assert.equal(p.board[0].id,'t_muse');
 console.log('OK · Six cartes et 21 compositions de deck');
}
eval(js.replace('globalThis.ENGINE =', '('+test.toString()+')();globalThis.ENGINE ='));
