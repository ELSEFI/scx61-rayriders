import argparse
import random
import time


def estimate_pi_serial(total_samples: int = 10_000_000, seed: int = 42) -> tuple[float, float]:
    start = time.perf_counter()
    rng = random.Random(seed)
    inside = 0

    for _ in range(total_samples):
        x = rng.random()
        y = rng.random()
        if x * x + y * y <= 1.0:
            inside += 1

    pi_est = 4.0 * inside / total_samples
    elapsed = time.perf_counter() - start
    return pi_est, elapsed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Serial Monte Carlo Pi Estimator")
    parser.add_argument("--samples", type=int, default=10_000_000, help="Total Monte Carlo samples")
    parser.add_argument("--seed", type=int, default=42, help="Base random seed")
    args = parser.parse_args()

    pi_val, duration = estimate_pi_serial(args.samples, args.seed)
    print(f"[Serial] samples={args.samples} | pi={pi_val:.6f} | time={duration:.4f}s")