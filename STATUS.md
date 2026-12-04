# STATUS.md — local validation scores

All scores from an exact integer replay of `sim/btc-ledger/ledger.ts`
(Python port verified byte-identical against the harness's own TypeScript
on the practice window with the momentum baseline and on a fresh window
with this bot: same score/final/drawdown/trades to the pBTC).

## Practice window (kit dataset, 1–4 Dec 2026, 288 steps)

| | Score | Final BTC | Worst DD | Trades |
|---|---|---|---|---|
| This bot | 1.000000 | 1.000000 | 0.00% | 0 |
| Momentum baseline | 0.620892 | 0.787967 | 21.20% | 440 |

The practice window contains no 3%-under-average dip, so the bot makes
zero trades there. Practice is uninformative for this strategy; the
fresh windows below are the decision basis.

## Fresh windows (61 x 288 steps, slide 12h, 1 Nov – 4 Dec 2026)

Sources: Binance US klines ETHBTC + SOLBTC, Coinbase RAYUSD/BTCUSD ratio
(Binance geo-blocks; RAYBTC is not listed on Binance US).

| | Mean score | % windows > 1.0 | Mean trades/window | Mean worst DD | Worst | Best | % beating momentum |
|---|---|---|---|---|---|---|---|
| This bot (v2 final) | **0.99855** | **8.2%** | 1.0 | 0.17% | 0.98918 | 1.00249 | 100% |
| Momentum baseline | 0.83965 | 0.0% | 150.0 | 8.42% | 0.79357 | 0.89155 | — |

## Per-trade anatomy (this bot, fresh windows)

- 31 trades total: RAY 27, SOL 4, ETH 0.
- Win rate (gross > 0): 68%; mean gross return/trade +0.78% (median
  +1.38%); net of the ~0.6% round-trip fee +0.18%.
- Exits: 26 reversion exits (mean +1.20% gross, mean hold 24 steps),
  5 timeout exits (mean -1.40%, mean hold 46 steps). No trade ever hit
  the 3% stop; no trade dipped more than 1.5% after entry.
- Mean adverse excursion -0.75% of position; mean hold 27.7 steps.

## Tuning history (2 rounds max, both used)

1. **v1 trend breakout** (SMA12 > SMA48 + 6h return > 0.8% + 12h-high
   breakout, 25%, trailing exits): fresh mean 0.97821, 0% positive.
   Entry signals had no edge (forward 6h -0.08% vs +0.03%
   unconditional). Abandoned.
2. **v2 dip-buy 3%** (this bot): fresh mean 0.99855, 8.2% positive.
   Variants tested: dip 2% (0.99272), dip 2% + tighter stop/timeout
   (0.99104), timeout 24 instead of 48 (0.99832, slightly worse).
   Kept: dip 3%, stop 3%, timeout 48.

## GO / NO-GO gates

- Mean fresh score > 1.0: **FAIL** (0.99855).
- Majority of fresh windows positive: **FAIL** (8.2%).
- Beats momentum on average: PASS (0.99855 vs 0.83965, 100% of windows).
- Trade count sufficient (bot active, min 1 filled trade): **MARGINAL**
  (1.0/window; 30 of 61 windows have zero trades).

**Verdict: NO-GO.** Do not submit. The edge/drawdown ratio is
structural: per traded window the net gain is ~+0.05% of equity against
~0.25% of drawdown, so the mean score sits below 1.0 at any position
size (smaller size only approaches 1.0 from below). No further tuning.

## Determinism

Bot run twice on the practice window (864 lines) and twice on a fresh
window with trades: action logs byte-identical both times. Runs from a
foreign cwd with identical output.
