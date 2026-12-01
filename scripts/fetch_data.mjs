// Downloads current card data from tos-tools and the checkup site into data/*.json
import fs from 'node:fs';
import vm from 'node:vm';

const TT = 'https://raw.githubusercontent.com/tinghan33704/tos-tools/main/src/constant/';
const FILES = { monster: 'monsterData.tsx', leader: 'leaderData.tsx', armed: 'armedCraftData.tsx' };
const get = async u => { const r = await fetch(u); if (!r.ok) throw new Error(`${u} -> ${r.status}`); return r.text(); };

function literalAfter(src, i) {
  let d = 0, q = null, j = i;
  for (; j < src.length; j++) {
    const c = src[j];
    if (q) { if (c === '\\') { j++; continue } if (c === q) q = null; }
    else if (c === '`' || c === '"' || c === "'") q = c;
    else if (c === '[' || c === '{') d++;
    else if ((c === ']' || c === '}') && --d === 0) break;
  }
  return src.slice(i, j + 1);
}
const evalLit = s => vm.runInNewContext('(' + s + ')', {}, { timeout: 60000 });

fs.mkdirSync('data', { recursive: true });
const ver = {};
for (const [k, f] of Object.entries(FILES)) {
  const s = await get(TT + f);
  const m = s.match(/Last modified\s*:\s*([\d. :]+)/);
  ver[k] = m ? m[1].trim() : '';
  const i = s.indexOf('[', s.indexOf('=', s.indexOf('export const')));
  const arr = evalLit(literalAfter(s, i));
  fs.writeFileSync(`data/tt_${k}.json`, JSON.stringify(arr));
  console.log(k, arr.length, ver[k]);
}
const html = await get('https://checkup.tosgame.com/');
const js = html.match(/src="(\/assets\/index-[^"]+\.js)"/)[1];
const app = await get('https://checkup.tosgame.com' + js);
const ci = app.indexOf('cards=[{id:1,groupId');
if (ci < 0) throw new Error('cards table not found in checkup bundle');
const cards = evalLit(literalAfter(app, ci + 6));
fs.writeFileSync('data/cards_db.json', JSON.stringify(cards));
fs.writeFileSync('data/version.json', JSON.stringify(ver));
console.log('cards_db', cards.length);
