# STRATEGY.md — BTC Ledger bot: buy strong dips, sell the reversion

## The game

The bot starts with 1 BTC and trades ETH, SOL and RAY quoted in BTC on
15-minute candles. Every trade pays 0.3% and fills at the next candle's
open. The score is **final BTC x (1 - worst drawdown)**, so a shallow
drawdown is worth more than squeezing the last percent out of a run, and
every round trip must clear ~0.6% in fees before it earns anything.

## What the data said (measured before choosing the strategy)

Two mechanisms were measured on 61 fresh 288-step windows (1 Nov – 4 Dec
2026, Binance US ETHBTC/SOLBTC + Coinbase RAYUSD/BTCUSD), before any
tuning:

- **Trend breakouts have no edge.** Buying a 12h-high breakout with a
  12-over-48 average uptrend gave forward 6h returns of -0.08% (worse
  than the unconditional +0.03%) and 48% of cases positive. A
  trend-breakout bot scored 0.978 on fresh windows.
- **Strong dips mean-revert.** A close 3% under its 48-candle (12h)
  average has a +0.97% mean 6h forward return, 67% of cases positive,
  60% beating the 0.6% round-trip fee, and revisits the average within
  48 steps 90% of the time (median 23 steps). Dips of only 2% do not
  clear the fee (+0.38% forward), and rips above the average do not
  continue (buying them loses). Relative-strength rotation also shows
  no momentum: the weakest asset out-returns the strongest over 6h.

So this bot is a **mean-reversion dip buyer**, not a trend follower. It
uses no EMA 9/21 + RSI family (banned: proven losers on fresh data in
earlier BTC races).

## Rules

One independent state per asset (ETH, SOL, RAY).

**Enter** (buy 25% of total holdings) only when all hold:

- At least 49 closes seen (12h warmup).
- Close is 3% or more under the 48-candle average — and the previous
  close was not already that deep (a *fresh* cross below, not a falling
  knife already halfway down).
- Fewer than 2 positions already open (filled or waiting to fill).
- Step 272 or earlier in the 288-step window, and at least 8 steps
  since this asset's last exit.

**Exit** (sell 100%) on the first of:

- Close back at or above the 48-candle average (the reversion is
  complete — the usual exit, mean +1.20% gross on realized trades).
- Close 3% under the fill price (hard stop).
- 48 steps without a reversion (a dip that keeps falling is a trend,
  not noise; a 24-step timeout was tested and is slightly worse).

**Position control:** 25% per position, at most 2 concurrent positions,
so at most half the account rides any move and one bad asset cannot
drag the equity curve deep.

**Order tracking:** the bot never sees its balance or fills. It records
each order's side and step; when the asset's next line arrives exactly
one step later, the order filled at that candle's open (that open is the
fill price); if the next line is later, the order was rejected and
nothing changed.

## Validation outcome (honest: NO-GO)

Fresh windows (61, exact integer replay verified byte-identical against
the harness's own `ledger.ts`): mean score **0.9986**, only **8.2%** of
windows positive, 1.0 trades/window, mean worst drawdown 0.17%. Per
trade the edge is real (31 trades, 68% win rate, +0.78% gross,
+0.18% net of fees) and it beats the momentum baseline in 100% of
windows (baseline mean 0.840) — but the drawdown multiplier eats the
edge: per traded window the net gain is ~+0.05% of equity against
~0.25% of drawdown, so the mean score sits below 1.0 at any position
size. The practice window (1–4 Dec) contains no 3% dip at all, so the
bot makes zero trades there (score exactly 1.0, prize-ineligible).

The bot is kept as a documented draft. It is **not** submitted: the
fresh-window gates (mean > 1.0, majority of windows positive) both fail,
and no further tuning is justified — the edge/drawdown ratio is
structural, not a parameter problem.
