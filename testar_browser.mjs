import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import fs from 'node:fs';
const base=pathToFileURL(path.resolve('index.html')).href;
const audit=JSON.parse(fs.readFileSync('data/validacao.json','utf8'));
const dup=JSON.parse(fs.readFileSync('data/duplicidades.json','utf8'));
const routes=['panorama','rede','comparar','acervo','projetos','academico','disciplinas','nit','inpi','impacto','validacao','duplicidades','fontes','recomendacoes','versoes','planejamento','revisao','final','sobre','como-usar'];
const b=await chromium.launch({headless:true,args:['--no-sandbox']});
try {
 for(const width of [360,1440]){
  const p=await b.newPage({viewport:{width,height:900}});const errors=[];p.on('pageerror',err=>errors.push(err.message));
  for(const route of routes){
   await p.goto(base+'#'+route);await p.locator('#view h1').waitFor();
   const state=await p.evaluate(()=>({heading:document.querySelector('#view h1')?.textContent,scroll:document.documentElement.scrollWidth,width:innerWidth}));
   assert.ok(state.heading,route+' sem título');assert.ok(state.scroll<=state.width+2,route+' excede largura '+width+' ('+state.scroll+')');
  }
  await p.goto(base+'#validacao');
  await p.getByRole('link',{name:/Projetos com vínculo retornado/}).click();
  const pr=audit.projetos.find(r=>r.intelectual.length+r.conclusoes.length);
  if(pr){
   await p.goto(base+'#projetos?id='+pr.id);
   await p.waitForFunction(()=>document.querySelector('#view h1')?.textContent==='Projetos de pesquisa'&&document.querySelector('.result')?.textContent==='1 registros');assert.equal(await p.locator('.result').textContent(),'1 registros');
   const target=pr.intelectual.length?'INTEL':'TRABALHO+DE+CONCLUS%C3%83O';
   await p.locator('a[href="#acervo?tipo='+target+'&projeto='+pr.id+'"]').click();
   await p.waitForFunction(()=>document.querySelector('#view h1')?.textContent==='Acervo científico e tecnológico');
   const count=pr.intelectual.length||pr.conclusoes.length;assert.equal(await p.locator('.result').textContent(),new Intl.NumberFormat('pt-BR').format(count)+' registros');
  }
  await p.goto(base+'#duplicidades?prioridade=alta');
  await p.waitForFunction(()=>document.querySelector('#view h1')?.textContent==='Curadoria de duplicidades');
  assert.equal(await p.locator('.result').textContent(),new Intl.NumberFormat('pt-BR').format(dup.resumo.prioridades.alta||0)+' registros');
  assert.ok(await p.locator('a[href^="#acervo?q="]').count());
  await p.goto(base+'#panorama');if(width===360){await p.locator('#menu').click();assert.equal(await p.locator('#menu').getAttribute('aria-expanded'),'true');await p.keyboard.press('Escape');assert.equal(await p.locator('#menu').getAttribute('aria-expanded'),'false')}
  assert.deepEqual(errors,[],'Erros JS em tela '+width);await p.close();console.log('PASS',width,'px,',routes.length,'rotas, vínculo e menu');
 }
}finally{await b.close()}
