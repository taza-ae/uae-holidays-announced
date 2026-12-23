// Writes data/hijri_calendar.csv: the Gregorian date of each Hijri day a UAE public holiday is tied to,
// as two calendars computed in advance give it: Umm al-Qura and the tabular (arithmetic) Islamic calendar.
// Both come from the ICU data built into Node (Intl), so the file can be rebuilt anywhere: node tools/hijri.mjs
import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const OUT = join(dirname(fileURLToPath(import.meta.url)), '..', 'data', 'hijri_calendar.csv');
const FIRST = 2016, LAST = 2028;
const DAYS = [            // month, day, key
  [7, 27, 'isra_miraj'], [9, 29, 'ramadan_29'], [9, 30, 'ramadan_30'], [10, 1, 'eid_al_fitr'], [10, 3, 'shawwal_3'],
  [12, 9, 'arafat_day'], [12, 10, 'eid_al_adha'], [12, 12, 'dhu_al_hijjah_12'], [1, 1, 'islamic_new_year'], [3, 12, 'mawlid'],
];
const MONTHS = ['Muharram', 'Safar', "Rabi' al-Awwal", "Rabi' al-Thani", 'Jumada al-Ula', 'Jumada al-Akhirah', 'Rajab',
  "Sha'ban", 'Ramadan', 'Shawwal', "Dhu al-Qi'dah", 'Dhu al-Hijjah'];

function table(calendar) {
  const fmt = new Intl.DateTimeFormat('en-u-ca-' + calendar + '-nu-latn', { timeZone: 'UTC', year: 'numeric', month: 'numeric', day: 'numeric' });
  const map = new Map();
  for (let t = Date.UTC(FIRST, 0, 1); t <= Date.UTC(LAST, 11, 31); t += 86400000) {
    const p = Object.fromEntries(fmt.formatToParts(new Date(t)).map(x => [x.type, x.value]));
    map.set(`${parseInt(p.year)}-${parseInt(p.month)}-${parseInt(p.day)}`, new Date(t).toISOString().slice(0, 10));
  }
  return map;
}

const uq = table('islamic-umalqura'), tab = table('islamic-civil');
const rows = [];
for (let hy = 1438; hy <= 1450; hy++)
  for (const [m, d, key] of DAYS) {
    const k = `${hy}-${m}-${d}`;
    if (!uq.has(k) && !tab.has(k)) continue;
    rows.push([hy, m, d, `${d} ${MONTHS[m - 1]} ${hy}`, key, uq.get(k) || '', tab.get(k) || '']);
  }
rows.sort((a, b) => (a[5] || a[6]).localeCompare(b[5] || b[6]));
const quote = v => /[",]/.test(String(v)) ? '"' + String(v).replace(/"/g, '""') + '"' : v;
writeFileSync(OUT, 'hijri_year,hijri_month,hijri_day,hijri_date,key,umm_al_qura,tabular\n' + rows.map(r => r.map(quote).join(',')).join('\n') + '\n');
console.log(rows.length, 'rows', process.versions.icu);
