"use client";

import { Panel } from "@/components/shared/premium";
import { formatCurrency } from "@/lib/format";
import { cn } from "@/lib/utils";
import type { MoneyJournalResponse } from "@/services/types";

import { amount, formatJournalDate, formatSigned, moneyTone } from "./money-format";

function Stat({
  label,
  value,
  hint,
  tone,
}: {
  label: string;
  value: string;
  hint?: string;
  tone?: string;
}) {
  return (
    <Panel className="p-4">
      <p className="text-[11px] font-medium uppercase tracking-wide text-muted-foreground">{label}</p>
      <p className={cn("mt-1 text-xl font-semibold tabular-nums tracking-tight", tone)}>{value}</p>
      {hint ? <p className="mt-1 text-[11px] text-muted-foreground">{hint}</p> : null}
    </Panel>
  );
}

/**
 * The four numbers worth seeing before the detail (ADR-175).
 *
 * When the journal is unanchored - no starting balance recorded anywhere -
 * the headline is deliberately labelled a running total, not a balance.
 * The backend computes it from zero, and calling that "balance" would
 * present an arbitrary number as money in an account.
 */
export function MoneySummary({ journal }: { journal: MoneyJournalResponse }) {
  const { totals, anchored } = journal;
  const closing = amount(journal.closing_balance) ?? 0;
  const tradesPl = amount(totals.trades_pl) ?? 0;
  const net = tradesPl + (amount(totals.deposits) ?? 0) - (amount(totals.withdrawals) ?? 0);
  const settled = totals.wins + totals.losses;
  // When the anchor is a day inside this range - the usual case for a
  // first-ever entry - the range's own opening is zero, and printing
  // "started the period at $0.00" would read as a wiped account. Name the
  // anchor day instead.
  const anchorDay = journal.days.find((day) => day.opening_balance !== null);
  const winRate = settled > 0 ? Math.round((totals.wins / settled) * 100) : null;

  return (
    <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
      <Stat
        label={anchored ? "Balance now" : "Running total"}
        value={formatCurrency(closing)}
        hint={
          !anchored
            ? "No starting balance recorded yet - this counts movement only"
            : anchorDay
              ? `Anchored to ${formatCurrency(amount(anchorDay.opening_balance) ?? 0)} on ${formatJournalDate(anchorDay.entry_date)}`
              : `Started the period at ${formatCurrency(amount(journal.opening_balance) ?? 0)}`
        }
      />
      <Stat
        label="Trading P&L"
        value={formatSigned(tradesPl)}
        tone={moneyTone(tradesPl)}
        hint={`${totals.trades_recorded} trade${totals.trades_recorded === 1 ? "" : "s"} in ${totals.days_recorded} recorded day${totals.days_recorded === 1 ? "" : "s"}`}
      />
      <Stat
        label="Win rate"
        value={winRate === null ? "—" : `${winRate}%`}
        hint={
          settled === 0
            ? "No settled trades yet"
            : `${totals.wins}W / ${totals.losses}L${settled < 30 ? " - too few to read much into" : ""}`
        }
      />
      <Stat
        label="Net change"
        value={formatSigned(net)}
        tone={moneyTone(net)}
        hint={`Deposits ${formatCurrency(amount(totals.deposits) ?? 0)} · Withdrawals ${formatCurrency(amount(totals.withdrawals) ?? 0)}`}
      />
    </div>
  );
}
