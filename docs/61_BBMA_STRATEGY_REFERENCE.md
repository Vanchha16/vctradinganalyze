# BBMA Strategy Reference

Version: 1.0
Status: Reference. §8.1 records what is implemented; §9 states the implemented rules exactly (bbma-v1); §10 lists the open questions.

Source material supplied by the operator (2026-09-09):

- `BBMA Trading Strategy .pdf` — the original BBMA technique manual (English,
  translated from Malay; the most precise of the four)
- `BBMA + Advance model.pdf` / `BBMA Teaching Webinar.pdf` — Khmer training
  decks by Keo Pidor, approved by TRADER007KH
- `SIGNALS AND SETUP.pdf` — the seven named multi-timeframe setups

BBMA ("Bollinger Bands + Moving Average") was created by **Oma Ally**
(Malaysia, ~2007, published ~2010). It is a **deterministic, rule-based**
system: every term below is defined by the position of price and moving
averages relative to Bollinger Bands. That is the important property for
this project — unlike `AIOrchestratorEngine`, it has a portable formula.

---

# 1. Indicator Set

All are standard MT4/MT5 indicators. Exact settings matter.

| Name | Type | Period | Apply to | Notes |
|---|---|---|---|---|
| Top BB / Mid BB / Low BB | Bollinger Bands | 20 | Close | Deviation 2, shift 0. **Mid BB = SMA(20)** |
| EMA 50 | Exponential MA | 50 | Close | "Trend major" |
| MA5H | Linear Weighted MA | 5 | **High** | |
| MA10H | Linear Weighted MA | 10 | **High** | |
| MA5L | Linear Weighted MA | 5 | **Low** | |
| MA10L | Linear Weighted MA | 10 | **Low** | See discrepancy §7.1 |

"MA5/10 High" and "MA5/10 Low" are used throughout as *bands* — the pair
of lines, not one line. Entries happen **at** those bands.

---

# 2. The Two Basic Laws

Everything in BBMA derives from two rules and their violations:

1. **A moving average may not be outside the Bollinger Band.**
   When MA5 leaves the BB → **Extreme**.
   (When MA10 also leaves → *Extreme Magic*, a stronger reversal signal.)

2. **A candle may not close outside the Bollinger Band.**
   When it does, the meaning depends on BB shape:
   - BB **expanding / vertical** → **Momentum** (continuation)
   - BB **flat / horizontal** → **reversal** (price returns, at least to Mid BB)

