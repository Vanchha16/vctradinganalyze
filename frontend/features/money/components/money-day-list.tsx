"use client";

import { Pencil, Plus, Trash2, TriangleAlert } from "lucide-react";

import { Panel, Tag } from "@/components/shared/premium";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { formatCurrency } from "@/lib/format";
import { cn } from "@/lib/utils";
import type { MoneyDayResponse, MoneyTradeResponse } from "@/services/types";

import { amount, formatJournalDate, formatSigned, moneyTone } from "./money-format";

function CashTag({ label, value }: { label: string; value: string }) {
  const parsed = amount(value) ?? 0;
  if (parsed === 0) return null;
  return (
    <Tag tone="info">
      {label} {formatCurrency(parsed)}
    </Tag>
  );
}

function TradeRow({
  trade,
  onEdit,
  onDelete,
}: {
  trade: MoneyTradeResponse;
  onEdit: () => void;
  onDelete: () => void;
}) {
  const pl = amount(trade.profit_loss) ?? 0;
  const risk = amount(trade.risk_amount);
  // R multiple only means something when both figures are present and
  // something was actually risked.
  const rMultiple = risk !== null && risk > 0 ? pl / risk : null;

  return (
    <div className="flex flex-wrap items-center gap-x-3 gap-y-1.5 border-t border-border/60 px-5 py-3">
      <Badge variant={trade.direction === "buy" ? "success" : "destructive"}>
        {trade.direction.toUpperCase()}
      </Badge>
      <span className="text-[13px] font-medium">{trade.symbol}</span>
      {trade.lot_size ? (
        <span className="text-xs text-muted-foreground">{Number(trade.lot_size)} lot</span>
      ) : null}
      {risk !== null ? (
        <span className="text-xs text-muted-foreground">risked {formatCurrency(risk)}</span>
      ) : null}
      {rMultiple !== null ? (
        <span className="text-xs text-muted-foreground">{rMultiple.toFixed(2)}R</span>
      ) : null}
      {trade.note ? (
        <span className="w-full text-xs text-muted-foreground sm:w-auto sm:flex-1 sm:truncate">
          {trade.note}
        </span>
      ) : null}
      <span className={cn("ml-auto text-[13px] font-semibold tabular-nums", moneyTone(pl))}>
        {formatSigned(pl)}
      </span>
      <Button variant="ghost" size="sm" aria-label="Edit trade" onClick={onEdit}>
        <Pencil className="size-3.5" />
      </Button>
      <Button variant="ghost" size="sm" aria-label="Delete trade" onClick={onDelete}>
        <Trash2 className="size-3.5" />
      </Button>
    </div>
  );
}

/**
 * The journal itself: one panel per day, newest first, with that day's
 * trades beneath it (ADR-175).
 *
 * `balance` is computed by the backend's read-time walk;
 * `closing_balance` is what the operator copied from their terminal.
 * Where the two disagree, the difference is shown rather than hidden -
 * that gap is usually a trade nobody wrote down.
 */
export function MoneyDayList({
  days,
  anchored,
  onEditDay,
  onDeleteDay,
  onAddTrade,
  onEditTrade,
  onDeleteTrade,
}: {
  days: MoneyDayResponse[];
  anchored: boolean;
  onEditDay: (day: MoneyDayResponse) => void;
  onDeleteDay: (day: MoneyDayResponse) => void;
  onAddTrade: (date: string) => void;
  onEditTrade: (trade: MoneyTradeResponse) => void;
  onDeleteTrade: (trade: MoneyTradeResponse) => void;
}) {
  // Newest first reads better for a journal; the backend returns the
  // range ascending because the balance walk has to run forward.
  const ordered = [...days].reverse();

  return (
    <div className="flex flex-col gap-3">
      {ordered.map((day) => {
        const net = amount(day.net_change) ?? 0;
        const variance = amount(day.variance);
        const hasVariance = variance !== null && Math.abs(variance) >= 0.01;

        return (
          <Panel key={day.entry_date}>
            <div className="flex flex-wrap items-center gap-x-3 gap-y-2 px-5 py-4">
              <div>
                <p className="text-[13px] font-semibold tracking-tight">
                  {formatJournalDate(day.entry_date)}
                </p>
                <p className="text-[11px] text-muted-foreground">
                  {day.trades.length === 0
                    ? "No trades"
                    : `${day.trades.length} trade${day.trades.length === 1 ? "" : "s"}`}
                </p>
              </div>

              {day.opening_balance ? (
                <Tag tone="brand">Start {formatCurrency(amount(day.opening_balance) ?? 0)}</Tag>
              ) : null}
              <CashTag label="Deposit" value={day.deposit} />
              <CashTag label="Withdrawal" value={day.withdrawal} />
              {day.id === null ? <Tag tone="muted">Day not noted</Tag> : null}

              <div className="ml-auto flex items-center gap-3">
                <div className="text-right">
                  <p className={cn("text-[13px] font-semibold tabular-nums", moneyTone(net))}>
                    {formatSigned(net)}
                  </p>
                  <p className="text-[11px] tabular-nums text-muted-foreground">
                    {anchored ? formatCurrency(amount(day.balance) ?? 0) : "running total"}
                  </p>
                </div>
                <Button
                  variant="ghost"
                  size="sm"
                  aria-label="Add trade to this day"
                  onClick={() => onAddTrade(day.entry_date)}
                >
                  <Plus className="size-4" />
                </Button>
                <Button
                  variant="ghost"
                  size="sm"
                  aria-label={day.id === null ? "Note this day" : "Edit day"}
                  onClick={() => onEditDay(day)}
                >
                  <Pencil className="size-3.5" />
                </Button>
                {day.id !== null ? (
                  <Button
                    variant="ghost"
                    size="sm"
                    aria-label="Delete day"
                    onClick={() => onDeleteDay(day)}
                  >
                    <Trash2 className="size-3.5" />
                  </Button>
                ) : null}
              </div>
            </div>

            {day.note ? (
              <p className="border-t border-border/60 px-5 py-3 text-xs text-muted-foreground">
                {day.note}
              </p>
            ) : null}

            {hasVariance ? (
              <p className="flex items-center gap-2 border-t border-border/60 bg-warn/5 px-5 py-3 text-xs text-warn">
                <TriangleAlert className="size-3.5 shrink-0" />
                Your broker showed {formatCurrency(amount(day.closing_balance) ?? 0)}, the book says{" "}
                {formatCurrency(amount(day.balance) ?? 0)} - {formatSigned(variance)} unaccounted
                for.
              </p>
            ) : null}

            {day.trades.map((trade) => (
              <TradeRow
                key={trade.id}
                trade={trade}
                onEdit={() => onEditTrade(trade)}
                onDelete={() => onDeleteTrade(trade)}
              />
            ))}
          </Panel>
        );
      })}
    </div>
  );
}
