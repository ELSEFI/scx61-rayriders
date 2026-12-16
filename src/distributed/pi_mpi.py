import argparse
import random
import time
from mpi4py import MPI


def main():
    parser = argparse.ArgumentParser(description="MPI Monte Carlo Pi Estimator")
    parser.add_argument("--samples", type=int, default=10_000_000, help="Total Monte Carlo samples")
    parser.add_argument("--seed", type=int, default=42, help="Base random seed")
    args = parser.parse_args()

    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()
    size = comm.Get_size()

    comm.Barrier()
    start = time.perf_counter()

    base_chunk = args.samples // size
    remainder = args.samples % size
    local_samples = base_chunk + (remainder if rank == size - 1 else 0)

    rng = random.Random(args.seed + rank * 10007)
    local_inside = 0
    for _ in range(local_samples):
        x = rng.random()
        y = rng.random()
        if x * x + y * y <= 1.0:
            local_inside += 1

    total_inside = comm.reduce(local_inside, op=MPI.SUM, root=0)
    comm.Barrier()
    elapsed = time.perf_counter() - start

    if rank == 0:
        pi_est = 4.0 * total_inside / args.samples
        print(f"[MPI] workers={size} | samples={args.samples} | pi={pi_est:.6f} | time={elapsed:.4f}s")


if __name__ == "__main__":
    main()