import argparse
import os
import random
import tempfile
import time
import ray


@ray.remote(max_retries=3)
def monte_carlo_worker(num_samples: int, seed: int, task_id: int, simulate_failure: bool = False) -> int:
    if simulate_failure and task_id == 0:
        marker_dir = tempfile.gettempdir()
        os.makedirs(marker_dir, exist_ok=True)
        marker_file = os.path.join(marker_dir, f"ray_rider_fail_once_{os.getppid()}.flag")
        if not os.path.exists(marker_file):
            with open(marker_file, "w", encoding="utf-8") as f:
                f.write("failed_once")
            os._exit(1)

    rng = random.Random(seed)
    inside = 0
    for _ in range(num_samples):
        x = rng.random()
        y = rng.random()
        if x * x + y * y <= 1.0:
            inside += 1
    return inside


def estimate_pi_ray(
    total_samples: int = 10_000_000,
    workers: int = 4,
    seed: int = 42,
    simulate_failure: bool = False,
    address: str | None = None,
) -> tuple[float, float]:
    if not ray.is_initialized():
        if address:
            ray.init(address=address, ignore_reinit_error=True)
        else:
            ray.init(num_cpus=workers, ignore_reinit_error=True, log_to_driver=False)

    start = time.perf_counter()

    base_chunk = total_samples // workers
    remainder = total_samples % workers

    object_refs = []
    for i in range(workers):
        chunk = base_chunk + (remainder if i == workers - 1 else 0)
        task_seed = seed + i * 10007
        ref = monte_carlo_worker.remote(chunk, task_seed, i, simulate_failure)
        object_refs.append(ref)

    results = ray.get(object_refs)
    total_inside = sum(results)

    pi_est = 4.0 * total_inside / total_samples
    elapsed = time.perf_counter() - start
    return pi_est, elapsed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Distributed Monte Carlo Pi Estimator with Ray")
    parser.add_argument("--samples", type=int, default=10_000_000, help="Total Monte Carlo samples")
    parser.add_argument("--workers", type=int, default=4, help="Number of parallel Ray tasks/workers")
    parser.add_argument("--seed", type=int, default=42, help="Base random seed")
    parser.add_argument("--address", type=str, default=None, help="Ray cluster address (e.g., 'auto')")
    parser.add_argument(
        "--simulate-failure",
        action="store_true",
        help="Simulate a worker crash mid-execution to demonstrate Ray task retry",
    )
    args = parser.parse_args()

    try:
        pi_val, duration = estimate_pi_ray(
            total_samples=args.samples,
            workers=args.workers,
            seed=args.seed,
            simulate_failure=args.simulate_failure,
            address=args.address,
        )
        mode = "Ray+FaultRecovery" if args.simulate_failure else "Ray"
        print(f"[{mode}] workers={args.workers} | samples={args.samples} | pi={pi_val:.6f} | time={duration:.4f}s")
    finally:
        if ray.is_initialized():
            ray.shutdown()