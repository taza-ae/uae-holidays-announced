// UAE public holidays as they were announced, for the federal government and the private sector.

/** 'public' is the federal government; emirate governments, schools and banks announce for themselves. */
export type Sector = 'public' | 'private';

/** 'YYYY-MM-DD', or a Date read by its UTC day. */
export type DateInput = string | Date;

export type HolidayKey =
  | 'new_year' | 'isra_miraj' | 'eid_al_fitr' | 'eid_al_adha' | 'islamic_new_year' | 'mawlid'
  | 'commemoration_day' | 'national_day' | 'mourning';

export type Weekday = 'Sunday' | 'Monday' | 'Tuesday' | 'Wednesday' | 'Thursday' | 'Friday' | 'Saturday';

export interface Holiday {
  holiday: HolidayKey;
  name: string;
  name_ar: string;
  /** First and last day of the holiday, 'YYYY-MM-DD'. */
  start: string;
  end: string;
  days: number;
  /** The date of the announcement, 'YYYY-MM-DD'. */
  announced_on: string;
  /** The page the dates come from. */
  source: string;
  /** 'press' when that page is a newspaper's report of the announcement. */
  source_type: 'official' | 'press';
}

export interface HolidayOfYear extends Holiday {
  /** false while the later holidays of that year are still to be announced: the list is only its beginning. */
  year_complete: boolean;
}

export interface LongWeekend {
  start: string;
  end: string;
  days: number;
  holidays: HolidayKey[];
}

/** Thrown for a date or a year that has not been announced. Nothing is predicted. */
export class NotAnnounced extends Error {
  constructor(message: string);
}

export const SECTORS: Sector[];

/** The years for which every holiday has been announced. */
export function years(): number[];
/** True when every holiday of the year has been announced. */
export function yearComplete(year: number | string): boolean;
/** The last date ('YYYY-MM-DD') for which the functions answer. */
export function knownUntil(): string;
/** The holidays of a year as announced, in date order. The sector is 'private' unless you say otherwise. */
export function holidays(year: number | string, sector?: Sector): HolidayOfYear[];
/** Every date of the calendar year that was a public holiday. */
export function daysOff(year: number | string, sector?: Sector): string[];
/** The holiday key for that date, or null. */
export function holidayOn(day: DateInput, sector?: Sector): HolidayKey | null;
export function isHoliday(day: DateInput, sector?: Sector): boolean;
/** The weekly rest days in force on that date. */
export function weekend(day: DateInput, sector?: Sector, emirate?: string): Weekday[];
export function isWeekend(day: DateInput, sector?: Sector, emirate?: string): boolean;
export function isWorkingDay(day: DateInput, sector?: Sector, emirate?: string): boolean;
/** Working days from first to last, both included. */
export function workingDaysBetween(first: DateInput, last: DateInput, sector?: Sector, emirate?: string): number;
/** Runs of days off in a row that hold a holiday and begin in that year. */
export function longWeekends(year: number | string, sector?: Sector, atLeast?: number): LongWeekend[];
/** The first announced holiday that starts on or after the date, or null. */
export function nextHoliday(day: DateInput, sector?: Sector): Holiday | null;
