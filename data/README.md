# Data

This project uses a generated Monte Carlo stream, so no external dataset is required. Each worker creates deterministic pseudo-random samples from the base seed and its task index. The `sample/` directory is intentionally kept in the repository so a fresh clone has the required data layout.

The generated points are independent samples `(x, y)` in `[0, 1]^2`; a point counts as inside the quarter circle when `x*x + y*y <= 1`.
