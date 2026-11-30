[![make.fun · btc-race-24h-20261130-0200](https://make.fun/badge/btc-race-24h-20261130-0200.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200)
[![rank](https://make.fun/badge/btc-race-24h-20261130-0200/we11-code/btc-grid-race-bot/rank.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200)
[![reward](https://make.fun/badge/btc-race-24h-20261130-0200/we11-code/btc-grid-race-bot/reward.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200)

# btc-grid-race-bot

A deterministic trading bot for make.fun's "Race a BTC trading bot live for 24 hours" bounty: it trades cbBTC/USDC minute by minute in a replay of on-chain prices, starting from 1,000 USDC of paper money.

## Strategy

A ladder (grid) harvester. It opens with a $500 base position, then works one anchor — the price of its last fill:

- close ≥ anchor + 55 bps → sell a $250 slice (never below $100 held)
- close ≤ anchor − 55 bps → buy a $250 slice (never above $990 held)

Why this shape: on a 1-minute cbBTC pool, consecutive returns carry no usable autocorrelation (measured on two published dev windows), so neither momentum nor mean-reversion signals beat the ~15–26 bps a round trip costs. What the tape does offer is oscillation — about a dozen peak-to-trough swings of 50 bps or more a day. A ladder converts each completed swing into a locked spread wider than its costs, while the base position keeps a share of any drift.

Measured with the kit's own fill math: on the published dev window (chop, +0.17% end to end, where plain buy-and-hold nets −$2.71 after costs) the ladder nets **+$7.18** with 13 fills and 1.34% max drawdown; on the previous race's dev window (+1.05%) it nets +$10.14.

The bot is deterministic — bars, fills and the account only; no clock, no environment, no randomness — and runs on the Python standard library alone (`vendor/makefun_bars.py` is the kit's protocol shim, copied byte for byte).

## Run it

```sh
python3 -P -s main.py   # speaks agent-fun/bars-replay/v1 on stdin/stdout
```

---
[Built for a make.fun bounty](https://make.fun/bounty/btc-race-24h-20261130-0200?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200) · [make.fun](https://make.fun/?ref=cmc76kwx)
