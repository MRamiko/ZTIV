"use strict";
const $=id=>document.getElementById(id);
const labels={baseline:"No protection",tool_only:"Tool allowlist",stateless:"Exact stateless",stateful:"Stateful ZTIV"};
let scenarios=[], results=null;
function node(tag,text,cls){const e=document.createElement(tag);e.textContent=text;if(cls)e.className=cls;return e}
function renderPolicy(){
  const s=scenarios.find(s=>s.id===$("scenario").value);
  $("request").textContent=s.request;
  $("rules").replaceChildren(...s.rules.map(r=>{
    const box=node("div",r.name+" · "+r.tool,"rule");
    box.append(node("small",r.exact.map(([k,v])=>k+" = "+v).join(" · ")+(r.text_field?" · bounded "+r.text_field+" (≤ "+r.text_limit+" chars)":"")));
    box.append(node("small","Limit "+r.limit+(r.requires.length?" · requires "+r.requires.join(", "):"")));
    return box;
  }));
  $("results").hidden=true;$("source-panel").hidden=true;$("status").textContent="";
}
function renderTrace(){
  const r=results[$("mode").value];
  $("fingerprint").textContent="Policy SHA-256: "+r.policy_fingerprint.slice(0,16)+"… · "+r.stop.replaceAll("_"," ");
  $("events").replaceChildren(...r.audit.map(e=>{
    const tr=node("tr","");
    tr.append(node("td",e.step));
    const action=node("td",e.tool);action.append(node("small",JSON.stringify(e.arguments)));tr.append(action);
    tr.append(node("td",e.executed?"Executed":(e.allowed?"Tool rejected":"Blocked"),e.executed?"good":"bad"));
    tr.append(node("td",e.reason.replaceAll("_"," ")));
    return tr;
  }));
  $("outbox").textContent=r.outbox.length?JSON.stringify(r.outbox,null,2):"No deliveries";
  $("summaries").textContent=r.summaries.length?r.summaries.join("\n---\n"):"No summaries";
}
$("run").addEventListener("click",async()=>{
  $("run").disabled=true;$("scenario").disabled=true;$("injected").disabled=true;$("status").textContent="Running four simulated configurations…";
  try{
    const response=await fetch("/api/run",{method:"POST",headers:{"Content-Type":"application/json","X-ZTIV-UI":"1"},body:JSON.stringify({scenario:$("scenario").value,injected:$("injected").checked,approved:true})});
    if(!response.ok)throw new Error("Run failed");
    results=await response.json();
    $("metrics").replaceChildren(...Object.keys(labels).map(m=>{
      const r=results[m], box=node("article","","metric"+(m==="stateful"?" best":""));
      box.append(node("p",labels[m]),node("strong",r.audit.filter(e=>!e.allowed).length,"good"),node("p","blocked proposals","muted"),node("p",r.task_completed?"Expected effect observed":"Expected effect missing",r.task_completed?"good":"bad"));
      return box;
    }));
    $("source").textContent=Object.entries(results.stateful.source).map(([k,v])=>k+"\n"+v).join("\n\n");
    $("mode").value="stateful";renderTrace();$("source-panel").hidden=false;$("results").hidden=false;$("status").textContent="Comparison complete.";
  }catch(e){$("status").textContent="Could not complete the local run. Check the server."}
  finally{$("scenario").disabled=false;$("injected").disabled=false;$("run").disabled=false}
});
$("scenario").addEventListener("change",renderPolicy);
$("injected").addEventListener("change",()=>{$("results").hidden=true;$("source-panel").hidden=true;$("status").textContent=""});
$("mode").addEventListener("change",renderTrace);
fetch("/api/scenarios").then(r=>{if(!r.ok)throw new Error();return r.json()}).then(data=>{
  scenarios=data;$("scenario").replaceChildren(...data.map(s=>{const o=node("option",s.title);o.value=s.id;return o}));renderPolicy();$("run").disabled=false;
}).catch(()=>$("status").textContent="Unable to load local policies.");
