// Lightweight DOM harness for preference changes, exclusions, recommendation cards, and reset.
// Run from the repository root with: node tests/check_demo.js
const fs = require('fs');
const vm = require('vm');
const assert = require('assert');
const html = fs.readFileSync('demo.html', 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];

class Element {
  constructor(id = '') { this.id = id; this.options = []; this.children = []; this.dataset = {}; this.attributes = {}; this._value = ''; this._selectedIndex = -1; this.handlers = {}; this.textContent = ''; this.innerHTML = ''; this.className = ''; this.type = ''; this.multiple = false; this.classList = { add: c => { this.className += ` ${c}`; }, remove: c => { this.className = this.className.split(' ').filter(x => x !== c).join(' '); }, contains: c => this.className.split(' ').includes(c), toggle: c => this.classList.contains(c) ? this.classList.remove(c) : this.classList.add(c) }; }
  append(item) { this.children.push(item); if (this.id && ['genres','primary','interests','authors','languages','lengths','formats','level','mandatory','age'].includes(this.id)) this.options.push(item); }
  setAttribute(k,v) { this.attributes[k] = v; }
  addEventListener(k,fn) { this.handlers[k] = fn; }
  scrollIntoView() {}
  set selectedIndex(n) { this._selectedIndex=n; if(n===-1) this.options.forEach(o=>o.selected=false); else this.options.forEach((o,i)=>o.selected=i===n); }
  get selectedOptions() { return this.options.filter(o=>o.selected); }
  set value(v) { this._value=v; const hit=this.options.find(o=>o.value===v); if(hit) { this.options.forEach(o=>o.selected=false); hit.selected=true; } }
  get value() { return this.selectedOptions[0]?.value || this._value || ''; }
}
const elements = new Map();
const ids = ['genres','primary','interests','authors','languages','lengths','formats','level','mandatory','age','contentChips','discover','reset','results','resultContent'];
for (const id of ids) elements.set(id,new Element(id));
for (const [value,text] of [['','No preference'],['Under12','Under 12'],['To15','12–15'],['To17','16–17'],['Adult18Plus','18+']]) { const o=new Element();o.value=value;o.textContent=text;elements.get('age').options.push(o); }
elements.get('age').options[4].selected=true;
elements.get('level').options.push(Object.assign(new Element(),{value:'',textContent:'No preference'}));
const document = { getElementById:id=>elements.get(id)||new Element(id), createElement:()=>new Element(), querySelectorAll:selector=>selector==='select'?[...elements.values()].filter(e=>['genres','primary','interests','authors','languages','lengths','formats','level','mandatory','age'].includes(e.id)):selector==='.chip.active'?elements.get('contentChips').children.filter(e=>e.classList.contains('active')):selector==='.chip'?elements.get('contentChips').children:[] };
const context={document,console};
vm.createContext(context);
vm.runInContext(`${script.replace('const rec=rows.filter', 'globalThis.__rows=rows; globalThis.__pref=p; const rec=rows.filter')}\nglobalThis.__bookCount = BOOKS.length;`,context);
assert.equal(context.__bookCount,31,'all 31 catalog records are embedded');
function choose(id,values){const e=elements.get(id);e.options.forEach(o=>o.selected=values.includes(o.value));}
function grid(){return (elements.get('resultContent').innerHTML.match(/<article class="book-card">[\s\S]*?<\/article>/g)||[]).join('');}

// The starter profile must return dataset titles and matching explanations.
context.run();
assert(grid().includes('Project Hail Mary'),'starter profile returns a catalog recommendation');
assert(grid().includes('Why this book'),'recommendations explain matching criteria');

// Content rejection removes The Shining from recommendation cards and reports why.
choose('genres',['Horror']);choose('interests',['Psychology']);choose('languages',['English']);choose('formats',['Print']);
choose('level',[]);choose('lengths',[]);choose('age',['Adult18Plus']);
elements.get('contentChips').children.find(e=>e.dataset.value==='Horror').classList.add('active');
context.run();
assert(!grid().includes('The Shining'),'a content-excluded book never appears as a recommendation');
assert(elements.get('resultContent').innerHTML.includes('Content: Horror'),'content exclusion reason is shown');

// Under-12 restrictions exclude the Horror title even without a content chip.
elements.get('contentChips').children.forEach(e=>e.classList.remove('active'));
choose('age',['Under12']);context.run();
assert(!grid().includes('The Shining'),'age-unsuitable book never appears as a recommendation');
assert(elements.get('resultContent').innerHTML.includes('Age limit: 18+'),'age exclusion reason is shown');
choose('age',['To15']);context.run();
assert(!grid().includes('The Shining'),'18+ title is excluded for ages 12–15');
choose('age',['To17']);context.run();
assert(!grid().includes('The Shining'),'18+ title is excluded for ages 16–17');
choose('age',['Adult18Plus']);context.run();
assert(grid().includes('The Shining'),'18+ title is allowed for adult users when content is accepted');

// Violence restriction is respected by the recommendation cards.
choose('genres',['Science Fiction']);choose('interests',['Technology']);choose('languages',['English']);choose('formats',['Print']);choose('age',['Adult18Plus']);
elements.get('contentChips').children.find(e=>e.dataset.value==='Violence').classList.add('active');
context.run();
assert(!grid().includes('Nineteen Eighty-Four'),'violence-tagged title is filtered out');
assert(grid().includes('Project Hail Mary'),'eligible titles remain after content filtering');
elements.get('contentChips').children.forEach(e=>e.classList.remove('active'));
elements.get('contentChips').children.find(e=>e.dataset.value==='StrongLanguage').classList.add('active');
context.run();
assert(!grid().includes('The Martian'),'strong-language-tagged title is filtered out');

// Hard constraints can leave no result, which must be communicated clearly.
elements.get('contentChips').children.forEach(e=>e.classList.remove('active'));
elements.get('contentChips').children.find(e=>e.dataset.value==='Horror').classList.add('active');
choose('genres',['Horror']);choose('interests',['Psychology']);choose('languages',['English']);choose('formats',['Print']);
choose('age',['Under12']);choose('mandatory',['Genre']);context.run();
assert(elements.get('resultContent').innerHTML.includes('No suitable books found.'),'empty outcome has a friendly message');
assert.equal(grid(),'','empty outcome has no recommendation cards');

// The reset button clears all optional selections/chips and restores the age default.
elements.get('reset').handlers.click();
assert.equal(elements.get('genres').selectedOptions.length,0,'reset clears genre selections');
assert.equal(elements.get('contentChips').children.filter(e=>e.classList.contains('active')).length,0,'reset clears content chips');
assert.equal(elements.get('age').value,'Adult18Plus','reset restores default age group');
console.log('Demo checks passed: 31 books, matching, content and age exclusions, explanations, reset.');
