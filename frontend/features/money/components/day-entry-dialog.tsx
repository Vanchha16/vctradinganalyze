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
import { Textarea } from "@/components/ui/textarea";
import { useCreateMoneyDay, useUpdateMoneyDay } from "@/hooks/use-money-journal-actions";
import { toast } from "@/lib/toast";
import {
  moneyDaySchema,
  optionalAmount,
  requiredAmount,
  type MoneyDayFormValues,
} from "@/lib/validation/money-journal";
import { ApiError } from "@/services/api-client";
import type { MoneyDayResponse } from "@/services/types";

function todayIso(): string {
  return new Date().toISOString().slice(0, 10);
}

function defaultsFor(day: MoneyDayResponse | null): MoneyDayFormValues {
  return {
    entry_date: day?.entry_date ?? todayIso(),
    opening_balance: day?.opening_balance ?? "",
    deposit: day?.deposit ?? "",
    withdrawal: day?.withdrawal ?? "",
    closing_balance: day?.closing_balance ?? "",
    note: day?.note ?? "",
  };
}

/**
 * Record or edit one day's money (ADR-175).
 *
 * `day` with an `id` edits that row; `null` records a new day. A day
 * that exists only because it has trades (`id === null`) is passed in
 * too - its date pre-fills the form, and submitting creates the day row
 * that date was missing.
 */
export function DayEntryDialog({
  open,
  onOpenChange,
  day,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  day: MoneyDayResponse | null;
}) {
  const createDay = useCreateMoneyDay();
  const updateDay = useUpdateMoneyDay();
  const isEdit = day?.id != null;

  const form = useForm<MoneyDayFormValues>({
    resolver: zodResolver(moneyDaySchema),
    defaultValues: defaultsFor(day),
  });

  // The dialog stays mounted between openings, so the form has to be
  // re-seeded each time a different day is picked.
  useEffect(() => {
    if (open) form.reset(defaultsFor(day));
  }, [open, day, form]);

  async function onSubmit(values: MoneyDayFormValues) {
    const payload = {
      entry_date: values.entry_date,
      opening_balance: optionalAmount(values.opening_balance),
      deposit: requiredAmount(values.deposit),
      withdrawal: requiredAmount(values.withdrawal),
      closing_balance: optionalAmount(values.closing_balance),
      note: values.note.trim() === "" ? null : values.note.trim(),
    };

    try {
      if (isEdit && day?.id) {
        await updateDay.mutateAsync({ id: day.id, payload });
        toast.success("Day updated.");
      } else {
        await createDay.mutateAsync(payload);
        toast.success("Day recorded.");
      }
      onOpenChange(false);
    } catch (error) {
      // A 409 means that date is already in the book - the message the
      // backend sends names the date, so it is shown as-is.
      toast.error(error instanceof ApiError ? error.message : "Failed to save the day.");
    }
  }

  const isPending = createDay.isPending || updateDay.isPending;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle>{isEdit ? "Edit day" : "Note today's money"}</DialogTitle>
          <DialogDescription>
            Cash in and out, and what your account actually showed. Trades are added separately.
          </DialogDescription>
        </DialogHeader>
        <Form {...form}>
          <form onSubmit={form.handleSubmit(onSubmit)} className="flex flex-col gap-4">
            <FormField
              control={form.control}
              name="entry_date"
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
              name="opening_balance"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Starting balance ($)</FormLabel>
                  <FormControl>
                    <Input type="number" step="0.01" placeholder="e.g. 1000.00" {...field} />
                  </FormControl>
                  <FormDescription>
                    Only needed on your first day, or any day you want the running balance reset to
                    what the account really held that morning.
                  </FormDescription>
                  <FormMessage />
                </FormItem>
              )}
            />

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <FormField
                control={form.control}
                name="deposit"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Deposit ($)</FormLabel>
                    <FormControl>
                      <Input type="number" step="0.01" placeholder="0.00" {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="withdrawal"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Withdrawal ($)</FormLabel>
                    <FormControl>
                      <Input type="number" step="0.01" placeholder="0.00" {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
            </div>

            <FormField
              control={form.control}
              name="closing_balance"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Balance at end of day ($)</FormLabel>
                  <FormControl>
                    <Input type="number" step="0.01" placeholder="What your broker shows" {...field} />
                  </FormControl>
                  <FormDescription>
                    Copied from your terminal. If it disagrees with the calculated balance, the
                    journal shows the difference instead of hiding it.
                  </FormDescription>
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
                    <Textarea rows={3} placeholder="How the day went, what you'd do differently…" {...field} />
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
                {isPending ? "Saving…" : isEdit ? "Save changes" : "Record day"}
              </Button>
            </DialogFooter>
          </form>
        </Form>
      </DialogContent>
    </Dialog>
  );
}
