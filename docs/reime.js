// Reim-Finder: sucht nach Klang. Wörter und Lautschrift stehen in reime.txt (gebaut mit tools/reime_bauen.py).
const Reime=(()=>{
  const V=/[aAEeIiOoUuYyQq123@6]/, LANG=/[Aeiouyq123]/, KL={}, VK={A:'a','6':'@'};
  for(const [k,z] of Object.entries({P:'pbtdkg',F:'fvszSZCx',N:'mnN',L:'l',R:'r',J:'jh'}))for(const c of z)KL[c]=k;
  let W=null, idx=null, laden=null;
  // Lautschrift zerlegen: Vokale, Reimteil ab dem letzten tragenden Vokal, Anlaut davor
  function teile(l){
    const v=[]; let ton=false, p='';
    for(const c of l){if(c==="'"){ton=true;continue}if(V.test(c))v.push([p.length,c,ton]);ton=false;p+=c}
    if(!v.length)return null;
    let i=v.length-1;
    while(i>0&&!v[i][2]&&!(LANG.test(v[i][1])&&v[i][0]<p.length-1))i--;
    if(!v[i][2]&&!LANG.test(v[i][1]))i=Math.max(0,v.findLastIndex(x=>x[1]!=='@'&&x[1]!=='6'));
    const a=v[i][0], vor=i?v[i-1][0]+1:0, rest=p.slice(a), an=p.slice(vor,a);
    return {v:v.map(x=>VK[x[1]]||x[1]).join(''),n:v.length,rest,an,k:v.length-i,
      grob:[...rest].map(c=>V.test(c)?VK[c]||c:KL[c]).join('').replace(/(.)\1+/g,'$1')};
  }
  const lade=()=>laden??=(async()=>{
    const r=await fetch('reime.txt'); if(!r.ok)throw new Error(r.status);
    const t=await r.text(), w=[], m=new Map(); let s='d';
    for(const z of t.split('\n')){
      if(z[0]==='#'){s=z[1];continue} if(!z)continue;
      const [x,l,f]=z.split('\t'), e={w:x,l,f:f.charCodeAt(0)-97,s,t:null}; w.push(e);
      const k=x.toLowerCase(); m.has(k)?m.get(k).push(e):m.set(k,[e]);
    }
    W=w; idx=m;
  })().catch(e=>{laden=null;throw e});
  const T=e=>e.t||(e.t=teile(e.l));
  // Aussprachen eines Wortes; unbekannte Wörter über die längste bekannte Endung
  function sprich(q){
    q=q.toLowerCase().replace(/^[^\p{L}]+|[^\p{L}]+$/gu,'').replace(/[’'`]/g,''); if(!q)return [];
    if(!idx.has(q))q=q.replace(/([^aeiou])\1+$/,(m,c)=>idx.has(q.replace(/(.)\1+$/,'$1'))||m.length>2||'kgbdjvwxzh'.includes(c)?c:m);
    const e=idx.get(q);
    if(e){const o=new Map();for(const x of e){const k=T(x).rest+T(x).an,y=o.get(k);if(!y||x.s!=='e'&&y.s==='e')o.set(k,x)}
      return [...o.values()].sort((a,b)=>(b.f-(b.s==='e'?5:0))-(a.f-(a.s==='e'?5:0))).map(x=>({w:x.w,l:x.l,s:x.s}))}
    for(let i=1;i<=q.length-3;i++){const x=idx.get(q.slice(i))?.find(x=>x.s!=='e'&&x.f>4);if(x)return [{w:q,l:x.l,s:x.s,rat:x.w}]}
    let best=null,bn=2;
    for(const x of W){const y=x.w.toLowerCase();let n=0;while(n<q.length&&n<y.length&&q[q.length-1-n]===y[y.length-1-n])n++;if(n>bn&&x.s!=='e'){bn=n;best=x}}
    return best?[{w:q,l:best.l,s:best.s,rat:best.w}]:[];
  }
  // alle: Wörter vor dem Reimwort zählen beim mehrsilbigen Reim mit
  function suche(aus,vorher=[],lang='',silben=0){
    const l=vorher.map(q=>sprich(q)[0]?.l||'').join('')+aus.l, q=teile(l), rein=[],mehr=[],un=[], eigen=aus.w.toLowerCase();
    for(const e of W){
      const f=e.f-(e.s==='e'?5:0);               // Deutsch zuerst
      if(lang&&(lang==='d'?e.s==='e':e.s==='d'))continue;
      const t=T(e); if(!t||e.w.toLowerCase()===eigen)continue;
      if(silben&&(silben===4?t.n<4:t.n!==silben))continue;
      if(t.v.at(-1)!==q.v.at(-1))continue;
      const gleich=t.rest===q.rest, nah=t.grob===q.grob; if(!nah&&!gleich||gleich&&t.an===q.an)continue;
      if(gleich)rein.push([e,f]); else un.push([e,f+(t.rest.length===q.rest.length?2:0)]);
      let m=0;while(m<q.n&&m<t.n&&q.v[q.n-1-m]===t.v[t.n-1-m])m++;
      if(m>=2&&m>Math.min(q.k,t.k))mehr.push([e,m*9+(gleich?7:0)+f]);
    }
    const ordne=a=>{                            // Zusammensetzungen hinter das Grundwort
      const da=new Set(a.map(x=>x[0].w.toLowerCase()));
      for(const x of a){const w=x[0].w.toLowerCase();for(let i=2;i<=w.length-4;i++)if(da.has(w.slice(i))){x[1]-=8;break}}
      const seen=new Set(); return a.sort((x,y)=>y[1]-x[1]).map(x=>x[0]).filter(e=>{const k=e.w.toLowerCase();return !seen.has(k)&&seen.add(k)});
    };
    return {rein:ordne(rein),mehr:ordne(mehr),un:ordne(un)};
  }
  return {lade,sprich,suche};
})();