Entry-side rule (§3 of the manual's Basic Law):

> **Buy only at MA5/10 Low. Sell only at MA5/10 High.**

## 2.1 Mid BB

> *"As long as none of the candle passes the Mid BB, there won't be any
> movement to the new direction."* — Oma Ally

Mid BB is the divider between the buy zone (Mid→Top) and the sell zone
(Mid→Low), and doubles as the trend guide (pointing up / down / flat).

## 2.2 EMA 50 (trend major)

- Candles above EMA50 → uptrend bias (buy)
- Candles below EMA50 → downtrend bias (sell)
- Flat → sideways, no flow
- An Extreme *against* the trend major is a **weak Extreme**
- EMA50 works properly from **D1 minimum**; H4 does not carry trend major
- If D1 says buy and H4 says sell, **follow D1**

---

# 3. The Setups

## 3.1 Extreme

The early signal that a move is ending. **A signal, not yet a setup.**

Definition:
- **Extreme SELL** — MA5H (and price) leaves the **Top** BB
- **Extreme BUY** — MA5L (and price) leaves the **Low** BB

Validation sequence (all three required):
1. MA5 leaves the BB
2. **CS Reverse** — a candle that stops the move (this is the highest-volume
   candle; mark its body)
3. **CS Retest** — price returns to the marked level. **This is the entry.**

The Khmer deck states the same as: *3 candles break >> Reverse >> Retest.*

**TP is mandatory ("TP Wajib") at MA5/MA10, at most Mid BB — no compromise.**

## 3.2 TPW (TP Wajib)

The obligatory take-profit that follows every Extreme. Deck definition:
after the Extreme, price returns to touch Re-entry **without** breaking
Mid BB.

## 3.3 MHV — Market Hilang Volume (market *loses* volume)

Occurs **after** an Extreme. Known shape: double top / double bottom.

Validation (all required):
1. Candle **fails** to close outside Top/Low BB — a wick may exceed it, the
   close may not
2. **CS Reverse**, which does **not** pass MA5/10 or Mid BB
3. **CS Retest** — the entry
4. Must occur after an Extreme

**Cancelled** the moment price does close outside the Top/Low BB.

TP: Low BB (for a sell) / Top BB (for a buy) — the manual calls this
"negotiable", unlike Extreme's mandatory TP. If the next candle closes
*outside* the BB there is momentum: hold. If it closes *inside*: close.

## 3.4 Candle Arah (direction candle)

Appears after MHV. Two grades:

| Grade | Condition | Meaning |
|---|---|---|
| **CS arah kukuh** (strong) | closes past MA5/MA10 **and** past Mid BB | direction confirmed |
| **CS arah tak kukuh** (weak) | closes past MA5/MA10 only | not yet confirmed |

## 3.5 Re-entry — the primary entry

> *"Re entry is the best entry, because of the confirmation at strong direction."*

- Placed at **MA5/MA10** — Low band for buys, High band for sells
- The candle **must not close past** MA5/MA10 (that would be CSK, §3.7)
- **Strongest** at the confluence of MA5, MA10 and Mid BB (add MA50 → "no compromise")
- **Every direction or momentum must be followed by a re-entry**
- Sideways/ranging *creates* re-entry
- At a MA5/MA10/MidBB confluence, expect **minimum 3 candles** of movement on
  that timeframe (H1 → 3 hours; H4 → 12 hours) — during which smaller
  timeframes should give their own entries
- **Never enter on the first candle** — wait for it to confirm (close below
  MA5/MA10), enter on the second
- Do **not** enter near a CS Arah

## 3.6 Momentum / CSM

**CSM** = candle closing outside a band:
- **CSM Buy** — closes outside **Top** BB
- **CSM Sell** — closes outside **Low** BB

After a CSM, wait for the pullback to Re-entry; take the *first* level that
touches and closes Reject/bullish (buy) or Reject/bearish (sell), then look
for the next.

Sequence law: **Direction → Re-entry → Momentum → Re-entry → …**
- Direction, re-entry, **no** momentum → close; market will reverse
- Direction, **no** re-entry → allowed to hold and wait for one

## 3.7 CSAK / CSD and CSK

- **CSAK** — any candle that **breaks Mid BB**
  - closes **above** Mid BB → **CSAK Buy** → buy at MA5/10 **Low**, above Mid BB
  - closes **below** Mid BB → **CSAK Sell** → sell at MA5/10 **High**, below Mid BB
- **CSK** — a candle that breaks **outside MA5/10 High/Low**

## 3.8 ZZL (Zone Zero Loss)

From `SIGNALS AND SETUP.pdf`: **all MAs above Mid BB, and Mid BB above
EMA 50** (bullish case; invert for bearish).

---

# 4. The Cycle

The canonical order — the manual insists BBMA is applied **in this order**
and that you must never invent a setup out of sequence:

```
Extreme → TP Wajib → MHV → Candle Arah → Re-entry → Momentum → Re-entry → …
```

The manual calls the repetition the *"forex mainframe"* — the same pattern
replays on smaller timeframes inside each leg of a larger one.

---

# 5. Multi-Timeframe

Three timeframes are read together: **TF1 (direction) → TF2 (setup) →
TF3 (entry)**.

| Style | TF1 | TF2 | TF3 |
|---|---|---|---|
| Swing / Position | MN | W1 | D1 |
| Intraday | H4 | H1 | M15 |
| Scalping | H1 | M15 | M5 |
| Extreme Scalping | M15 | M5 | M1 |

The code table (R = Re-entry, E = Extreme, M = MHV, EE = double Extreme):

```
TF1   R   R   R   R
TF2   E   R   E   M
TF3   M   E   E   EE
```

## 5.1 The seven named setups

From `SIGNALS AND SETUP.pdf`:

1. **RRE** — Re-entry → Re-entry → Extreme
2. **REE** — Re-entry → Extreme → Extreme
3. **REM** — Re-entry → Extreme → MHV
4. **Conservative** — Re-entry → Reject EMA50 → Re-entry
5. **Diamond** — ZZL → Rejected EMA50 → Re-entry
6. **Full Setup** — single timeframe
7. **RZZL** — Re-entry + ZZL

## 5.2 Cheat-sheet rows

| # | TF1 | TF2 | TF3 |
|---|---|---|---|
| **#1** | Re-entry | Extreme (MA50 + MA5 H/L + top/low/mid BB) | MHV, MA5/10 cross, full structure |
| **#2** | NO CSM | Extreme at Top/Low (MA5 + BB) | MHV, MA5/10 cross |
| **#3** | MHV | Extreme at Top/Low (MA5 + BB) | MHV, MA5/10 cross |

## 5.3 TF promotion (when TF2 becomes TF1)

| TF1 shows | then TF2 gives |
|---|---|
| CSK breaks hard but not out of MA5/10 | Re-entry |
| Retest candle in progress | MHV → CSAK → Re-entry |
| Candle not breaking MA5/10 high/low | depends on Extreme NO CSM on TF2 |

---

# 6. Trade Management

## 6.1 Holding with the flow

Stay in / add: `CSAK >> Re-entry`, `CSM >> Re-entry`.

Exit when **any** of:
- MA5/10 cross over
- MA5/10 leave Low/Top BB and a reverse candle closes
- TF1's own target is reached (its Re-entry, or Top/Low BB)

## 6.2 Take profit by setup

| Setup | TP |
|---|---|
| Extreme | **Mandatory** — MA5/MA10, at most Mid BB |
| MHV | Low BB (sell) / Top BB (buy) — negotiable |
| Re-entry (#1 deck) | TP1 at MA5/10 opposite band, TP2 at Top/Low BB |

## 6.3 Session windows (local time; +1h during DST)

Morning 04:00–05:00 and 08:00–09:00 · Afternoon 12:00–13:00 ·
Evening 16:00–17:00 · Night 20:00–21:00 and 00:00–01:00.

## 6.4 Scalping — 3-minute entry on the hourly candle turn

- Watch the new H1 candle between **XX:00–XX:30**; if no confirmation by
  **XX:50**, wait for the next hourly candle
- H1 green → wait for **Re-entry buy on M3**, once MA5/10 H/L first exit the
  Low BB or sit above MA50
- H1 red → **Re-entry sell on M3**, from Top BB or below MA50
- **Do not enter while MAs are crossing/choppy** — likely sideways

## 6.5 Scalping — CSK on M5 into the M15 candle change

1. M15 changes candle **×2** at Top/Low BB
2. M5 prints a CSK (all-green / all-red) with MA5/10 crossing
3. Take the flow **Re-entry buy on M1** from the moment MA5/10 cross direction

---

# 7. Gaps and Contradictions in the Source Material

**Read this section before anyone tries to implement BBMA.** These are not
nitpicks — several of them decide whether a rule is codeable at all.

## 7.1 MA10L is defined inconsistently

Both Khmer decks list *"Moving average Linear weigh 10 apply to **High**
(MA10L)"* — applying High to a line named "Low". The English manual
(Lesson 4) unambiguously specifies **Apply to: Low**, colour White. The
manual is almost certainly right and the decks carry a copy-paste error,
but this must be confirmed with the operator before coding, because
MA5/10 Low *is* the buy entry band.

## 7.2 "MHV" expands two different ways

- English manual: **Market Hilang Volume** = market *loses* volume
- Khmer decks / cheat-sheet: **Market High Volume** / "Market High/Low Volume"

The manual's meaning (volume exhaustion at the end of a move) is consistent
with every rule attached to it. The decks' expansion appears to be a
mistranslation. The *rules* agree; only the name is in conflict.

## 7.3 "CS Reverse" and "CS Retest" are not numerically defined

This is the **single biggest obstacle to implementation.** Both are central
to Extreme and MHV, and both are described only in prose ("a candle that
stops the move", "price returns to test the highest volume"). No candle-body
ratio, no wick tolerance, no lookback window is given. Any implementation
must *invent* thresholds — which under this project's rules requires an ADR,
and the numbers would be uncalibrated guesses in the ADR-028/030 tradition.

## 7.4 Extreme is defined two ways

- Manual: **MA5 leaves the BB** (an indicator condition)
- Khmer deck: **3 candles break >> reverse >> retest** (a price-action count)

These are not equivalent. The manual's version is mechanical and codeable;
the deck's "3 candles" is not defined precisely enough to reproduce.

## 7.5 "Volume" is used without a source

MHV and CS Reverse both reference the "highest volume" candle. `price_candles`
carries a `volume` column, but for spot FX/CFD this is broker tick-volume,
not true traded volume — and its meaning differs per provider. Whether
Twelve Data's volume for XAUUSD is usable at all is an open question.

## 7.6 Timeframe coverage vs. this project's quota

The BBMA styles need **three** timeframes read together. Intraday needs
H4+H1+M15; scalping needs H1+M15+M5. This project can currently sustain
**one active symbol** across all timeframes (~751 of Twelve Data's 800
requests/day, ADR-140) — so BBMA is feasible for one symbol, and not for
several, until the market-data provider question is settled.

## 7.7 Nothing here is backtested

The source material contains no win rate, no sample size, no drawdown
figures. The webinar's closing slide asks students to *"Back-test and
follow the signals in the group"* — i.e. validation is left to the reader.
This project has no backtesting capability at all (docs/30 lists it under
Long-Term Vision).

---

# 8. Relationship to This Project

BBMA is directly relevant to the oldest open question in this codebase.

`docs/11_SIGNAL_ENGINE.md` originally specified an independent, weighted
evidence pipeline. ADR-085 superseded that: `SignalEngine` became a thin
wrapper over `AIOrchestratorEngine`, whose recommendation comes from an LLM
and therefore *has no portable formula*. ADR-085 explicitly left the door
open:

> *"If a future need genuinely requires a second, independent recommendation
> source to cross-validate against AI Orchestrator's, that needs its own
> design pass."*

BBMA is exactly such a source: deterministic, reproducible, and testable
without an LLM call. It would also address ADR-145's finding — that entry
levels need to come from market structure rather than a midpoint — since
BBMA specifies its entries (MA5/10 bands) and its stops/targets by rule.

**What already exists that BBMA needs:** Bollinger Bands and EMA are already
computed in `technical_analysis/` (docs/39 indicator reference), candles are
persisted per timeframe, and the multi-timeframe combination has precedent
in ADR-030.

**What does not exist:** linear-weighted MAs applied to High/Low, the
Extreme/MHV/Re-entry state machine, and any notion of a setup that spans
three timeframes simultaneously.

## 8.1 Implementation status (updated 2026-09-18)

**Partly implemented** - this section was written before any code and said
"not started"; that is no longer true.

- **ADR-148** added BBMA as the eighth Strategy Engine strategy: a detector
  for the **Extreme** setup (MA5 leaves BB -> CS Reverse -> CS Retest), with
  four operator-approved thresholds standing in for §7.3's undefined
  reverse/retest, MA10L on **Low** (§7.1) and Extreme = **MA5 leaves the BB**
  (§7.4).
- **ADR-179** made BBMA signals use BBMA's own levels instead of the generic
  ATR pricing, and fixed a freshness check that never failed. Operator
  decisions on this document's gaps, chosen after a backtest:
  - **Entry:** the MA5/10 band (§2's law), not the marked level (§3.1). The
    two are contradictory in the source.
  - **Stop:** beyond the whole Extreme's high/low. **Not in the source** -
    the source defines no stop loss at all.
  - **Target:** Mid BB, the limit of TP Wajib ("at MA5/MA10, at most Mid BB").

**Still not implemented** - so the system's BBMA is not yet this document:
MHV and **Re-entry** (§3.5, the primary entry) are not detected; the trend
major is EMA50 on **H1**, where §2.2 says **D1 minimum**; the TF1/TF2/TF3
combination (§5) is not built; exits (§6.1) are not managed - a trade runs
to its stop or target.

---

# 9. bbma-v1 — the exact rules as implemented (FROZEN BASELINE)

Written 2026-09-19 from the code, not from the lesson, so that a backtest
can reproduce the live system exactly. **Frozen by the operator on
2026-09-19 as exactly what runs today** - no rule below may change for
bbma-v1; any change is a named variant tested against it. The one
exception is not a strategy rule: signals are now decided on completed
candles only (ADR-180, D4), a data-correctness fix applied to both live and
the replay. **Nothing here is a new rule.** Each rule is tagged with where
it comes from:

- **[S]** stated in the source material (§1–§6)
- **[O]** chosen by the operator where the source was silent or contradictory (ADR-148, ADR-179)
- **[I]** invented in code, never confirmed by the operator
- **[P]** not a BBMA rule — a general pipeline gate every strategy passes through

Q-numbers point to the open questions in §10.

## 9.1 Data

| # | Rule | Tag |
|---|---|---|
| D1 | Symbol XAUUSD, **H1** candles only, from Twelve Data (UTC, hour-aligned) | [P] |
| D2 | The detector sees the **200 most recent stored H1 candles** at each run | [I] |
| D3 | Weekend candles are included: Twelve Data returns flat Saturday/Sunday H1 bars for XAUUSD (24 a day), and they enter every band, MA and ATR (Q1) | [P] |
| D4 | Signal generation runs at minute 3 of each hour, 2 minutes after the H1 candle is collected, and reads **completed candles only** (ADR-180). Before that fix a 1-3-minute-old forming candle was sometimes the newest bar (11 runs, 2026-09-10 to 09-17) | [P] |
| D5 | Volume is not used anywhere (§7.5) | [I] |

## 9.2 Indicators

| # | Rule | Tag |
|---|---|---|
| I1 | Bollinger Bands 20, deviation 2, on close; Mid BB = SMA20; population standard deviation | [S] |
| I2 | MA5H, MA10H = linear-weighted MA 5/10 on **high**; MA5L, MA10L = LWMA 5/10 on **low** (MA10L on low: §7.1, operator-confirmed) | [S]/[O] |
| I3 | EMA50 on close, seeded at the first of the 200 candles | [S]/[I] |
| I4 | ATR14 (Wilder) — **the value at the newest candle**, used for every retest in the window | [I] (Q3) |

## 9.3 Setup detection — Extreme only (MHV and Re-entry are not detected)

Walk the 200 candles oldest to newest:

| # | Rule | Tag |
|---|---|---|
| E1 | **Extreme SELL** at bar *i*: MA5H > Top BB. **Extreme BUY**: MA5L < Low BB. SELL is checked first. MA10 (Extreme Magic) and "price leaves the BB" are not required | [S] (Q4) |
| E2 | **CS Reverse**: the first bar from *i* to *i*+5 (the Extreme bar itself included) that (a) has a body ≥ 30% of its range, (b) is the opposite colour (bearish for SELL, bullish for BUY), (c) closes inside the band (SELL: close < Top BB; BUY: close > Low BB). No reverse in the window: this attempt fails and the walk tries again from bar *i*+1 | [S] colour and close-inside; [I] 30% body, 5-bar window |
| E3 | **Marked level** = the reverse candle's body extreme (SELL: max(open, close); BUY: min(open, close)). The source's "highest-volume candle" is not used | [S]/[I] |
| E4 | **CS Retest**: the first bar in the 10 bars after the reverse that reaches the level within 0.1 × ATR14 **and closes back on the setup's side** (SELL: high ≥ level − tolerance and close < level) | [S] return to the level; [I] 10 bars, 0.1 ATR, close-back |
| E5 | If a retest's levels (E6–E8) are the wrong way round, the next retest candidate in the window is tried | [I] |
| E6 | **Entry** = mean of MA5 and MA10 of the band at the retest bar (SELL: high band; BUY: low band) | [O] the band (ADR-179); [I] the mean (Q5) |
| E7 | **Stop** = the highest high (SELL) / lowest low (BUY) from the Extreme bar to the retest bar. No buffer, no spread allowance | [O] (the source defines no stop) |
| E8 | **Target** = Mid BB at the retest bar, fixed at that value (Mid BB keeps moving; the order does not) | [O] (Q6) |
| E9 | After a completed setup, the walk continues from the bar after the retest | [I] |

## 9.4 From setup to signal

| # | Rule | Tag |
|---|---|---|
| G1 | Only the **latest** completed setup is considered, and only if its retest bar is one of the **last 4 candles** (entry_index ≥ n − 4) | [I] (Q7) |
| G2 | Direction comes from the setup, not from the EMA trend | [O] |
| G3 | BBMA must win the strategy ranking. Only BBMA is enabled, so in practice: the market regime must be TRENDING_BULLISH, TRENDING_BEARISH or BREAKOUT (otherwise BBMA is rejected), and the total score must be ≥ 50 | [P] (Q8) |
| G4 | **Trend-major (EMA50) agreement and BB expansion are scored, not required.** Each is 1 of 4 checklist items worth 6.25 points; with the regime matched the score clears 50 even with all four unmet. So an Extreme against EMA50 — a "weak Extreme" in §2.2 — can still trade. EMA50 is on **H1**, where §2.2 says D1 | [P] (Q8) |
| G5 | Recommendation gates: confidence not LOW/VERY_LOW; conflict not HIGH; **H4 or D1 trend opposite → WAIT** | [P] (Q9) |
| G6 | Risk engine: weekend (market closed) → reject; extreme volatility → reject; high-impact USD economic event window → reject; **R:R ≥ 2**; **stop ≥ 0.5 × ATR** | [P] (Q9) |
| G7 | **M1 confirmation**: the signal is a DRAFT until an M1 break of structure in its direction within 4 hours, otherwise cancelled (ADR-166/177; on in production) | [P] (Q10) |
| G8 | AI risk review in **shadow** mode — recorded, never blocks | [P] |
| G9 | One open signal per timeframe: a DRAFT or a filled trade blocks new H1 signals; a newer confirmed signal replaces an unfilled one (ADR-168) | [P] |

## 9.5 Execution

| # | Rule | Tag |
|---|---|---|
| X1 | The EA places a **limit order at the entry**; if price is already at or past the entry on the favourable side, it enters **at market** instead (a better price than the signal) | [P] (Q11) |
| X2 | A pending order lives **24 h** (`signal_ttl_hours`); a filled trade is closed after **168 h** if neither level is hit | [P] |
| X3 | Stop and target are static; no trade management. The lesson's exits (§6.1: MA5/10 cross, reverse candle, TF1 target) are not implemented | [I] (Q12) |
| X4 | Monitoring fills on an M1 touch; when one M1 candle touches both stop and target, the stop counts | [P] |
| X5 | Costs (Exness cent, checked 2026-09-19): spread median **0.26**; **no commission**; **swap 0** - the operator confirmed the account is treated as swap-free (the broker's quoted long swap is −549.3 points/night, never charged on past deals) | fact / [O] |

## 9.6 Known differences from the lesson

Recorded so bbma-v1 is not mistaken for BBMA in full: MHV, Re-entry (the
lesson's primary entry), CS Arah, CSM/CSAK sequencing, the TF1/TF2/TF3
combination, a D1 trend major, session windows and all exits are not
implemented. Only the Extreme setup trades.

A stale code comment in `candidate_setup_builder.py` still describes the
first ADR-179 choice ("entry at the marked level, stop beyond the reverse
candle's wick"); the code does what E6–E8 say.

---

# 10. Operator decisions (2026-09-19)

bbma-v1 = the exact current implementation. The answers below either
confirm today's behaviour for v1 or name a variant to test later against
the frozen baseline.

| Q | bbma-v1 | Later variant |
|---|---|---|
| Q1 Weekend candles | Kept, as today | **Q1 variant:** drop candles inside the market-closed hours already in code (Fri 22:00 - Sun 22:00 UTC) from **all** market-data calculations - detector, MA/BB/ATR, market regime, confidence, H4/D1 trend |
| Q2 Forming candle | Fixed for live and replay: completed candles only (ADR-180) | - |
| Q3 Retest ATR | ATR at the newest candle, as today | **Q3 variant:** ATR at the retest candle |
| Q4 Extreme | MA5 outside the BB only | - |
| Q5 Entry | MA5/MA10 mean at the retest candle, as today | - |
| Q6 Target | Mid BB at the retest candle, fixed, as today | - |
| Q7 Freshness | Retest within the last 4 candles | - |
| Q8 Gates | Regime / confidence / conflict / H4-D1 veto kept; EMA50 scored, not required | - |
| Q9 Risk | R:R ≥ 2, stop ≥ 0.5 ATR, economic-event filter kept | - |
| Q10 Confirmation | M1 confirmation kept | - |
| Q11 Entry type | Market entry when price is already past the entry, as today | - |
| Q12 Exits | Stop, target, 168 h maximum | - |
| Q13 Swap | 0 (swap-free) | - |

Backtest: a full-pipeline historical replay over 2 years of Twelve Data
candles (2024-09-19 to 2026-09-19), completed candles only, no parameter
changes, components that cannot be reconstructed flagged UNREPLAYED.
Methodology: `research/bbma_v1/METHODOLOGY.md`. No bbma-v2 before the
baseline report is complete.
