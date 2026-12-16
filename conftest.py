"""Session-wide test configuration: Hypothesis profiles for the property suite.

Profiles (select with HYPOTHESIS_PROFILE=<name>):
  default  — 200 examples per property. This is what CI runs (the `test` job
              invokes plain `python -m pytest --cov -v`), sized to keep the
              matrix cells inside their existing wall-time budget.
  deep     — 10,000 examples per property. The local deep-exploration
              receipt; see docs/PROPERTIES.md for the invocation.
  mutation — 25 examples per property. Fast screening profile selected by
              tools/mutrun.py while mutants are being checked; the
              full-example guarantees remain enforced by `default` in CI
              and `deep` locally.

deadline=None: CI matrix includes windows-latest cells where per-example
timings jitter; the invariants themselves are exact, so a timing deadline
would only add flake, never signal.
"""

from __future__ import annotations

import os
from typing import Any

from hypothesis import HealthCheck, settings

_common: dict[str, Any] = dict(
    deadline=None,
    suppress_health_check=[HealthCheck.data_too_large, HealthCheck.too_slow],
)

settings.register_profile("default", max_examples=200, **_common)
settings.register_profile("deep", max_examples=10_000, **_common)
settings.register_profile("mutation", max_examples=25, **_common)

settings.load_profile(os.environ.get("HYPOTHESIS_PROFILE", "default"))
