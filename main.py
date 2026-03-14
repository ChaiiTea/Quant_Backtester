import asyncio
from backtester.data_handler      import DataHandler
from backtester.portfolio         import Portfolio
from backtester.execution_handler import ExecutionHandler
from backtester.engine            import BacktestEngine
from stratergies.sma_crossover     import SMACrossover
from performance.metrics          import calculate_metrics, print_metrics


async def main():
    # ── 1. Configuration ─────────────────────────────────────
    SYMBOL       = "AAPL"
    START_DATE   = "2018-01-01"
    END_DATE     = "2023-12-31"
    INITIAL_CASH = 100_000.0

    # ── 2. Initialize components ─────────────────────────────
    data_handler = DataHandler(
        symbol = SYMBOL,
        start  = START_DATE,
        end    = END_DATE,
        source = "yfinance",   # change to "csv" if using local file
    )

    portfolio = Portfolio(initial_cash=INITIAL_CASH)

    strategy = SMACrossover(
        symbol       = SYMBOL,
        short_window = 10,   # 10-day moving average
        long_window  = 50,   # 50-day moving average
    )

    execution_handler = ExecutionHandler(
        current_prices = portfolio.current_prices,  # shared price reference
        slippage_pct   = 0.001,   # 0.1% slippage
        commission     = 1.0,     # $1 per trade
    )

    # ── 3. Create and run the engine ─────────────────────────
    engine = BacktestEngine(
        data_handler      = data_handler,
        strategy          = strategy,
        portfolio         = portfolio,
        execution_handler = execution_handler,
    )

    await engine.run()

    # ── 4. Print performance metrics ─────────────────────────
    metrics = calculate_metrics(portfolio.equity_curve, INITIAL_CASH)
    print_metrics(metrics)

    print(f"Final cash      : ${portfolio.cash:,.2f}")
    print(f"Open positions  : {portfolio.positions}")


if __name__ == "__main__":
    asyncio.run(main())
