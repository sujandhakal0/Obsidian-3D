const fs = require('fs');
const jsdom = require('jsdom');
const { JSDOM } = jsdom;
const html = fs.readFileSync('notes3D.html', 'utf8');

const dom = new JSDOM(html, { 
  runScripts: "dangerously", 
  resources: "usable",
  virtualConsole: (new jsdom.VirtualConsole()).sendTo(console) 
});

setTimeout(() => {
  try {
    const ncsv = fs.readFileSync('notes.csv', 'utf8');
    const ecsv = fs.readFileSync('links.csv', 'utf8');
    dom.window.rawNotes = ncsv;
    dom.window.rawLinks = ecsv;
    dom.window.processData();
    console.log("processData() finished without crashing!");
  } catch (e) {
    console.error("RUNTIME ERROR:", e);
  }
}, 2000);
