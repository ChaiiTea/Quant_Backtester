import asyncio
import time
import random
from datetime import datetime, timedelta
from backtester.events import MarketEvent


async def generate_synthetic_events(n: int) -> list:
    events = []
    base_price = 150.0
    ts = datetime(2020, 1, 1)

    for i in range(n):
        base_price += random.gauss(0, 0.5)
        base_price  = max(base_price, 1.0)   
        events.append(MarketEvent(
            symbol    = "BENCH",
            timestamp = ts,
            open      = base_price,
            high      = base_price * 1.002,
            low       = base_price * 0.998,
            close     = base_price,
            volume    = random.randint(100_000, 10_000_000),
        ))
        ts += timedelta(minutes=1)

    return events


async def run_benchmark(n: int = 500_000):
    print(f"\n[Benchmark] Generating {n:,} synthetic events...")
    events = await generate_synthetic_events(n)

    queue = asyncio.Queue()

    print(f"[Benchmark] Loading events into queue...")
    for e in events:
        queue.put_nowait(e)

    print(f"[Benchmark] Processing...")
    start = time.perf_counter()
    count = 0

    while not queue.empty():
        event = await queue.get()
        _ = event.close
        count += 1

    elapsed    = time.perf_counter() - start
    throughput = count / elapsed

    print(f"  BENCHMARK RESULTS")
    print(f"{'-'*50}")
    print(f"  Events processed : {count:,}")
    print(f"  Time elapsed     : {elapsed:.4f} sec")
    print(f"  Throughput       : {throughput:,.0f} events/sec")

    return throughput


if __name__ == "__main__":
    asyncio.run(run_benchmark(500_000))
