"use client";

import { useQuery } from "@tanstack/react-query";

import { getMoneyJournal } from "@/services/money-journal";

/** The journal for a date range (ADR-175). Omitting the range asks the
 * backend for its default window, the last 90 days. */
export function useMoneyJournal(range: { start_date?: string; end_date?: string }) {
  return useQuery({
    queryKey: ["money-journal", range.start_date ?? null, range.end_date ?? null],
    queryFn: () => getMoneyJournal(range),
  });
}
