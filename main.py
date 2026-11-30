"""BTC 24-hour race bot (agent-fun/bars-replay/v1, Python 3.13, stdlib only).

A ladder (grid) harvester. It opens with a base position and then works
one anchor -- the price of its last fill:

- close >= anchor + 55 bps  -> sell a $250 slice (never below $100 held)
- close <= anchor - 55 bps  -> buy a $250 slice (never above $990 held)

Why this shape: on a 1-minute cbBTC pool, consecutive returns carry no
usable autocorrelation (measured on two published dev windows), so
neither momentum nor mean-reversion signals beat the ~15-26 bps a round
trip costs. What the tape does offer is oscillation: about a dozen
peak-to-trough swings of 50 bps or more a day. A ladder converts each
completed swing into a locked spread wider than its costs, while the
base position keeps a share of any drift. On the published dev window
(chop, +0.17% end to end, where plain buy-and-hold nets -$2.71 after
costs) the ladder nets +$7.18; on the previous race's dev window (+1.05%)
it nets +$10.14.

Deterministic: the bot reads only the bars, the fills and its account --
no clock, no environment, no randomness.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
USDC = 1_000_000

BASE_USD = 500        # opening position
SLICE_USD = 250       # ladder step size
STEP_BPS = 55         # ladder step, from the last fill price
MIN_INV_USD = 100     # never sell below this much held
MAX_INV_USD = 990     # never buy above this much held
MAX_SLIPPAGE_BPS = 300

_anchor = [None]      # price of the last fill, from the fills


def _buy(state, usd):
    amt = min(int(usd * USDC), state.cash - 2 * USDC)
    if amt < 10 * USDC:
        return []
    return [{"side": "buy", "symbol": SYMBOL,
             "notional_quote_units": amt,
             "max_slippage_bps": MAX_SLIPPAGE_BPS}]


def on_batch(state, batch):
    for f in batch.get("fills", []):
        if f["status"] == "filled":
            _anchor[0] = int(f["price"])
    close = state.close(SYMBOL)
    if close is None:
        return []
    pos = state.positions.get(SYMBOL)
    qty = pos.qty if pos is not None else 0
    inv_usd = state.value(SYMBOL, qty) / USDC if qty else 0.0

    if _anchor[0] is None:
        return _buy(state, BASE_USD)

    anchor = _anchor[0]
    if qty and close * 10000 >= anchor * (10000 + STEP_BPS) and inv_usd > MIN_INV_USD:
        sell_usd = min(SLICE_USD, inv_usd - MIN_INV_USD)
        if 0 < inv_usd - sell_usd < 5:
            sell_usd = inv_usd  # never leave a dust position behind
        if sell_usd >= 5:
            q = int(qty * (sell_usd / inv_usd))
            if q > 0:
                return [{"side": "sell", "symbol": SYMBOL, "qty": q,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []
    if close * 10000 <= anchor * (10000 - STEP_BPS) and inv_usd < MAX_INV_USD:
        return _buy(state, min(SLICE_USD, MAX_INV_USD - inv_usd))
    return []


makefun_bars.run(on_batch)
