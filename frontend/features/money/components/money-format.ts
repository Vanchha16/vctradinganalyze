import { formatCurrency } from "@/lib/format";

/**
 * Display helpers for the money journal (ADR-175).
 *
 * Amounts cross the wire as strings (`Numeric(20, 2)` serialised by
 * Pydantic), so display is the one place they become numbers.
 */

export function amount(value: string | null): number | null {
  if (value === null) return null;
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : null;
}

export function moneyTone(value: number | null | undefined): string {
  if (value === null || value === undefined || value === 0) return "text-foreground";
  return value > 0 ? "text-bull" : "text-bear";
}

/** A signed figure reads as a change, so the sign is kept. */
export function formatSigned(value: number | null): string {
  if (value === null) return "—";
  const formatted = formatCurrency(Math.abs(value));
  if (value === 0) return formatted;
  return `${value > 0 ? "+" : "−"}${formatted}`;
}

const MONTHS = [
  "Jan",
  "Feb",
  "Mar",
  "Apr",
  "May",
  "Jun",
  "Jul",
  "Aug",
  "Sep",
  "Oct",
  "Nov",
  "Dec",
];

/**
 * Formats a `YYYY-MM-DD` the operator typed, without going through
 * `Date`.
 *
 * `lib/format.ts`'s `formatDate` is for timestamps: it parses with
 * `new Date(value)`, which reads a date-only string as UTC midnight and
 * then renders it in the viewer's timezone - so "2026-09-01" displays as
 * 31 Aug anywhere west of UTC. These are calendar dates, not instants,
 * and a money journal that shows a trade on the wrong day is worse than
 * useless. Parsed from the string directly for that reason (BACKLOG §"7D-B
 * timezone display bug" is the same class of problem).
 */
export function formatJournalDate(iso: string): string {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso);
  if (!match) return iso;
  const [, year, month, day] = match;
  return `${Number(day)} ${MONTHS[Number(month) - 1]} ${year}`;
}
