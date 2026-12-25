import {getLlama,LlamaChatSession} from 'node-llama-cpp';
import http from 'node:http';
const llama=await getLlama({gpu:false,build:'never'});
const model=await llama.loadModel({modelPath:process.argv[2]});
const context=await model.createContext({contextSize:4096,threads:4});
const seq=context.getSequence();
const grammar=await llama.getGrammarFor("json");
http.createServer(async(req,res)=>{
 let body='';for await(const chunk of req)body+=chunk;
 const {messages}=JSON.parse(body);
 await seq.clearHistory();
 const chat=new LlamaChatSession({contextSequence:seq,systemPrompt:messages[0].content});
 const content=await chat.prompt(messages.slice(1).map(m=>m.content).join('\n'),{grammar,maxTokens:110,temperature:0});
 console.log(content);res.end(JSON.stringify({message:{content}}));chat.dispose({disposeSequence:false});
}).listen(11434,'127.0.0.1',()=>console.log('ready'));
