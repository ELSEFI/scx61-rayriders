import math
import os
import sys
import ray

# Allow importing from src/
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT_DIR)

from src.serial.pi_serial import estimate_pi_serial
from src.distributed.pi_ray import estimate_pi_ray


def run_correctness_tests():
    samples = 2_000_000
    seed = 42
    tolerance_pct = 0.5  # ±0.5% tolerance as specified in capstone guidelines

    print("=== Running Correctness Verification (Serial vs. Distributed Ray) ===")
    serial_pi, t_serial = estimate_pi_serial(total_samples=samples, seed=seed)
    ray_pi, t_ray = estimate_pi_ray(total_samples=samples, workers=4, seed=seed, simulate_failure=False)
    ray_fault_pi, t_fault = estimate_pi_ray(total_samples=samples, workers=4, seed=seed, simulate_failure=True)

    if ray.is_initialized():
        ray.shutdown()

    rel_diff_ray = abs(serial_pi - ray_pi) / serial_pi * 100.0
    rel_diff_fault = abs(serial_pi - ray_fault_pi) / serial_pi * 100.0
    true_err_ray = abs(math.pi - ray_pi) / math.pi * 100.0

    print(f"Serial Pi           : {serial_pi:.6f} (time={t_serial:.3f}s)")
    print(f"Ray Distributed Pi  : {ray_pi:.6f} (time={t_ray:.3f}s, diff={rel_diff_ray:.4f}%)")
    print(f"Ray Fault-Recovery  : {ray_fault_pi:.6f} (time={t_fault:.3f}s, diff={rel_diff_fault:.4f}%)")
    print(f"Error vs True Pi    : {true_err_ray:.4f}% (tolerance <= {tolerance_pct}%)")

    if rel_diff_ray <= tolerance_pct and rel_diff_fault <= tolerance_pct and true_err_ray <= tolerance_pct:
        print("RESULT: PASS")
        sys.exit(0)
    else:
        print("RESULT: FAIL")
        sys.exit(1)


if __name__ == "__main__":
    run_correctness_tests()