# Failure Log

## Failure: Hardcoded `/tmp` marker path broke the Ray retry test on Windows

- **Symptom:** The simulated failure test raised `FileNotFoundError` when the retry marker used a hardcoded POSIX `/tmp` path.
- **Hypotheses:** Ray serialization failure; missing Windows `/tmp`; insufficient permissions.
- **Tests:** Normal Ray execution passed; the traceback pointed to the marker-file creation; the issue reproduced only in the failure simulation path.
- **Root cause:** The marker path was not portable across operating systems.
- **Fix:** Use `tempfile.gettempdir()` and create the directory before writing the marker in `src/distributed/pi_ray.py`.
- **Verification:** Run `python tests/test_correctness.py`; the fault-recovery run must finish and print `RESULT: PASS`.
- **AI use:** AI was asked to interpret the traceback and suggest a portable temporary-directory approach. The team applied the suggestion and verified the behavior rather than accepting it without testing.
