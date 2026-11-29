import asyncio, time, statistics, httpx

async def worker(client, url, latencies, ok_count):
    t0 = time.perf_counter()
    try:
        r = await client.get(url, timeout=10.0)
        dt = (time.perf_counter() - t0) * 1000
        latencies.append(dt)
        if 200 <= r.status_code < 400:
            ok_count[0] += 1
    except Exception:
        latencies.append((time.perf_counter() - t0) * 1000)

async def main():
    url = "http://127.0.0.1:8000/health"
    total_reqs = 200
    concurrency = 20
    latencies = []
    ok_count = [0]
    limits = httpx.Limits(max_connections=concurrency, max_keepalive_connections=concurrency)
    t_start = time.perf_counter()
    async with httpx.AsyncClient(limits=limits) as client:
        tasks = [worker(client, url, latencies, ok_count) for _ in range(total_reqs)]
        await asyncio.gather(*tasks)
    elapsed = time.perf_counter() - t_start
    lat_sorted = sorted(latencies)
    p95 = lat_sorted[int(0.95 * len(lat_sorted)) - 1]
    print(f"Total requests : {total_reqs} | Concurrency: {concurrency}")
    print(f"Success rate   : {(ok_count[0]/total_reqs)*100:.2f}% ({ok_count[0]}/{total_reqs})")
    print(f"Throughput     : {total_reqs/elapsed:.2f} req/s ({elapsed:.2f}s)")
    print(f"Latency avg    : {statistics.mean(latencies):.2f} ms")
    print(f"Latency p95    : {p95:.2f} ms")

asyncio.run(main())
