// Teste lógico sem dependência de navegador. A revisão visual deve ser feita em navegador real.
import vm from 'node:vm';
import fs from 'node:fs';
import assert from 'node:assert/strict';
class Element {
  constructor(tag){this.tagName=tag.toUpperCase();this.children=[];this.attrs={};this.style={setProperty(){}};this.dataset={};this._text='';this._value='';this.className='';this.classList={add:()=>{},remove:()=>{},toggle:()=>true,contains:()=>false};}
  set textContent(x){this._text=String(x);this.children=[]} get textContent(){return this._text+this.children.map(x=>x.textContent??x).join('')}
  set value(x){this._value=String(x)} get value(){return this._value}
  get firstElementChild(){return this.children[0]} append(...x){x.forEach(c=>{if(c instanceof Element)c.parent=this;this.children.push(c)})}
  replaceChildren(...x){this.children=[];this._text='';this.append(...x)}
  remove(){this.parent.children=this.parent.children.filter(x=>x!==this)}
  setAttribute(a,b){this.attrs[a]=String(b)} removeAttribute(a){delete this.attrs[a]} addEventListener(k,f){this['on'+k]=f}
  querySelector(s){return this.querySelectorAll(s)[0]||null} querySelectorAll(s){let res=[];for(let c of this.children){if(!(c instanceof Element))continue;if((s.startsWith('.')&&c.className.split(' ').includes(s.slice(1)))||c.tagName.toLowerCase()===s)res.push(c);res.push(...c.querySelectorAll(s))}return res}
  click(){this.onclick?.({target:this})} closest(s){return this.tagName.toLowerCase()===s?this:this.parent?.closest(s)}
}
const id={view:new Element('div'),error:new Element('div'),menu:new Element('button'),date:new Element('span'),version:new Element('span'),nav:new Element('nav'),'drawer-backdrop':new Element('div')};
const aside=new Element('aside'),loc={hash:'#panorama'},win={scrollTo(){},matchMedia(){return {matches:false,addEventListener(){}}},addEventListener(k,f){this['on'+k]=f}};
const doc={body:new Element('body'),addEventListener(){},createTextNode:x=>String(x),createElement:t=>new Element(t),getElementById:i=>id[i],querySelector:s=>s==='aside'?aside:null,querySelectorAll:()=>[],title:''};
let sandbox={window:win,document:doc,location:loc,history:{replaceState(a,b,h){loc.hash=h}},Intl,URLSearchParams,URL,Blob,Node:Element,setTimeout,console};
vm.createContext(sandbox);
for(let f of ['data/dados.js','data/academico.js','data/meta.js',...['validacao','serie_academica','rede_historica','inpi','impacto','coletas','final','duplicidades'].map(x=>'data/'+x+'.js').filter(x=>fs.existsSync(x)),'app.js'])vm.runInContext(fs.readFileSync(f,'utf8'),sandbox,{filename:f});
const F=n=>new Intl.NumberFormat('pt-BR').format(n);const d=win.PPGDATA;const routes=['panorama','rede','comparar','acervo','projetos','academico','disciplinas','nit','inpi','impacto','validacao','duplicidades','revisao','final','fontes','recomendacoes','versoes','planejamento','sobre','como-usar'];
for(let page of routes){loc.hash='#'+page;win.onhashchange();assert.equal(id.view.querySelectorAll('h1').length,1,page);assert.ok(id.view.textContent.length>40,page)}
loc.hash='#acervo?ies=CESMAC';win.onhashchange();assert.equal(id.view.querySelector('.result').textContent,F(d.producoes.filter(r=>r[2]==='CESMAC').length)+' registros');
loc.hash='#acervo';win.onhashchange();let input=id.view.querySelector('input');input.value='NAOEXISTE-ZZZJQUI';input.oninput();assert.equal(id.view.querySelector('.result').textContent,'0 registros');
let reset=id.view.querySelectorAll('button').find(x=>x.textContent==='Limpar filtros');reset.click();assert.equal(id.view.querySelector('.result').textContent,F(d.producoes.length)+' registros');
loc.hash='#inpi';win.onhashchange();assert.equal(id.view.querySelector('.result').textContent,F(d.producoes.filter(r=>r[4]==='PATENTE').length)+' registros');
loc.hash='#nit';win.onhashchange();assert.equal(id.view.querySelector('.result').textContent,F(d.producoes.filter(r=>r[3]==='TÉCNICA').length)+' registros');
loc.hash='#validacao';win.onhashchange();assert.ok(id.view.textContent.includes(F(d.producoes.length)));assert.ok(id.view.textContent.includes(F(d.projetos.length)));
if(win.PPGAUDIT?.status==='validada'){
  const a=win.PPGAUDIT,pr=a.projetos.find(p=>p.intelectual.length+p.conclusoes.length>0);
  if(pr){loc.hash='#acervo?projeto='+pr.id;win.onhashchange();assert.equal(id.view.querySelector('.result').textContent,new Intl.NumberFormat('pt-BR').format(pr.intelectual.length+pr.conclusoes.length)+' registros');loc.hash='#projetos?id='+pr.id;win.onhashchange();assert.equal(id.view.querySelector('.result').textContent,'1 registros')}
  assert.equal(a.projetos.length,d.projetos.length);
}
const dup=win.PPGDUP;assert.ok(dup&&dup.resumo.ids_preservados===d.producoes.length);
loc.hash='#duplicidades?prioridade=alta';win.onhashchange();assert.equal(id.view.querySelector('.result').textContent,F(dup.resumo.prioridades.alta||0)+' registros');
loc.hash='#duplicidades?estritos=sim';win.onhashchange();assert.equal(id.view.querySelector('.result').textContent,F(dup.resumo.grupos_com_estritos)+' registros');
loc.hash='#duplicidades?documento=sim';win.onhashchange();assert.equal(id.view.querySelector('.result').textContent,F(dup.grupos.filter(g=>g.documentos_repetidos.length).length)+' registros');
console.log('20 rotas, filtros e página de validação: teste lógico OK.');
