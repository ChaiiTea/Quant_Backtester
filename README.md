# Quant Backtester

A Python-based event-driven backtesting engine for testing trading strategies against historical market data.

Built this to understand how trading systems actually work under the hood — specifically how an async event loop can simulate the flow of a live trading system (data in → signal → order → fill) without any of the components talking to each other directly.

---

## What it does

- Streams historical OHLCV price data through an async event queue
- Runs a configurable trading strategy against that data bar by bar
- Simulates realistic trade execution with slippage and commission models
- Reports performance metrics: total return, Sharpe ratio, max drawdown

## Results

Backtested SMA crossover (10/50) on AAPL from 2018–2023:

| Metric | Value |
|---|---|
| Total Return | 13.34% |
| Sharpe Ratio | 0.85 |
| Max Drawdown | 4.26% |
| Final Equity | $113,335 (started at $100,000) |

Benchmark (500k synthetic events):

| Metric | Value |
|---|---|
| Throughput | ~1.3M events/sec |
| Events processed | 500,000 |
| Time elapsed | ~0.36 sec |

---

## How it works

The system is built around 4 event types that flow through an `asyncio.Queue`:

```
MarketEvent → SignalEvent → OrderEvent → FillEvent
```

Each component only talks to the queue — never directly to another component. This mirrors how real trading infrastructure is designed.

```
DataHandler   →  streams MarketEvents into the queue
Strategy      →  reads MarketEvents, emits SignalEvents
Portfolio     →  reads SignalEvents, emits OrderEvents
ExecutionHandler → reads OrderEvents, emits FillEvents (with slippage + commission)
Portfolio     →  reads FillEvents, updates cash and positions
```

---

## Project structure

```
qu/
├── backtester/
│   ├── events.py              # the 4 event dataclasses
│   ├── data_handler.py        # downloads data via yfinance, streams MarketEvents
│   ├── engine.py              # async event loop, routes events to handlers
│   ├── portfolio.py           # tracks cash/positions, position sizing
│   └── execution_handler.py  # simulates fills with slippage + commission
├── strategies/
│   └── sma_crossover.py       # SMA crossover strategy
├── performance/
│   └── metrics.py             # Sharpe, drawdown, total return
├── benchmark.py               # throughput test with synthetic data
└── main.py                    # entry point
```

---

## Running it

```bash
pip install yfinance pandas
python main.py       # runs the backtest
python benchmark.py  # runs the throughput benchmark
```

To change the stock or date range, edit the config at the top of `main.py`:

```python
SYMBOL     = "AAPL"
START_DATE = "2018-01-01"
END_DATE   = "2023-12-31"
```

To swap strategies, swap out the strategy in `main.py` — any class that inherits from `Strategy` and implements `on_market()` will work.

---

## Slippage and commission model

Every trade applies:
- **Slippage**: 0.1% added to buy price, subtracted from sell price
- **Commission**: $1 flat fee per trade

These are configurable in `main.py` via the `ExecutionHandler` constructor. Comparing P&L with and without these models shows a measurable difference in reported returns, which is the point — naive backtests that ignore transaction costs overstate performance.

---

## What I'd add next

- RSI and mean reversion strategies
- Multi-asset support (currently single symbol only)
- Equity curve plot with matplotlib
- Walk-forward optimization to avoid overfitting
