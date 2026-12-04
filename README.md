# BTC Ledger bot — buy strong dips, sell the reversion

A bot for the [BTC Ledger: Trade 14 Assets, Keep the Most BTC](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4) bounty ($50, top 3 paid). It trades ETH, SOL and RAY quoted in BTC on 15-minute candles, starting from 1 BTC, scored on final BTC x (1 - worst drawdown).

[![BTC Ledger](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![Rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/freysiatiara/btc-ledger-20261204/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![Reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/freysiatiara/btc-ledger-20261204/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

## Status: NO-GO (draft, not submitted)

Fresh-window validation (61 windows, Nov 1 – Dec 4 2026) fails both GO
gates: mean score **0.9986** (need > 1.0) and only **8.2%** of windows
positive. The per-trade edge is real (68% win rate, +0.18% net of fees)
but the drawdown multiplier eats it. See [STATUS.md](STATUS.md) for the
full numbers and [STRATEGY.md](STRATEGY.md) for the reasoning.

## How it works

- **Enter:** buy 25% of holdings when an asset's close is 3%+ under its
  48-candle (12h) average on a fresh cross below — alt/BTC ratios
  mean-revert; trend breakouts measured no edge at all.
- **Exit:** sell 100% when price reverts to the 48-candle average, on a
  3% stop from the fill, or after 48 steps without a reversion.
- **Control:** at most 2 concurrent positions; no new entries after step
  272 of 288; 8-step cooldown after an exit.
- **Stack:** `main.py`, Python 3.13 standard library only, fully
  deterministic (no randomness, no clock, no network).
