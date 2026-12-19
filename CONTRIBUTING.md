# Contributing

Issues and PRs are welcome — this project is built in public.

- **Bugs / wrong AQI values:** open an issue with city, time (IST),
  what the dashboard showed, and what you expected (screenshot helps).
- **New city requests:** open an issue with city + state.
- **Code:** fork, branch, run `python -m pytest ml/tests -q`, open a PR.
  Keep features causal (no future leakage) and report metrics against
  the persistence baseline.
- **Data:** never commit API keys, service-account JSON, or raw
  third-party datasets. Keys go in environment variables only.
