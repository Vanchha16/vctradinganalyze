"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useEffect } from "react";
import { useForm } from "react-hook-form";

import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Form, FormControl, FormDescription, FormField, FormItem, FormLabel, FormMessage } from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { useCreateMoneyTrade, useUpdateMoneyTrade } from "@/hooks/use-money-journal-actions";
import { toast } from "@/lib/toast";
import {
  moneyTradeSchema,
  optionalAmount,
  type MoneyTradeFormValues,
} from "@/lib/validation/money-journal";
import { ApiError } from "@/services/api-client";
import type { MoneyTradeResponse } from "@/services/types";

/** XAUUSD is the only active asset (docs/41, current project scope), so
 * it is the default rather than a hardcoded restriction - the field
 * stays free text for anything else the operator trades by hand. */
const DEFAULT_SYMBOL = "XAUUSD";

function todayIso(): string {
  return new Date().toISOString().slice(0, 10);
}

function defaultsFor(trade: MoneyTradeResponse | null, date: string | null): MoneyTradeFormValues {
  return {
    trade_date: trade?.trade_date ?? date ?? todayIso(),
    symbol: trade?.symbol ?? DEFAULT_SYMBOL,
    direction: trade?.direction ?? "buy",
    lot_size: trade?.lot_size ?? "",
    risk_amount: trade?.risk_amount ?? "",
    profit_loss: trade?.profit_loss ?? "",
    note: trade?.note ?? "",
  };
}

/**
 * Record or edit one trade (ADR-175). `trade` edits; `null` adds a new
 * one, pre-filled with `date` when the operator added it from a
 * particular day's row.
 */
export function TradeEntryDialog({
  open,
  onOpenChange,
  trade,
  date,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  trade: MoneyTradeResponse | null;
  date?: string | null;
}) {
  const createTrade = useCreateMoneyTrade();
  const updateTrade = useUpdateMoneyTrade();
  const isEdit = trade != null;

  const form = useForm<MoneyTradeFormValues>({
    resolver: zodResolver(moneyTradeSchema),
    defaultValues: defaultsFor(trade, date ?? null),
  });

  useEffect(() => {
    if (open) form.reset(defaultsFor(trade, date ?? null));
  }, [open, trade, date, form]);

  async function onSubmit(values: MoneyTradeFormValues) {
    const payload = {
      trade_date: values.trade_date,
      symbol: values.symbol.trim().toUpperCase(),
      direction: values.direction,
      lot_size: optionalAmount(values.lot_size),
      risk_amount: optionalAmount(values.risk_amount),
      profit_loss: values.profit_loss.trim(),
      note: values.note.trim() === "" ? null : values.note.trim(),
    };

    try {
      if (isEdit) {
        await updateTrade.mutateAsync({ id: trade.id, payload });
        toast.success("Trade updated.");
      } else {
        await createTrade.mutateAsync(payload);
        toast.success("Trade added.");
      }
      onOpenChange(false);
    } catch (error) {
      toast.error(error instanceof ApiError ? error.message : "Failed to save the trade.");
    }
  }

  const isPending = createTrade.isPending || updateTrade.isPending;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle>{isEdit ? "Edit trade" : "Add a trade"}</DialogTitle>
          <DialogDescription>
            What this trade did to your money. Trades taken outside the platform belong here too.
          </DialogDescription>
        </DialogHeader>
        <Form {...form}>
          <form onSubmit={form.handleSubmit(onSubmit)} className="flex flex-col gap-4">
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <FormField
                control={form.control}
                name="trade_date"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Date</FormLabel>
                    <FormControl>
                      <Input type="date" {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="symbol"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Symbol</FormLabel>
                    <FormControl>
                      <Input placeholder={DEFAULT_SYMBOL} {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <FormField
                control={form.control}
                name="direction"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Direction</FormLabel>
                    <Select value={field.value} onValueChange={field.onChange}>
                      <FormControl>
                        <SelectTrigger>
                          <SelectValue />
                        </SelectTrigger>
                      </FormControl>
                      <SelectContent>
                        <SelectItem value="buy">Buy</SelectItem>
                        <SelectItem value="sell">Sell</SelectItem>
                      </SelectContent>
                    </Select>
                    <FormMessage />
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="lot_size"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Lot size</FormLabel>
                    <FormControl>
                      <Input type="number" step="0.01" placeholder="e.g. 0.01" {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
            </div>

            <FormField
              control={form.control}
              name="profit_loss"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Result ($)</FormLabel>
                  <FormControl>
                    <Input type="number" step="0.01" placeholder="e.g. 42.50 or -18.00" {...field} />
                  </FormControl>
                  <FormDescription>A loss is typed with a minus sign.</FormDescription>
                  <FormMessage />
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="risk_amount"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Risked ($)</FormLabel>
                  <FormControl>
                    <Input type="number" step="0.01" placeholder="What you stood to lose" {...field} />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="note"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Note</FormLabel>
                  <FormControl>
                    <Textarea rows={2} placeholder="Setup, mistake, anything worth remembering…" {...field} />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />

            <DialogFooter>
              <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
                Cancel
              </Button>
              <Button type="submit" disabled={isPending}>
                {isPending ? "Saving…" : isEdit ? "Save changes" : "Add trade"}
              </Button>
            </DialogFooter>
          </form>
        </Form>
      </DialogContent>
    </Dialog>
  );
}
