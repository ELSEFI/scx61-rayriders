#!/usr/bin/env bash
set -euo pipefail
case "${1:-help}" in
  up) docker compose up -d --build ;;
  run) python src/serial/pi_serial.py --samples "${SAMPLES:-2000000}" --seed 42 && python src/distributed/pi_ray.py --samples "${SAMPLES:-2000000}" --workers "${WORKERS:-4}" --seed 42 ;;
  test) python tests/test_correctness.py ;;
  bench) bash benchmarks/run_benchmarks.sh ;;
  down) docker compose down ;;
  help|*) echo "Usage: ./run.sh {up|run|test|bench|down}" ;;
esac
