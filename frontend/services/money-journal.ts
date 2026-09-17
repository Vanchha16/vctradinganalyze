import { apiDelete, apiGet, apiPost, apiPut } from "@/services/api-client";
import type {
  MoneyDayEntryResponse,
  MoneyDayUpsertRequest,
  MoneyJournalResponse,
  MoneyTradeResponse,
  MoneyTradeUpsertRequest,
} from "@/services/types";

/**
 * Thin wrappers over `/money*` (docs/04 "Money Journal", ADR-175) -
 * mirrors `services/watchlists.ts`'s shape, no business logic here.
 */

export function getMoneyJournal(range?: {
  start_date?: string;
  end_date?: string;
}): Promise<MoneyJournalResponse> {
  return apiGet<MoneyJournalResponse>("/money/journal", {
    start_date: range?.start_date,
    end_date: range?.end_date,
  });
}

export function createMoneyDay(payload: MoneyDayUpsertRequest): Promise<MoneyDayEntryResponse> {
  return apiPost<MoneyDayEntryResponse>("/money/days", payload);
}

export function updateMoneyDay(
  id: string,
  payload: MoneyDayUpsertRequest,
): Promise<MoneyDayEntryResponse> {
  return apiPut<MoneyDayEntryResponse>(`/money/days/${id}`, payload);
}

export function deleteMoneyDay(id: string): Promise<void> {
  return apiDelete<void>(`/money/days/${id}`);
}

export function createMoneyTrade(payload: MoneyTradeUpsertRequest): Promise<MoneyTradeResponse> {
  return apiPost<MoneyTradeResponse>("/money/trades", payload);
}

export function updateMoneyTrade(
  id: string,
  payload: MoneyTradeUpsertRequest,
): Promise<MoneyTradeResponse> {
  return apiPut<MoneyTradeResponse>(`/money/trades/${id}`, payload);
}

export function deleteMoneyTrade(id: string): Promise<void> {
  return apiDelete<void>(`/money/trades/${id}`);
}
