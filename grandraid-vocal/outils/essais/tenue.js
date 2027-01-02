// node tenue.js ADRESSE DOSSIER : la fenêtre « Personnaliser »
const {chromium}=require('playwright');const [,,A,D]=process.argv;
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1100,height:860}});const er=[];p.on('pageerror',e=>er.push('page '+e.message));p.on('console',m=>m.type()=='error'&&er.push('console '+m.text()));p.on('response',r=>r.status()>=400&&er.push(r.status()+' '+r.url().slice(0,200)));
const ok=(c,m)=>{console.log((c?'ok   ':'RATÉ ')+m);if(!c)process.exitCode=1};const C=new URL(A).searchParams.get('c'),cfg=async()=>(await p.evaluate(C=>fetch('/config',{headers:{'X-Cle':C}}).then(r=>r.json()),C)).config;
await p.goto(A);await p.waitForTimeout(600);await p.click('[data-t=vocal]');await p.click('[data-demo="1"]');await p.waitForTimeout(800);
const q=p.locator('.qui').first();await q.getByRole('button',{name:'Personnaliser'}).click();
const images=async m=>{for(let i=0;i<60;i++){await p.waitForTimeout(100);if(await p.evaluate(()=>[...document.querySelectorAll('#corps img')].slice(0,12).concat($('#papercu')).every(i=>i.complete&&i.naturalWidth>40)))break}ok(await p.evaluate(()=>[...document.querySelectorAll('#corps img')].slice(0,12).concat($('#papercu')).every(i=>i.naturalWidth>40)),'aperçus chargés : '+m)};
const id=(await p.evaluate(()=>qui)),T=async()=>(await cfg()).gens[id].tenue,att=()=>p.waitForTimeout(220);
await images('cadres');ok(await p.locator('#corps .tuile').count()==20,'19 cadres + aucun');await p.screenshot({path:D+'/t1-cadres.png'});
await p.locator('#corps .tuile',{hasText:/^Cerisier|Cerisier/}).first().click();await att();ok((await T()).cadre=='cerisier','cadre choisi');await images('réglages du cadre');
await p.locator('#corps input[type=color]').first().evaluate(e=>{e.value='#ff3355';e.dispatchEvent(new Event('input'))});await att();ok((await T()).cadre_couleur=='#ff3355','couleur du cadre');
await p.locator('#corps input[type=checkbox]').click();await att();ok((await T()).fond=='aucun','fond transparent');await images('fond transparent');await p.screenshot({path:D+'/t2-cadre.png'});
await p.locator('#corps input[type=checkbox]').click();await att();
await p.getByRole('tab',{name:'Skin'}).click();await images('matières');await p.screenshot({path:D+'/t3-skin.png'});await p.locator('#corps .tuile').nth(1).click();await att();ok((await T()).skin.matiere!='','matière');
await p.locator('#corps .tuile').first().click();await att();await p.locator('#corps input[type=color]').first().evaluate(e=>{e.value='#22aa55';e.dispatchEvent(new Event('input'))});await att();ok(Object.values((await T()).skin.zones).includes('#22aa55'),'couleur d’une partie');await images('zone');await p.locator('#corps').evaluate(e=>e.scrollTop=e.scrollHeight);await p.screenshot({path:D+'/t4-zones.png'});
await p.getByRole('tab',{name:'Flammes et effets'}).click();await images('effets');await p.screenshot({path:D+'/t5-effets.png'});await p.locator('#corps .tuile',{hasText:'Flammes'}).click();await att();ok((await T()).effet=='flammes','flammes');
await p.locator('#corps select').selectOption('parle');await att();ok((await T()).quand=='parle','quand il parle');
await p.getByRole('tab',{name:'Objets et couronne'}).click();await images('objets');await p.screenshot({path:D+'/t6-objets.png'});await p.locator('#corps .tuile',{hasText:'Couronne'}).first().click();await att();ok((await T()).coiffe=='couronne','couronne');
await p.click('#ptous');await att();{const g=(await cfg()).gens,n=await p.evaluate(()=>etat.gens.map(p=>p.id));ok(n.every(i=>g[i].tenue.cadre=='cerisier'),'pour tous');ok(n.slice(1).every(i=>!Object.values(g[i].tenue.skin.zones).includes('#22aa55')),'les skins des autres restent')}
await p.click('#prien');await att();{const t=await T();ok(!t.cadre&&!t.effet&&!t.coiffe&&Object.values(t.skin.zones).every(v=>!v),'tout enlever')}
for(let i=0;i<3;i++){await p.click('#phasard');await att()}await images('au hasard');await p.screenshot({path:D+'/t7-hasard.png'});
await p.click('#pferme');ok(!await p.locator('#perso').evaluate(e=>e.open),'fenêtre fermée');
await p.setViewportSize({width:620,height:800});await q.getByRole('button',{name:'Personnaliser'}).click();await p.waitForTimeout(600);ok(await p.evaluate(()=>$('#choix').scrollWidth<=$('#choix').clientWidth+1),'petite fenêtre');await p.screenshot({path:D+'/t8-petit.png'});
ok(!er.length,'aucune erreur '+er.slice(0,4).join(' | '));await b.close()})().catch(e=>{console.error(e);process.exit(1)});
