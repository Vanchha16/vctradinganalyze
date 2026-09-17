"use client";

import { Plus, Wallet } from "lucide-react";
import { useState } from "react";

import { EmptyState } from "@/components/shared/empty-state";
import { PageHeader } from "@/components/shared/page-header";
import { Panel } from "@/components/shared/premium";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { ErrorCard } from "@/features/dashboard/components/error-card";
import { PageContainer } from "@/features/dashboard/components/page-container";
import { ConfirmActionDialog } from "@/features/admin/components/confirm-action-dialog";
import { DayEntryDialog } from "@/features/money/components/day-entry-dialog";
import { MoneyDayList } from "@/features/money/components/money-day-list";
import { MoneySummary } from "@/features/money/components/money-summary";
import { TradeEntryDialog } from "@/features/money/components/trade-entry-dialog";
import { useDeleteMoneyDay, useDeleteMoneyTrade } from "@/hooks/use-money-journal-actions";
import { useMoneyJournal } from "@/hooks/use-money-journal";
import { toast } from "@/lib/toast";
import { ApiError } from "@/services/api-client";
import type { MoneyDayResponse, MoneyTradeResponse } from "@/services/types";

/**
 * Money Management (ADR-175) - the operator's own record of what their
 * money did, one row per day plus the trades behind it.
 *
 * Nothing here is generated: no signal, engine or EA report writes to
 * this page. It disagrees with the broker whenever a day goes unrecorded,
 * and the per-day variance line is what makes that visible.
 */
export default function MoneyManagementPage() {
  const [dayDialogOpen, setDayDialogOpen] = useState(false);
  const [editingDay, setEditingDay] = useState<MoneyDayResponse | null>(null);
  const [tradeDialogOpen, setTradeDialogOpen] = useState(false);
  const [editingTrade, setEditingTrade] = useState<MoneyTradeResponse | null>(null);
  const [tradeDate, setTradeDate] = useState<string | null>(null);
  const [dayPendingDelete, setDayPendingDelete] = useState<MoneyDayResponse | null>(null);
  const [tradePendingDelete, setTradePendingDelete] = useState<MoneyTradeResponse | null>(null);

  // No range params: the backend's default window (last 90 days) is the
  // one this page asks for.
  const journalQuery = useMoneyJournal({});
  const deleteDay = useDeleteMoneyDay();
  const deleteTrade = useDeleteMoneyTrade();

  function openNewDay() {
    setEditingDay(null);
    setDayDialogOpen(true);
  }

  function openNewTrade(date: string | null) {
    setEditingTrade(null);
    setTradeDate(date);
    setTradeDialogOpen(true);
  }

  async function confirmDeleteDay() {
    if (!dayPendingDelete?.id) return;
    try {
      await deleteDay.mutateAsync(dayPendingDelete.id);
      toast.success("Day removed. Its trades were kept.");
      setDayPendingDelete(null);
    } catch (error) {
      toast.error(error instanceof ApiError ? error.message : "Failed to remove the day.");
    }
  }

  async function confirmDeleteTrade() {
    if (!tradePendingDelete) return;
    try {
      await deleteTrade.mutateAsync(tradePendingDelete.id);
      toast.success("Trade removed.");
      setTradePendingDelete(null);
    } catch (error) {
      toast.error(error instanceof ApiError ? error.message : "Failed to remove the trade.");
    }
  }

  const journal = journalQuery.data;

  return (
    <div>
      <PageContainer>
        <PageHeader
          title="Money Management"
          description="Note your money every day - what went in, what came out, and what each trade did to it."
        />

        <div className="mb-4 flex flex-wrap gap-2">
          <Button onClick={openNewDay}>
            <Plus className="mr-1.5 size-4" />
            Note a day
          </Button>
          <Button variant="outline" onClick={() => openNewTrade(null)}>
            <Plus className="mr-1.5 size-4" />
            Add a trade
          </Button>
        </div>

        {journalQuery.isLoading ? (
          <Skeleton className="h-96 w-full" />
        ) : journalQuery.isError ? (
          <ErrorCard error={journalQuery.error} onRetry={() => journalQuery.refetch()} />
        ) : journal && journal.days.length > 0 ? (
          <div className="flex flex-col gap-4">
            <MoneySummary journal={journal} />
            <MoneyDayList
              days={journal.days}
              anchored={journal.anchored}
              onEditDay={(day) => {
                setEditingDay(day);
                setDayDialogOpen(true);
              }}
              onDeleteDay={setDayPendingDelete}
              onAddTrade={openNewTrade}
              onEditTrade={(trade) => {
                setEditingTrade(trade);
                setTradeDate(null);
                setTradeDialogOpen(true);
              }}
              onDeleteTrade={setTradePendingDelete}
            />
          </div>
        ) : (
          <Panel>
            <EmptyState
              icon={Wallet}
              title="Nothing noted yet"
              description="Start with today: record your account's starting balance, then add each trade as you close it."
            />
          </Panel>
        )}
      </PageContainer>

      <DayEntryDialog open={dayDialogOpen} onOpenChange={setDayDialogOpen} day={editingDay} />
      <TradeEntryDialog
        open={tradeDialogOpen}
        onOpenChange={setTradeDialogOpen}
        trade={editingTrade}
        date={tradeDate}
      />
      <ConfirmActionDialog
        open={dayPendingDelete !== null}
        onOpenChange={(open) => !open && setDayPendingDelete(null)}
        title="Remove this day?"
        description="The day's note, deposit and withdrawal are deleted. Trades logged on that date are kept."
        actionLabel="Remove day"
        variant="destructive"
        onConfirm={() => void confirmDeleteDay()}
        isPending={deleteDay.isPending}
      />
      <ConfirmActionDialog
        open={tradePendingDelete !== null}
        onOpenChange={(open) => !open && setTradePendingDelete(null)}
        title="Remove this trade?"
        description="Every balance after this date is recalculated without it."
        actionLabel="Remove trade"
        variant="destructive"
        onConfirm={() => void confirmDeleteTrade()}
        isPending={deleteTrade.isPending}
      />
    </div>
  );
}
