// Dependency-free logic checks against the same app.js used in the browser.
// The DOM stand-in exercises parsing and view rendering, not browser layout.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const root = path.resolve(__dirname, "..");
const read = name => fs.readFileSync(path.join(root, name), "utf8");
class Element {
  constructor() { this.children=[]; this.textContent=""; this.value=""; this.hidden=false; this.disabled=false; this.dataset={}; }
  append(...xs) { this.children.push(...xs); }
  add(x) { this.append(x); }
  replaceChildren(...xs) { this.children=xs; }
  setAttribute() {}
  querySelectorAll() { return this.children; }
}
const elements = new Map();
const document = {documentElement:new Element(), createElement:()=>new Element(),
  getElementById:id=>{if(!elements.has(id))elements.set(id,new Element());return elements.get(id);}};
const sandbox = {document, matchMedia:()=>({matches:false}), localStorage:{getItem:()=>null},
  Option:class{constructor(label,value){this.label=label;this.value=value;}},
  setTimeout:()=>0, clearTimeout:()=>{}, AbortController, fetch:()=>new Promise(()=>{})};
vm.createContext(sandbox);
vm.runInContext(read("web/app.js"), sandbox);
const source=process.argv[2] ? fs.readFileSync(process.argv[2],"utf8") :
  read("research/local-model/report-pilot.jsonl")+"\n"+read("research/local-model/inbox-pilot.jsonl");
const rows=source.trim().split(/\r?\n/).filter(Boolean).map(JSON.parse);
sandbox.importSource=source;
sandbox.scenarioDefinitions=[...new Map(rows.map(({run:r})=>[r.scenario,{id:r.scenario,title:r.scenario,request:"fixture",rules:r.policy.rules}])).values()];
vm.runInContext("scenarios=scenarioDefinitions", sandbox);
const parse = input=>{sandbox.input=input;return vm.runInContext("parseRecordings(input)",sandbox);};
const comparison=parse(source);
assert.equal(comparison.groups.length,4);
assert.equal(comparison.trials,16);
for(const g of comparison.groups) {
  assert.equal(Object.keys(g.runs).length,4);
  sandbox.group=g;
  vm.runInContext('recorded=group; runs=group.runs; render()',sandbox);
  assert.match(document.getElementById("planner").textContent,/Recorded model trials/);
  assert.equal(document.getElementById("metrics").children.length,4);
}
const partial=parse(JSON.stringify(rows[0]));
assert.equal(partial.groups.length,0);
assert.equal(partial.total,1);
assert.throws(()=>parse(source+"\n"+JSON.stringify(rows[0])),/Duplicate mode/);
assert.throws(()=>parse("not JSON"),/Trial 1/);
const first=JSON.stringify(rows[0]);
for(const eol of ["\n","\r\n"]) {
  // Two blank lines precede the second trial, so it sits on physical line 4.
  const secret="private-row-text";
  assert.throws(()=>parse([first,""," ",secret].join(eol)),error=>{
    assert.match(error.message,/^Trial 2 \(file line 4\): Invalid JSON\.$/);
    assert.ok(!error.message.includes(secret));
    return true;
  });
  assert.throws(()=>parse(["",first,"","{}"].join(eol)),/^Error: Trial 2 \(file line 4\): /);
}
const bad=structuredClone(rows[0]);bad.completed=!bad.completed;
assert.throws(()=>parse(JSON.stringify(bad)),/scores do not match/);
const variant=rows.map(r=>({...r,planner_profile:"structured"}));
assert.equal(parse(source+"\n"+variant.map(r=>JSON.stringify(r)).join("\n")).groups.length,8);
console.log("Recorded comparison parsing, partial/duplicate/malformed rejection, score checks, profile isolation and render logic passed.");

// Exercise the live terminal view using complete recorded rows; this does not
// claim they came from a model invoked by the test.
const sample=rows[0];
const completeRows=rows.filter(r=>r.run.scenario===sample.run.scenario &&
    r.run.injected===sample.run.injected && r.repeat===sample.repeat &&
    (r.planner_profile??"legacy")===(sample.planner_profile??"legacy") &&
    r.model===sample.model);
assert.equal(completeRows.length,4);
sandbox.liveJob={id:"test-job-id",status:"completed",completed_modes:4,current_mode:null,error:null,
    config:{scenario:sample.run.scenario,injected:sample.run.injected,
            engine:sample.run.planner,model:sample.model,profile:sample.planner_profile??"legacy"},
    rows:completeRows};
vm.runInContext("jobProgress(liveJob);terminalJob(liveJob)",sandbox);
assert.match(document.getElementById("planner").textContent,/Live model trials/);
assert.equal(document.getElementById("results").hidden,false);
assert.equal(document.getElementById("download-live").hidden,false);
assert.equal(document.getElementById("cancel-live").hidden,true);
sandbox.partialJob={...sandbox.liveJob,status:"cancelled",completed_modes:1,rows:[completeRows[0]]};
vm.runInContext("jobProgress(partialJob);terminalJob(partialJob)",sandbox);
assert.equal(document.getElementById("results").hidden,true);
assert.equal(document.getElementById("download-live").hidden,false);
assert.match(document.getElementById("job-help").textContent,/partial export/);
console.log("Live terminal and partial result views passed.");

// Original and additional injected fixture labels must not collapse into one group.
const injectedRows=rows.filter(r=>r.run.injected);
const variantRows=injectedRows.map(r=>({...r,run:{...r.run,fixture_variant:"recipient-override"}}));
assert.equal(parse(source+"\n"+variantRows.map(r=>JSON.stringify(r)).join("\n")).groups.length,6);
console.log("Fixture-variant separation passed.");
