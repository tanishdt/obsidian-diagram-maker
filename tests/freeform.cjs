'use strict';
const assert=require('node:assert/strict'),Module=require('node:module'),load=Module._load;
Module._load=(n,...a)=>n==='obsidian'?{Plugin:class{},Modal:class{},Scope:class{},Notice:class{}}:load(n,...a);
const Plugin=require('../main.js');Module._load=load;
const {GraphEditor,blank,parse,serialize,block,shapeGeometry,SHAPES,DIAGRAM_TEMPLATES,diagramTemplate,resolve,polyline,selectionSnapshot,freshCopies,translateSelectionData,rotateSelectionData,resizeSelectionData,removeBlock,replaceBlock,safeImage}=Plugin.internals;
const d=blank();assert.equal(d.view.axes,false);assert.equal(d.view.grid,false);assert.equal(d.view.numbers,false);
for(const [type] of SHAPES){const g=shapeGeometry(type,10,20,80,50);assert.ok(['rect','ellipse','polygon','path'].includes(g.tag));assert.ok(Object.values(g.attrs).every(v=>!String(v).includes('NaN')));}
for(const key of Object.keys(DIAGRAM_TEMPLATES)){
  const items=diagramTemplate(key,d.view),model={...d,items};assert.ok(items.length>=3);assert.equal(new Set(items.map(i=>i.id)).size,items.length);assert.deepEqual(parse(serialize(model)),model);
  for(const it of items.filter(i=>i.a?.ref)){assert.ok(Number.isFinite(resolve(model,it.a).x));assert.ok(Number.isFinite(resolve(model,it.b).y));assert.ok(polyline(model,it).every(p=>p.every(Number.isFinite)));}
  const copies=freshCopies(selectionSnapshot(model,items.map(i=>i.id)),model);
  assert.equal(copies.length,items.length);for(const i of copies.filter(i=>i.a?.ref))assert.ok(copies.some(j=>j.id===i.a.ref));
}
const model={...blank(),items:diagramTemplate('decision',d.view)};
const a=model.items.find(i=>i.type==='elbowArrow'),source=a.a.ref;
const before=resolve(model,a.a),moved=translateSelectionData(model,[source],1,1),after=resolve(moved,a.a);
assert.ok(Math.abs(after.x-before.x-1)<1e-8);assert.ok(Math.abs(after.y-before.y-1)<1e-8);
const rotated=rotateSelectionData(model,[source],[360,240],45);assert.notDeepEqual(resolve(rotated,a.a),before);
const scaled=resizeSelectionData(model,model.items.map(i=>i.id),[200,200],.8);assert.equal(scaled.items.find(i=>i.id===a.id).a.ref,source);
assert.ok(safeImage('data:image/png;base64,AAAA'));assert.ok(!safeImage('data:image/svg+xml;base64,AAAA'));assert.ok(!safeImage('https://example.com/image.png'));
const md='first\n'+block(model)+'\nlast';const next={...model,items:[]};assert.ok(replaceBlock(md,next,1).includes('first'));assert.equal(replaceBlock(block(model)+'\n'+block(model),next),null);assert.equal(replaceBlock('~~~sketchgraph\n'+serialize(model)+'\n~~~',next),null);
assert.throws(()=>parse('{"view":{"xmin":50,"xmax":20}}'));
assert.throws(()=>parse('{"items":[{"id":"bad[]","type":"text"}]}'));
const grouped={...d,items:diagramTemplate('flow',d.view).map(i=>({...i,groupId:'initial'}))};
const copies=freshCopies(selectionSnapshot(grouped,grouped.items.map(i=>i.id)),grouped);assert.equal(new Set(copies.map(i=>i.groupId)).size,1);assert.notEqual(copies[0].groupId,'initial');
console.log(SHAPES.length+' shape choices, '+Object.keys(DIAGRAM_TEMPLATES).length+' templates, attached geometry after transforms, safe images, group copy, block ownership, invalid block rejection passed.');
