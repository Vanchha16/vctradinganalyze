"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";

import {
  createMoneyDay,
  createMoneyTrade,
  deleteMoneyDay,
  deleteMoneyTrade,
  updateMoneyDay,
  updateMoneyTrade,
} from "@/services/money-journal";
import type { MoneyDayUpsertRequest, MoneyTradeUpsertRequest } from "@/services/types";

/**
 * One mutation hook per journal action, mirroring
 * `use-watchlist-actions.ts`'s shape (ADR-175).
 *
 * Every mutation invalidates the whole `money-journal` key rather than
 * patching the cache: balances are computed at read time, so a single
 * edited row moves every figure after it, and a surgical cache update
 * would leave the later days quietly wrong.
 */
function useJournalMutation<TArgs>(mutationFn: (args: TArgs) => Promise<unknown>) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn,
    onSuccess: () => void queryClient.invalidateQueries({ queryKey: ["money-journal"] }),
  });
}

export function useCreateMoneyDay() {
  return useJournalMutation((payload: MoneyDayUpsertRequest) => createMoneyDay(payload));
}

export function useUpdateMoneyDay() {
  return useJournalMutation(({ id, payload }: { id: string; payload: MoneyDayUpsertRequest }) =>
    updateMoneyDay(id, payload),
  );
}

export function useDeleteMoneyDay() {
  return useJournalMutation((id: string) => deleteMoneyDay(id));
}

export function useCreateMoneyTrade() {
  return useJournalMutation((payload: MoneyTradeUpsertRequest) => createMoneyTrade(payload));
}

export function useUpdateMoneyTrade() {
  return useJournalMutation(({ id, payload }: { id: string; payload: MoneyTradeUpsertRequest }) =>
    updateMoneyTrade(id, payload),
  );
}

export function useDeleteMoneyTrade() {
  return useJournalMutation((id: string) => deleteMoneyTrade(id));
}
