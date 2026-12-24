// UAE public holidays as they were officially announced, for the federal government and the private sector.
//
//   import { isHoliday, holidays } from 'uae-holidays-announced';
//   isHoliday('2026-12-04', 'public')   // true
//   isHoliday('2026-12-04', 'private')  // false
//
// Every date comes from an announcement listed with its source in data/announcements.csv.
// Nothing is predicted: a year that has not been announced throws NotAnnounced. No dependencies.
// A year becomes known piece by piece: its first holidays are returned as soon as they are announced, with
// year_complete: false, and knownUntil() is the last date for which the functions answer.
// Dates go in and come out as 'YYYY-MM-DD' strings; a Date is read by its UTC day.
import DATA from './data.js';

export const SECTORS = ['public', 'private'];
const WEEKDAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const DAY = 86400000;
const COMPLETE = new Set(DATA.complete_years);
const FIRST = Math.min(...COMPLETE), LAST = Math.max(...COMPLETE);
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

export class NotAnnounced extends Error {
  constructor(message) {
    super(message);
    this.name = 'NotAnnounced';
  }
}

function iso(value) {
  if (value instanceof Date) return value.toISOString().slice(0, 10);
  const text = String(value).slice(0, 10);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(text) || Number.isNaN(Date.parse(text))) throw new RangeError('not a date: ' + value);
  return text;
}
const time = text => Date.parse(text + 'T00:00:00Z');
const plus = (text, n) => new Date(time(text) + n * DAY).toISOString().slice(0, 10);
const weekday = text => WEEKDAYS[new Date(time(text)).getUTCDay()];

function sectorOf(sector) {
  if (!SECTORS.includes(sector)) throw new RangeError("sector is 'public' (federal government) or 'private'");
  return sector;
}
function record() {
  const [y, m, d] = DATA.known_until.split('-').map(Number);
  return `the record covers ${FIRST} to ${LAST}` + (y > LAST ? ` in full and ${y} up to ${d} ${MONTHS[m - 1]} ${y}` : '')
    + '. Later holidays are added when they are announced, usually one to two weeks ahead';
}
function knownYear(year) {
  if (!COMPLETE.has(Number(year)) && !DATA.holidays.some(h => h.year === Number(year)))
    throw new NotAnnounced(`${year} has not been announced: ${record()}`);
}
function knownDay(day) {
  if (Number(day.slice(0, 4)) < FIRST || day > DATA.known_until)
    throw new NotAnnounced(`${day} is outside the announced dates: ${record()}`);
}

const OFF = { public: new Map(), private: new Map() };
for (const h of DATA.holidays) {
  if (h.applies_to !== 'all') continue;
  for (let day = h.start; day <= h.end; day = plus(day, 1)) OFF[h.sector].set(day, h);
}

function shape(h) {
  const names = DATA.names[h.holiday];
  return { holiday: h.holiday, name: names.en, name_ar: names.ar, start: h.start, end: h.end,
    days: Math.round((time(h.end) - time(h.start)) / DAY) + 1, announced_on: h.announced_on, source: h.source, source_type: h.source_type };
}

/** The years for which every holiday has been announced. */
export function years() {
  return [...COMPLETE].sort();
}

/** True when every holiday of the year has been announced, false when none or only some have. */
export function yearComplete(year) {
  return COMPLETE.has(Number(year));
}

/** The last date ('YYYY-MM-DD') for which the announcements settle whether it is a holiday or a working day. */
export function knownUntil() {
  return DATA.known_until;
}

/**
 * The holidays of a year as announced, in date order. `source_type` is 'official' or 'press' (a newspaper's report
 * of the announcement). `year_complete` is false while the later holidays of that year are still to be announced.
 */
export function holidays(year, sector = 'private') {
  sectorOf(sector); knownYear(year);
  return DATA.holidays.filter(h => h.year === Number(year) && h.sector === sector && h.applies_to === 'all')
    .map(h => ({ ...shape(h), year_complete: yearComplete(year) })).sort((a, b) => a.start.localeCompare(b.start));
}

/** Every date of the calendar year that was a public holiday; for a year not complete yet, the days announced so far. */
export function daysOff(year, sector = 'private') {
  sectorOf(sector); knownYear(year);
  return [...OFF[sector].keys()].filter(day => day.startsWith(String(year) + '-')).sort();
}

/** The holiday key for that date ('eid_al_fitr', 'national_day', ...) or null. */
export function holidayOn(day, sector = 'private') {
  day = iso(day); sectorOf(sector);
  const hit = OFF[sector].get(day);
  if (!hit) { knownDay(day); return null; }
  return hit.holiday;
}

export function isHoliday(day, sector = 'private') {
  return holidayOn(day, sector) !== null;
}

/**
 * The weekly rest days in force on that date, as weekday names.
 * Federal government: Friday and Saturday until 31 December 2021, Saturday and Sunday from 1 January 2022
 * (Friday is a half day). Sharjah's own government: Friday to Sunday from 2022. The private sector's rest day
 * is set in each contract; the answer here is the common pattern, which follows the federal week.
 */
export function weekend(day, sector = 'private', emirate = '') {
  day = iso(day); sectorOf(sector);
  if (day < DATA.weekend_change) return ['Friday', 'Saturday'];
  if (sector === 'public' && String(emirate || '').trim().toLowerCase() === 'sharjah') return ['Friday', 'Saturday', 'Sunday'];
  return ['Saturday', 'Sunday'];
}

export function isWeekend(day, sector = 'private', emirate = '') {
  day = iso(day);
  return weekend(day, sector, emirate).includes(weekday(day));
}

/** True when the date is neither a weekly rest day nor an announced holiday. */
export function isWorkingDay(day, sector = 'private', emirate = '') {
  return !isWeekend(day, sector, emirate) && !isHoliday(day, sector);
}

/** Working days from first to last, both included. Throws NotAnnounced when the range runs past knownUntil(). */
export function workingDaysBetween(first, last, sector = 'private', emirate = '') {
  let count = 0;
  for (let day = iso(first), end = iso(last); day <= end; day = plus(day, 1)) count += isWorkingDay(day, sector, emirate) ? 1 : 0;
  return count;
}

/** Runs of days off in a row (holidays and weekends together) that hold a holiday and begin in that year. */
export function longWeekends(year, sector = 'private', atLeast = 3) {
  sectorOf(sector); knownYear(year);
  const out = [];
  let run = [];
  const last = plus(`${year}-12-31`, 10);
  for (let day = plus(`${year}-01-01`, -10); day <= last; day = plus(day, 1)) {
    const free = OFF[sector].has(day) || isWeekend(day, sector);
    if (free) run.push(day);
    if ((!free || day === last) && run.length) {
      const held = run.filter(x => OFF[sector].has(x));
      if (held.length && run.length >= atLeast && run[0].startsWith(String(year) + '-')) {
        const names = [];
        for (const x of held) if (!names.includes(OFF[sector].get(x).holiday)) names.push(OFF[sector].get(x).holiday);
        out.push({ start: run[0], end: run[run.length - 1], days: run.length, holidays: names });
      }
      run = [];
    }
  }
  return out;
}

/** The first announced holiday that starts on or after the date, or null when nothing later is announced. */
export function nextHoliday(day, sector = 'private') {
  day = iso(day); sectorOf(sector);
  const later = DATA.holidays.filter(h => h.sector === sector && h.applies_to === 'all' && h.start >= day)
    .sort((a, b) => a.start.localeCompare(b.start));
  return later.length ? shape(later[0]) : null;
}
