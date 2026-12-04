// Lay out ELK JSON graphs (a JSON array on stdin) and print the laid-out array on stdout.
// Used by tools/blockdraw.py. Needs elkjs (`npm install elkjs`); NODE_PATH may point at it.
let ELK;
try { ELK = require('elkjs/lib/elk.bundled.js'); }
catch (e) { console.error('elkjs not found: npm install elkjs (or set NODE_PATH)'); process.exit(2); }
const elk = new ELK();
let input = '';
process.stdin.on('data', d => { input += d; });
process.stdin.on('end', async () => {
  const graphs = JSON.parse(input);
  const out = [];
  for (const g of graphs) out.push(await elk.layout(g));
  process.stdout.write(JSON.stringify(out));
});
