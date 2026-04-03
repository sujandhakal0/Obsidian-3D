const fs = require('fs');
const html = fs.readFileSync('notes3D.html', 'utf8');
const js = html.split('<script>')[1].split('</script>')[0];
const vm = require('vm');
const context = vm.createContext({ console: console });
const runjs = js.replace(/const COLS=.*/ms, '');
vm.runInContext(runjs + '; window = { N: N, E: E }', context);

let ncsv = 'id,title,category,isHub\n';
context.window.N.forEach(n => {
  ncsv += `${n.id},${n.l.replace(/,/g, '')},${n.c},${n.hub}\n`;
});
fs.writeFileSync('notes.csv', ncsv);

let ecsv = 'source,target\n';
context.window.E.forEach(([a,b]) => {
  ecsv += `${a},${b}\n`;
});
fs.writeFileSync('links.csv', ecsv);
console.log('Successfully generated notes.csv and links.csv');
