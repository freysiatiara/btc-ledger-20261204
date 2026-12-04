#!/usr/bin/env python3
"""BTC Ledger bot: buy strong dips against BTC, sell the reversion to the mean.

Reads one BTC-quoted 15-minute candle per line (agent-fun/btc-ledger/v1) and
answers one decision per line. Python 3.13, standard library only.

Strategy (see STRATEGY.md for the full reasoning):
  * Alt/BTC ratios mean-revert over hours: a price 3% under its 12-hour
    average has, on fresh Binance/Coinbase windows, a +0.97% mean 6-hour
    forward return with 67% of cases positive, and revisits the average
    within 48 steps 90% of the time. Trend breakouts, by contrast, showed
    no edge at all (forward returns slightly worse than unconditional).
  * One independent mean-reversion state per asset (ETH, SOL, RAY).
  * Enter only on a FRESH dip: close 3% under the 48-candle average, and
    the previous close was not already that deep (a new cross, not a
    falling knife already halfway down).
  * One position is 25% of total holdings; at most two positions at once.
  * Exit at the reversion (close back at or above the 48-candle average),
    on a 3% stop from the fill price, or after 48 steps without a
    reversion (tested against 24 steps: the longer window wins slightly,
    because late reversions still pay). No new entries after step 272 of
    the 288-step window, and an 8-step cooldown after an exit before
    re-entering the same asset.
    an 8-step cooldown after an exit before re-entering the same asset.
  * The score multiplies final BTC by (1 - worst drawdown), so exits are
    deliberately fast and position size stays moderate.

Determinism: no randomness, no clock, no I/O besides stdin/stdout. The same
candles always produce the same answers. All comparisons use exact integer
prices; ratios are plain floats derived from those integers, so results are
reproducible run to run.
"""

import json
import sys

STEP_MS = 15 * 60_000
HOLD = {"action": "hold"}

# Mean-reversion window: 48 candles of 15 minutes = 12 hours.
SLOW_N = 48

BUY_PCT = 25
SELL_PCT = 100
MAX_POSITIONS = 2
COOLDOWN_STEPS = 8
LAST_BUY_STEP = 272

# Entry: close this far under the 48-candle average (a fresh cross below).
DIP = 0.03
# Exits: stop this far under the fill price; give up after this many steps.
# The 48-step timeout was tested against 24 steps: the longer window wins
# slightly (mean 0.99855 vs 0.99832) because late reversions still pay.
STOP_LOSS = 0.03
TIMEOUT_STEPS = 48


class AssetState:
    __slots__ = ("closes", "held", "pending", "fill_price", "entry_step", "last_sell_step")

    def __init__(self):
        self.closes = []          # closes, oldest first, ints (pBTC)
        self.held = False         # a filled position is open
        self.pending = None       # (side, t) of an order waiting to fill
        self.fill_price = 0       # open price the buy filled at
        self.entry_step = 0       # step the buy filled at
        self.last_sell_step = -10 ** 9


def _sma(closes, n):
    return sum(closes[-n:]) / n


def decide(state, asset, t, open_, close, step):
    # An order decided on this asset's previous line filled at this candle's
    # open only when this is the very next step; otherwise it was rejected
    # (no candle at the next step) and nothing changed.
    pending = state.pending
    if pending is not None:
        side, pt = pending
        if t == pt + STEP_MS:
            if side == "buy":
                state.held = True
                state.fill_price = open_
                state.entry_step = step
            else:
                state.held = False
                state.last_sell_step = step
        state.pending = None

    state.closes.append(close)
    closes = state.closes
    if len(closes) < SLOW_N + 1:
        return HOLD

    slow = _sma(closes, SLOW_N)

    if state.held:
        if close >= slow:
            state.pending = ("sell", t)
            return {"action": "sell", "pct": SELL_PCT}
        if close < state.fill_price * (1.0 - STOP_LOSS):
            state.pending = ("sell", t)
            return {"action": "sell", "pct": SELL_PCT}
        if step - state.entry_step >= TIMEOUT_STEPS:
            state.pending = ("sell", t)
            return {"action": "sell", "pct": SELL_PCT}
        return HOLD

    # Not holding: consider an entry on a fresh dip.
    if step > LAST_BUY_STEP:
        return HOLD
    if step - state.last_sell_step < COOLDOWN_STEPS:
        return HOLD
    # Count filled positions plus buys still waiting to fill.
    committed = sum(
        1 for s in _states.values()
        if s.held or (s.pending is not None and s.pending[0] == "buy")
    )
    if committed >= MAX_POSITIONS:
        return HOLD
    prev_slow = _sma(closes[:-1], SLOW_N)
    fresh_cross = closes[-2] >= prev_slow * (1.0 - DIP)
    if fresh_cross and close < slow * (1.0 - DIP):
        state.pending = ("buy", t)
        return {"action": "buy", "pct": BUY_PCT}
    return HOLD


_states = {}
_seen_steps = set()


def main():
    src = sys.stdin.buffer
    out = sys.stdout
    while True:
        raw = src.readline()
        if not raw:
            return
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        try:
            c = json.loads(line)
            asset, t = c["asset"], c["t"]
            open_, close = int(c["open"]), int(c["close"])
            if not isinstance(asset, str) or type(t) is not int:
                raise ValueError
        except (ValueError, KeyError, TypeError, AttributeError):
            out.write('{"action":"hold"}\n')
            out.flush()
            continue
        _seen_steps.add(t)
        step = len(_seen_steps) - 1
        state = _states.setdefault(asset, AssetState())
        ans = decide(state, asset, t, open_, close, step)
        out.write(json.dumps(ans, separators=(",", ":")) + "\n")
        out.flush()


main()
