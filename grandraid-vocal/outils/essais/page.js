// node page.js ADRESSE DOSSIER : parcourt la page des réglages comme quelqu'un
const {chromium}=require('playwright');const [,,A,D]=process.argv;const fs=require('fs');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1100,height:860}});const er=[];p.on('pageerror',e=>er.push('page '+e.message));p.on('console',m=>m.type()=='error'&&er.push('console '+m.text()));p.on('response',r=>r.status()>=400&&er.push(r.status()+' '+r.url()));
const ok=(c,m)=>{console.log((c?'ok   ':'RATÉ ')+m);if(!c)process.exitCode=1};const C=new URL(A).searchParams.get('c'),api=u=>p.evaluate(([u,C])=>fetch(u,{headers:{'X-Cle':C}}).then(r=>r.json()),[u,C]);
await p.goto(A);await p.waitForTimeout(700);await p.screenshot({path:D+'/1-vide.png'});
ok(!(await p.content()).match(/ouffl/i),'plus aucune trace du souffle');
await p.click('[data-t=vocal]');await p.click('[data-demo="1"]');await p.waitForTimeout(900);const n=(await api('/config')).persos.filter(x=>!x.cle.startsWith('perso:')).length;ok(await p.locator('.qui').count()==n&&n>0,n+' persos de démonstration');
ok(await p.evaluate(()=>[...document.querySelectorAll('.tete img')].every(i=>i.naturalWidth>50)),'vignettes chargées');await p.screenshot({path:D+'/2-vocal.png',fullPage:true});
const q=p.locator('.qui').first();await q.locator('summary').click();await p.waitForTimeout(200);await p.screenshot({path:D+'/3-reglages.png',fullPage:true});
await q.getByRole('button',{name:'Crier'}).click();await p.waitForTimeout(500);ok((await api('/etat')).gens[0].etat=='crie','essai du cri');ok((await q.locator('.mot').textContent())=='Crie','mot « Crie » affiché');await p.screenshot({path:D+'/4-crie.png'});
await p.waitForTimeout(2200);ok((await api('/etat')).gens[0].etat=='silence','le cri s’arrête');
for(const t of['affichage','voix','bot','appli']){await p.click(`[data-t=${t}]`);await p.waitForTimeout(150);ok(await p.locator('#'+t).isVisible(),'onglet '+t);await p.screenshot({path:`${D}/5-${t}.png`,fullPage:true})}
// chaque réglage change vraiment la configuration
for(const t of['affichage','voix','appli']){await p.click(`[data-t=${t}]`);const l=p.locator(`#${t} .r`);for(let i=0;i<await l.count();i++){const r=l.nth(i),nom=(await r.locator('label').evaluate(e=>e.firstChild.textContent)),c=r.locator('input,select').first(),ty=await c.evaluate(e=>e.tagName=='SELECT'?'select':e.type),av=JSON.stringify((await api('/config')).config);
if(ty=='checkbox')await c.click();else if(ty=='select')await c.evaluate(e=>{e.selectedIndex=(e.selectedIndex+1)%e.options.length;e.dispatchEvent(new Event('change'))});else if(ty=='range')await c.evaluate(e=>{e.value=+e.value>=(+e.min+ +e.max)/2?+e.min+ +e.step:+e.max- +e.step;e.dispatchEvent(new Event('input'))});else{await c.focus();await p.keyboard.press(i%2?'Control+Alt+KeyJ':'Control+Alt+KeyK')}
await p.waitForTimeout(160);ok(av!=JSON.stringify((await api('/config')).config),`réglage « ${nom} »`)}}
await p.click('[data-t=bot]');await p.fill('#jeton','nimporte');await p.click('#fjeton button');await p.waitForTimeout(250);ok((await p.locator('#msg').textContent()).includes('jeton'),'mauvais jeton refusé avec un message');er.splice(0,er.length,...er.filter(e=>!/400/.test(e)));
ok((await p.evaluate(()=>fetch('/config').then(r=>r.status)))==403,'sans la clé : refusé');er.splice(0,er.length,...er.filter(e=>!/403/.test(e)));
await p.setViewportSize({width:620,height:800});for(const t of['vocal','affichage','bot']){await p.click(`[data-t=${t}]`);ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'pas de débordement en petite fenêtre : '+t)}
ok(!er.length,'aucune erreur '+er.join(' | '));await b.close()})().catch(e=>{console.error(e);process.exit(1)});
