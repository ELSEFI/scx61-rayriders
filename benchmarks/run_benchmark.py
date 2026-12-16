import csv
import os
import statistics
import sys
import matplotlib.pyplot as plt
import ray

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT_DIR)

from src.distributed.pi_ray import estimate_pi_ray


def main():
    samples = 10_000_000
    seed = 42
    worker_counts = [1, 2, 4]
    repeats = 3

    rows = []
    medians = {}

    for w in worker_counts:
        times = []
        pi_vals = []
        for r in range(1, repeats + 1):
            pi_est, elapsed = estimate_pi_ray(
                total_samples=samples,
                workers=w,
                seed=seed + r,
                simulate_failure=False,
            )
            times.append(elapsed)
            pi_vals.append(pi_est)
            print(f"workers={w} | run={r}/{repeats} | pi={pi_est:.6f} | time={elapsed:.4f}s")

        if ray.is_initialized():
            ray.shutdown()

        med_time = statistics.median(times)
        medians[w] = med_time
        rows.append({
            "workers": w,
            "samples": samples,
            "run1_s": round(times[0], 4),
            "run2_s": round(times[1], 4),
            "run3_s": round(times[2], 4),
            "median_time_s": round(med_time, 4),
            "pi_median_est": round(statistics.median(pi_vals), 6),
        })

    t1 = medians[1]
    for row in rows:
        w = row["workers"]
        med = row["median_time_s"]
        speedup = t1 / med if med > 0 else 0.0
        efficiency = speedup / w if w > 0 else 0.0
        row["speedup"] = round(speedup, 4)
        row["efficiency"] = round(efficiency, 4)

    csv_path = os.path.join(ROOT_DIR, "benchmarks", "results.csv")
    fieldnames = [
        "workers",
        "samples",
        "run1_s",
        "run2_s",
        "run3_s",
        "median_time_s",
        "speedup",
        "efficiency",
        "pi_median_est",
    ]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    # Plot Speedup chart (docs/speedup.png)
    docs_dir = os.path.join(ROOT_DIR, "docs")
    os.makedirs(docs_dir, exist_ok=True)
    plot_path = os.path.join(docs_dir, "speedup.png")

    actual_speedups = [r["speedup"] for r in rows]
    ideal_speedups = [float(w) for w in worker_counts]

    plt.figure(figsize=(7, 4.5))
    plt.plot(worker_counts, actual_speedups, marker="o", linewidth=2, label="Ray Actual Speedup")
    plt.plot(worker_counts, ideal_speedups, linestyle="--", marker="s", label="Ideal Linear Speedup")
    plt.title(f"Ray Monte Carlo Pi Speedup ({samples:,} samples, median of {repeats} runs)")
    plt.xlabel("Number of Workers")
    plt.ylabel("Speedup (T1 / TN)")
    plt.xticks(worker_counts)
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.savefig(plot_path, dpi=150)
    plt.close()

    print("\n=== Benchmark Summary (Median) ===")
    for r in rows:
        print(
            f"Workers={r['workers']} | Median={r['median_time_s']}s | "
            f"Speedup={r['speedup']}x | Efficiency={r['efficiency']*100:.1f}%"
        )
    print(f"Saved: {csv_path} and {plot_path}")


if __name__ == "__main__":
    main()