# Ray Riders: Fault-Tolerant Distributed Monte Carlo π

Ray Riders estimates π with deterministic Monte Carlo sampling distributed across Ray tasks. The extension is task-level fault tolerance: a worker crash is simulated and Ray retries the failed task automatically.

## Team
Mohamed Ahmed Seleem, Amr Mohamed Elashry, Mohamed Ebrahim Zaki, Ahmed Mohamed Zain, Mohamed Elsaed Elsefi, and Mohamed Ahmed Gabr. Course: SCx61 Distributed Computing, BFCAI Benha University, Fall 2026. Replace the `TODO` GitHub handles in `CONTRIBUTIONS.md` before publishing.

## Demo
Video link: `TODO — add the public 3–5 minute YouTube or Google Drive link`. Add a running screenshot or GIF to `docs/screenshots/` before the final upload.

## The problem
Monte Carlo estimation requires many independent samples. A single process is limited by one CPU execution stream, while a distributed run can partition the samples across workers. A practical distributed system must also recover from a worker failure without losing the whole calculation.

## Architecture
![Architecture](docs/architecture.png)
The driver divides the total samples into deterministic chunks and submits Ray remote tasks. Ray workers count points inside the quarter circle and return `ObjectRef` results. The driver collects the results with `ray.get`, aggregates the counts, and computes π. `max_retries=3` allows a failed task to be rescheduled.

## Quick start
```bash
git clone <PUBLIC_GITHUB_REPOSITORY_URL>
cd SCx61_RayRiders
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
./run.sh run
./run.sh test
./run.sh bench
```
For the container cluster, run `./run.sh up`, then execute the application from the container or connect it to the Ray head at `ray-head:6379`; stop it with `./run.sh down`.

## Results
The committed benchmark uses 1, 2, and 4 workers with three repetitions per setting. The raw measurements are in `benchmarks/results.csv`, and the speedup plot is in `docs/speedup.png`. Speedup is `T(1)/T(N)` and efficiency is `speedup/N`. Replace the table below with the final clean-machine measurements before submission.

| Workers | Median time (s) | Speedup | Efficiency |
|---:|---:|---:|---:|
| 1 | 2.3692 | 1.0000× | 100.0% |
| 2 | 1.3213 | 1.7931× | 89.7% |
| 4 | 0.8786 | 2.6965× | 67.4% |

Scaling stops short of the ideal line because Ray scheduling, serialization, task startup, and shared CPU/memory bandwidth become a larger fraction of a smaller workload.

## Correctness
`tests/test_correctness.py` runs the serial implementation and the distributed Ray implementation on the same sample count and seed, then checks relative differences against a stated 0.5% tolerance. It also runs the simulated failure path and must print `RESULT: PASS`.

## What broke and how we fixed it
The failure simulation originally used a hardcoded `/tmp` marker path, which failed on Windows. The fix uses `tempfile.gettempdir()` and is documented in [`docs/FAILURE_LOG.md`](docs/FAILURE_LOG.md).

## Limitations and next steps
The supplied benchmark is local-machine based, so it does not claim multi-host speedup. Ray startup and serialization overhead can dominate small inputs. Next steps are a fresh multi-node benchmark, a direct Ray-versus-MPI comparison, and a recorded worker-loss demonstration.

## Tech stack
Python 3.13, Ray 2.61.0, mpi4py 4.0.3, Matplotlib 3.10.0, Docker Compose, and Open MPI.

## Acknowledgements
SCx61 Distributed Computing, Faculty of Computers and Artificial Intelligence, Benha University; course instructor and teaching assistants.

## LinkedIn
Team post: `TODO — add the published LinkedIn URL after posting and tagging all members`.
