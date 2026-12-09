const fs=require('fs'),vm=require('vm'),assert=require('assert');
const questions=JSON.parse(fs.readFileSync('dist/questions.json','utf8'));
assert.equal(questions.length,585);
for(const q of questions){assert(q.prompt);if(q.type==='choice'){assert(q.options.length>=4);assert(q.answer.every(k=>q.options.some(o=>o.key===k)))}else{assert(q.questionImages.length&&q.answerImages.length);for(const p of [...q.questionImages,...q.answerImages])assert(fs.existsSync('dist/'+p))}}
const nodes=new Map();function node(s){if(!nodes.has(s))nodes.set(s,{innerHTML:'',textContent:'',querySelectorAll:()=>[]});return nodes.get(s)}
const ctx=vm.createContext({questions,console,document:{querySelector:node,documentElement:{lang:'en'}},localStorage:{getItem:()=>null,setItem:()=>{}},fetch:()=>new Promise(()=>{}),setInterval:()=>1,clearInterval:()=>{},window:{scrollTo:()=>{}},confirm:()=>true});
vm.runInContext(fs.readFileSync('dist/i18n.js','utf8'),ctx);
vm.runInContext(fs.readFileSync('dist/app.js','utf8'),ctx);const run=s=>vm.runInContext(s,ctx);
run('bank=questions; home(); start("all",10,"ordered")');assert.equal(run('state.ids.length'),10);assert(!node('#app').innerHTML.includes('Partial Dependence Plots (PDPs) are'));
run('state.answers[1]={selected:["B"]}');assert(run('isRight(current(),state.answers[1])'));run('state.answers[1]={selected:["A"]}');assert(!run('isRight(current(),state.answers[1])'));
run('state.answers[1]={selected:["B"]};finish()');assert(node('#app').innerHTML.includes('10%'));assert.equal(run('saved.history.length'),1);
run('mode="exam";start("all",585,"90")');assert.equal(run('state.ids.length'),547);assert(run('state.ids.every(id=>bank.find(q=>q.id===id).type==="choice")'));
run('let multi=bank.find(q=>q.answer.length>1)');assert(run('isRight(multi,{selected:[...multi.answer].reverse()})'));assert(!run('isRight(multi,{selected:multi.answer.slice(0,1)})'));
run('mode="practice";start("visual",585,"ordered")');assert.equal(run('state.ids.length'),38);assert(!node('#app').innerHTML.includes('alt="Source solution'));run('state.answers[current().id]={checked:true};renderQuestion()');assert(node('#app').innerHTML.includes('alt="Source solution'));run('state.answers[current().id].self=true;finish()');assert.equal(run('saved.history.length'),2);
console.log('Passed: all records, image assets, scoring, multiple answers, exam filtering, results, visual answer concealment.');

const chinese=JSON.parse(fs.readFileSync('dist/questions.zh.json','utf8'));assert.equal(chinese.length,585);
for(let i=0;i<585;i++){const en=questions[i],zh=chinese[i];assert.equal(en.id,zh.id);assert.equal(en.type,zh.type);assert.deepEqual(en.answer,zh.answer);assert(/[\u3400-\u9fff]/.test(zh.prompt));if(en.type==='choice'){assert.deepEqual(en.options.map(o=>o.key),zh.options.map(o=>o.key));assert(zh.options.every(o=>o.text))}else for(const p of [...zh.questionImages,...zh.answerImages])assert(fs.existsSync('dist/'+p));}
ctx.chinese=chinese;run('bank=questions.map((q,i)=>({...q,zh:chinese[i]}));language="zh";home()');assert(node('#app').innerHTML.includes('开始新一轮练习'));
run('start("all",10,"ordered")');assert(node('#app').innerHTML.includes('部分依赖图'));assert(node('#app').innerHTML.includes('检查答案'));assert(!node('#app').innerHTML.includes('class="feedback"'));
run('state.answers[1]={selected:["B"],checked:true};record(current(),state.answers[1]);saved.bookmarks=[1];storeSession();language="en";renderQuestion()');assert(node('#app').innerHTML.includes('Partial dependence plots'));assert(run('state.answers[1].selected[0]==="B"&&saved.stats[1].correct&&saved.bookmarks.includes(1)'));
run('language="zh";renderQuestion()');assert(node('#app').innerHTML.includes('透明度'));assert(run('isRight(current(),state.answers[1])'));
run('mode="exam";start("all",65,"90")');assert.equal(run('state.ids.length'),65);assert(!node('#app').innerHTML.includes('class="feedback"'));
run('finish()');assert(node('#app').innerHTML.includes('返回首页'));
run('mode="practice";start("visual",38,"ordered")');assert(node('#app').innerHTML.includes('images/zh/'));assert(!node('#app').innerHTML.includes('alt="Source solution'));run('state.answers[current().id]={checked:true};renderQuestion()');assert(node('#app').innerHTML.includes('原文答案'));
console.log('Passed: Chinese alignment, all answer keys and assets, translated UI, language switching, preserved answers/bookmarks, Chinese mocks and visual reveal.');
