# performance/metrics.py
# ─────────────────────────────────────────────────────────────
# After the backtest runs, this file calculates how well
# the strategy performed. These numbers go on your resume
# and in your project README.
#
# The 3 key metrics we calculate:
#
#   TOTAL RETURN — how much money did we make overall?
#     e.g. started with $100k, ended with $118k → 18% return
#
#   SHARPE RATIO — return relative to risk (higher = better)
#     > 1.0 is considered decent
#     > 2.0 is considered very good
#     A strategy that makes 20% return but is wildly volatile
#     might have a LOWER Sharpe than one making 12% smoothly.
#
#   MAX DRAWDOWN — worst peak-to-trough loss during the period
#     e.g. equity went from $120k down to $96k at worst = -20% drawdown
#     This tells you the worst case scenario you'd have to stomach.
# ─────────────────────────────────────────────────────────────

import math


def calculate_metrics(equity_curve: list, initial_cash: float) -> dict:
    """
    equity_curve : list of dicts [{"timestamp": ..., "equity": float}, ...]
    initial_cash : the starting cash amount
    Returns      : dict of performance metrics
    """

    if not equity_curve:
        print("[Metrics] No equity data to analyze.")
        return {}

    equities = [e["equity"] for e in equity_curve]

    # ── Total Return ─────────────────────────────────────────
    final_equity = equities[-1]
    total_return = (final_equity - initial_cash) / initial_cash * 100

    # ── Daily Returns (for Sharpe calculation) ────────────────
    # daily return = (today's equity - yesterday's equity) / yesterday's equity
    daily_returns = []
    for i in range(1, len(equities)):
        if equities[i-1] != 0:
            r = (equities[i] - equities[i-1]) / equities[i-1]
            daily_returns.append(r)

    # ── Sharpe Ratio ─────────────────────────────────────────
    # Sharpe = (average daily return) / (std deviation of daily returns)
    # Multiplied by sqrt(252) to annualize (252 trading days per year)
    sharpe = 0.0
    if len(daily_returns) > 1:
        avg_return = sum(daily_returns) / len(daily_returns)
        variance   = sum((r - avg_return)**2 for r in daily_returns) / len(daily_returns)
        std_dev    = math.sqrt(variance)
        if std_dev > 0:
            sharpe = (avg_return / std_dev) * math.sqrt(252)

    # ── Max Drawdown ─────────────────────────────────────────
    peak     = equities[0]
    max_dd   = 0.0
    for eq in equities:
        if eq > peak:
            peak = eq
        drawdown = (peak - eq) / peak * 100
        if drawdown > max_dd:
            max_dd = drawdown

    return {
        "initial_equity":  initial_cash,
        "final_equity":    round(final_equity, 2),
        "total_return_pct": round(total_return, 2),
        "sharpe_ratio":    round(sharpe, 4),
        "max_drawdown_pct": round(max_dd, 2),
        "total_trades":    len(equity_curve),
    }


def print_metrics(metrics: dict):
    """Pretty-prints the performance report."""
    print("\n" + "="*50)
    print("  PERFORMANCE REPORT")
    print("="*50)
    print(f"  Starting equity  : ${metrics.get('initial_equity', 0):>12,.2f}")
    print(f"  Final equity     : ${metrics.get('final_equity', 0):>12,.2f}")
    print(f"  Total return     : {metrics.get('total_return_pct', 0):>11.2f}%")
    print(f"  Sharpe ratio     : {metrics.get('sharpe_ratio', 0):>12.4f}")
    print(f"  Max drawdown     : {metrics.get('max_drawdown_pct', 0):>11.2f}%")
    print(f"  Total trades     : {metrics.get('total_trades', 0):>12,}")
    print("="*50 + "\n")
