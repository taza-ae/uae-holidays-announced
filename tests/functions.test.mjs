// node --test tests/functions.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import * as uae from '../js/index.js';

test('holidays of a year, by sector', () => {
  const pub = Object.fromEntries(uae.holidays(2026, 'public').map(h => [h.holiday, [h.start, h.end]]));
  assert.deepEqual(pub.eid_al_fitr, ['2026-03-19', '2026-03-22']);
  assert.deepEqual(pub.national_day, ['2026-12-02', '2026-12-04']);
  const pri = Object.fromEntries(uae.holidays(2026).map(h => [h.holiday, h.end]));
  assert.equal(pri.national_day, '2026-12-03');
  assert.ok(uae.holidays(2026).every(h => h.source.startsWith('https://')));
});

test('a day off in one sector and a working day in the other', () => {
  assert.equal(uae.isHoliday('2026-12-04', 'public'), true);
  assert.equal(uae.isHoliday('2026-12-04', 'private'), false);
  assert.equal(uae.isHoliday(new Date(Date.UTC(2023, 8, 29))), true);
  assert.equal(uae.isHoliday('2023-09-27'), false);
  assert.equal(uae.holidayOn('2022-12-01'), 'commemoration_day');
  assert.equal(uae.isHoliday('2023-12-01'), false);
});

test('the weekend before and after 1 January 2022', () => {
  assert.deepEqual(uae.weekend('2021-12-31'), ['Friday', 'Saturday']);
  assert.deepEqual(uae.weekend('2022-01-01', 'public'), ['Saturday', 'Sunday']);
  assert.deepEqual(uae.weekend('2024-03-01', 'public', 'Sharjah'), ['Friday', 'Saturday', 'Sunday']);
  assert.equal(uae.isWorkingDay('2022-01-07'), true);
  assert.equal(uae.isWorkingDay('2021-12-24'), false);
});

test('working days and long weekends', () => {
  assert.equal(uae.workingDaysBetween('2026-03-16', '2026-03-27', 'private'), 8);
  assert.equal(uae.workingDaysBetween('2026-05-25', '2026-05-29', 'public'), 0);
  const runs = uae.longWeekends(2026, 'public');
  assert.ok(runs.some(r => r.start === '2026-05-23' && r.end === '2026-05-31' && r.days === 9));
  assert.equal(uae.nextHoliday('2026-12-05').start, '2027-01-01');
  assert.equal(uae.nextHoliday('2099-01-01'), null);
});

test('across the turn of the year', () => {
  assert.equal(uae.workingDaysBetween('2026-12-28', '2027-01-08'), 9);
  const next = uae.holidays(2027);
  assert.equal(next[0].start, '2027-01-01');
  assert.equal(next[0].year_complete, uae.yearComplete(2027));
  assert.equal(uae.yearComplete(2026), true);
  assert.ok(uae.knownUntil() >= '2027-01-08');
});

test('no guessing outside the announced years', () => {
  assert.throws(() => uae.holidays(2031), uae.NotAnnounced);
  assert.throws(() => uae.isHoliday('2016-05-05'), uae.NotAnnounced);
  assert.throws(() => uae.isHoliday('2027-06-06'), uae.NotAnnounced);
  assert.equal(uae.isHoliday('2027-01-01'), true);
  assert.throws(() => uae.holidays(2024, 'schools'), RangeError);
  assert.throws(() => uae.isHoliday('yesterday'), RangeError);
});
