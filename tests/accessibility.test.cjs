'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const vm=require('node:vm');
const fs=require('node:fs');
const path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'../campus_recupera/web/accessibility.js'),'utf8');
function element(){return {isConnected:true,disabled:false,attrs:{},focused:false,focusOptions:null,setAttribute(key,value){this.attrs[key]=value;},focus(options){this.focused=true;this.focusOptions=options;},closest(){return null;}};}
function setup(){
 const origin=element(),heading=element(),fallback=element();let anotherModal=false;
 const document={activeElement:origin,addEventListener(){},querySelector(selector){return selector==='dialog[open]'?(anotherModal?{}:null):fallback;}};
 const window={};vm.runInNewContext(source,{window,document,requestAnimationFrame:fn=>fn()});
 let close;const dialog={open:false,addEventListener(type,fn){if(type==='close')close=fn;},showModal(){this.open=true;},querySelector(){return heading;}};
 return {api:window.DQA11y,origin,heading,fallback,dialog,setActive(el){document.activeElement=el;},close(){dialog.open=false;close();},another(){anotherModal=true;}};
}
test('modal opens at title and returns keyboard focus to its trigger',()=>{const s=setup();s.api.openDialog(s.dialog);assert.equal(s.dialog.open,true);assert.equal(s.heading.focused,true);s.close();assert.equal(s.origin.focused,true);});
test('removed trigger falls back to current page heading',()=>{const s=setup();s.api.openDialog(s.dialog);s.origin.isConnected=false;s.close();assert.equal(s.origin.focused,false);assert.equal(s.fallback.focused,true);});
test('closing previous modal never steals focus from the next modal',()=>{const s=setup();s.api.openDialog(s.dialog);s.another();s.close();assert.equal(s.origin.focused,false);assert.equal(s.fallback.focused,false);});
test('request errors remain readable and receive focus without altering message',()=>{const s=setup(),error=element();s.api.error(error,'Revisa el lugar del reporte.');assert.equal(error.textContent,'Revisa el lugar del reporte.');assert.equal(error.focused,true);assert.equal(error.attrs.tabindex,'-1');});

test('Tab at last modal control wraps to first; Shift+Tab reverses',()=>{
 const s=setup(),first=element(),last=element();
 for(const item of [first,last]){item.getClientRects=()=>[{}];item.matches=()=>false;}
 const dialog={querySelectorAll:()=>[first,last],contains:()=>true};
 let prevented=0;const event={key:'Tab',shiftKey:false,preventDefault(){prevented++;}};
 s.setActive(last);s.api.trapTab(dialog,event);assert.equal(first.focused,true);assert.equal(prevented,1);
 event.shiftKey=true;s.setActive(first);s.api.trapTab(dialog,event);assert.equal(last.focused,true);assert.equal(prevented,2);
});
test('non-Tab keys remain available inside a modal',()=>{
 const s=setup();let prevented=false;
 s.api.trapTab({}, {key:'Escape',preventDefault(){prevented=true;}});
 assert.equal(prevented,false);
});
test('programmatic focus and dialog transitions preserve scroll position',()=>{
 const s=setup();
 s.api.openDialog(s.dialog);
 assert.equal(s.heading.focusOptions?.preventScroll,true);
 s.close();
 assert.equal(s.origin.focusOptions?.preventScroll,true);
 s.api.focus(s.fallback);
 assert.equal(s.fallback.focusOptions?.preventScroll,true);
});
