import { z } from "zod";

/**
 * Money journal form schemas (ADR-175). The backend
 * (`MoneyDayUpsertRequest` / `MoneyTradeUpsertRequest`) remains the
 * source of truth; this is UX convenience only, mirroring
 * `lib/validation/watchlists.ts`'s shape.
 *
 * Every amount is held as a string all the way to the API, never a
 * number: the column is `Numeric(20, 2)` and a float round-trip is how
 * a ledger quietly loses a cent. An empty string means "not recorded"
 * and is sent as null.
 */

const ISO_DATE = /^\d{4}-\d{2}-\d{2}$/;

const dateField = z.string().regex(ISO_DATE, "Pick a date.");

/** A required amount. Signed - a loss is typed with a minus sign. */
const signedAmount = z
  .string()
  .min(1, "Enter an amount.")
  .refine((value) => Number.isFinite(Number(value)), "Enter a number, e.g. -75.50");

/** An optional amount that may not be negative: the direction lives in
 * the field's name (deposit vs withdrawal), not in the sign. */
const optionalPositiveAmount = z
  .string()
  .refine((value) => value === "" || Number.isFinite(Number(value)), "Enter a number.")
  .refine((value) => value === "" || Number(value) >= 0, "Cannot be negative.");

export const moneyDaySchema = z.object({
  entry_date: dateField,
  opening_balance: optionalPositiveAmount,
  deposit: optionalPositiveAmount,
  withdrawal: optionalPositiveAmount,
  closing_balance: optionalPositiveAmount,
  note: z.string().max(500, "Note must be 500 characters or fewer."),
});

export const moneyTradeSchema = z.object({
  trade_date: dateField,
  symbol: z.string().min(1, "Symbol is required.").max(32),
  direction: z.enum(["buy", "sell"]),
  lot_size: optionalPositiveAmount,
  risk_amount: optionalPositiveAmount,
  profit_loss: signedAmount,
  note: z.string().max(500, "Note must be 500 characters or fewer."),
});

export type MoneyDayFormValues = z.infer<typeof moneyDaySchema>;
export type MoneyTradeFormValues = z.infer<typeof moneyTradeSchema>;

/** "" means the operator did not record this figure, which is different
 * from recording a zero - so it goes to the API as null, not "0". */
export function optionalAmount(value: string): string | null {
  return value.trim() === "" ? null : value.trim();
}

/** A blank deposit or withdrawal *is* zero: nothing moved that day. */
export function requiredAmount(value: string): string {
  return value.trim() === "" ? "0" : value.trim();
}
