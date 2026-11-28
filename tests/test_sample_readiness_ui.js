'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
function render(rows){const elements={};const document={getElementById:id=>elements[id]||(elements[id]={})},window={};vm.runInNewContext(fs.readFileSync(path.join(__dirname,'../static/sample_readiness.js'),'utf8'),{document,window,Intl});window.VaosSampleReadiness.render({confirmed_class_counts:rows});elements['maturity-balance'].summary=elements['maturity-summary'].textContent;return elements['maturity-balance'];}
test('small nonzero class ratios remain visible with source counts',()=>{const value=render([{label:'tuck',count:1},{label:'person',count:46812}]);assert.match(value.textContent,/0\.00214%/);assert.match(value.title,/tuck: 1 crops/);assert.match(value.title,/46,812/);});
test('balanced and single-class collections have clear values',()=>{assert.match(render([{label:'car',count:100},{label:'person',count:100}]).textContent,/100%/);assert.equal(render([{label:'person',count:100}]).textContent,'Not applicable');assert.equal(render([]).textContent,'—');});

test("empty collection is not described as single class",()=>{assert.match(render([]).summary,/No confirmed classes yet/);assert.doesNotMatch(render([]).summary,/Single class/);});
